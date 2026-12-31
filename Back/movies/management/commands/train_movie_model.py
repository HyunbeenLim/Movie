import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from movies.catalog import catalog, ratings_in_catalog
from movies.models import TMDBReview
from movies.recommender_system import df2triplet, lda, make_id


def similar_movies(beta, ids, limit=10):
    """Compare columns using the same mapping as personal recommendations."""
    vectors = beta.T
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    unit = np.divide(vectors, norms, out=np.zeros_like(vectors), where=norms > 0)
    result = {}
    for i, vector in enumerate(unit):
        scores = unit @ vector
        scores[i] = -1
        order = np.argsort(-scores, kind="stable")
        result[int(ids[i])] = ids[order[scores[order] > 0][:limit]].tolist()
    return result


def merge_external(legacy):
    # The original notebook stripped punctuation and spaces from display names.
    def normalize(name):
        return "".join(c for c in name if c.isalnum()).casefold()

    eligible = set(catalog().values_list("pk", flat=True))
    by_pair = {(row["movie_id"], normalize(row["user_name"])): row for row in legacy if row["movie_id"] in eligible}
    current = {}
    aliases = {}
    for review in TMDBReview.objects.filter(movie__in=catalog()).exclude(like=None).order_by("modified", "pk"):
        name = review.username.casefold()
        for alias in (review.author, review.username):
            key = normalize(alias)
            if key:
                aliases.setdefault(key, set()).add(name)
                by_pair.pop((review.movie_id, key), None)
        current[review.movie_id, name] = {
            "movie_id": review.movie_id, "user_name": f"tmdb:{name}", "like": int(review.like)
        }
    for (movie_id, key), row in by_pair.items():
        names = aliases.get(key, set())
        name = next(iter(names)) if len(names) == 1 else key
        current.setdefault((movie_id, name), dict(row, user_name=f"tmdb:{name}"))
    return list(current.values())


class Command(BaseCommand):
    help = "전체 영화 평가로 LDA를 학습하고 영화별 토픽 분포를 저장합니다."

    def handle(self, *args, **options):
        base_dir = Path(settings.BASE_DIR)
        catalog_size = catalog().count()
        fixture_path = base_dir / "movies" / "fixtures" / "sentiment.json"

        with fixture_path.open(encoding="utf-8") as file:
            ratings = merge_external(json.load(file))

        ratings.extend(
            {
                "movie_id": movie_id,
                "user_name": f"site:{user_id}",
                "like": like,
            }
            for movie_id, user_id, like in ratings_in_catalog().values_list(
                "movie_id", "user_id", "like"
            )
        )

        if not any(row["like"] == 1 for row in ratings):
            raise CommandError("한국어 제목 영화의 긍정 평가가 없어 기존 모델을 유지합니다.")
        triplet = df2triplet(make_id(pd.DataFrame(ratings)))
        model = lda(triplet, 5)
        movie_ids = (
            triplet["movie_info"]
            .sort_values("movie_mapping")["movie_id"]
            .to_numpy(dtype=np.int64)
        )

        model_path = base_dir / "movie_model.npz"

        # 저장이 끝난 파일을 교체해서 추천 API가 쓰는 중인 파일을 읽지 않게 합니다.
        with NamedTemporaryFile(dir=base_dir, suffix=".npz", delete=False) as file:
            temp_path = Path(file.name)

        try:
            beta = np.asarray(model["beta"], dtype=float)
            neighbors = similar_movies(beta, movie_ids)
            np.savez(temp_path, catalog_size=catalog_size, beta=beta, movie_ids=movie_ids,
                     **{f"similar_{pk}": ids for pk, ids in neighbors.items()})
            temp_path.replace(model_path)
        finally:
            temp_path.unlink(missing_ok=True)

        self.stdout.write(
            self.style.SUCCESS(f"영화 {len(movie_ids)}편의 모델 저장 완료")
        )