from django.db import transaction
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from movies.models import Movie, TMDBReview
from movies.tmdb import SyncCommand, FetchError


class Command(SyncCommand):
    help = "영어 리뷰의 개별 평점과 감성분석 결과를 학습용으로 저장"

    def targets(self, options):
        return Movie.objects.order_by("-released_date").values_list("pk", flat=True)

    def handle(self, *args, **options):
        self.analyzer = SentimentIntensityAnalyzer()
        self.rated = self.inferred = self.neutral = 0
        super().handle(*args, **options)
        self.stdout.write(f"평점 {self.rated} | 감성분석 {self.inferred} | 중립 제외 {self.neutral}")

    def sync(self, pk):
        if not Movie.objects.filter(pk=pk).exists():
            raise FetchError("영화 없음")
        rows = {}
        for row in self.api.pages(f"movie/{pk}/reviews", language="en-US"):
            details = row.get("author_details") or {}
            author = (row.get("author") or "").strip()
            username = (details.get("username") or author).strip()
            if not username or not row.get("id"):
                continue
            rating = details.get("rating")
            if rating is not None:
                rating = float(rating)
                if not 0 <= rating <= 10:
                    raise ValueError
                like = rating >= 6
            else:
                score = self.analyzer.polarity_scores(row.get("content") or "")["compound"]
                like = None if abs(score) < .05 else score > 0
            rows[row["id"]] = dict(movie_id=pk, username=username, author=author,
                                   rating=rating, like=like, modified=row.get("updated_at") or "")
        with transaction.atomic():
            for review_id, values in rows.items():
                TMDBReview.objects.update_or_create(pk=review_id, defaults=values)
        for values in rows.values():
            if values["rating"] is not None:
                self.rated += 1
            elif values["like"] is None:
                self.neutral += 1
            else:
                self.inferred += 1
        return True
