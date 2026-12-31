from calendar import monthrange
from datetime import date, timedelta

from django.core.management.base import CommandError
from django.db import transaction

from movies.models import Genre, Movie
from movies.tmdb import SyncCommand


def trailer(data):
    videos = [v for v in data.get("results", [])
              if v.get("site") == "YouTube" and v.get("type") == "Trailer"]
    return max(videos, key=lambda v: v.get("official", False), default={}).get("key")


class Command(SyncCommand):
    help = "기존 영화 갱신 및 월별 인기 개봉작 추가"

    def add_arguments(self, parser):
        super().add_arguments(parser)
        parser.add_argument("--since", type=date.fromisoformat, default=date(2024, 9, 1))
        parser.add_argument("--pages", type=int, default=2, help="월별 수집 페이지 수")
        parser.add_argument("--new-only", action="store_true")

    def targets(self, options):
        existing = set(Movie.objects.values_list("pk", flat=True))
        start, today = options["since"], date.today()
        if start > today or not 1 <= options["pages"] <= 500:
            raise CommandError("시작일 또는 페이지 수를 확인하세요.")
        found = set()
        while start <= today:
            end = min(today, start.replace(day=monthrange(start.year, start.month)[1]))
            rows = self.api.pages("discover/movie", limit=options["pages"],
                                  language="ko-KR", sort_by="popularity.desc",
                                  include_adult="false", **{
                                      "primary_release_date.gte": start.isoformat(),
                                      "primary_release_date.lte": end.isoformat(),
                                  })
            found.update(row["id"] for row in rows if row.get("poster_path"))
            start = end + timedelta(days=1)
        return sorted(found - existing) + ([] if options["new_only"] else sorted(existing))

    def sync(self, pk):
        data = self.api.get(f"movie/{pk}", language="ko-KR", append_to_response="videos,credits")
        if data["id"] != pk or data["adult"] or not data.get("release_date"):
            return False
        released = date.fromisoformat(data["release_date"])
        old = Movie.objects.filter(pk=pk).first()
        if released > date.today() or (not old and not data.get("poster_path")):
            return False
        key = trailer(data.get("videos", {}))
        if not key and not (old and old.youtube_key):
            key = trailer(self.api.get(f"movie/{pk}/videos", language="en-US"))
        credits = data.get("credits", {})
        fields = {
            "title": data.get("title") or data.get("original_title"),
            "overview": data.get("overview"), "poster": data.get("poster_path"),
            "backdrop": data.get("backdrop_path"),
            "language": data.get("original_language"), "running_time": data.get("runtime"),
            "nation": ", ".join(data.get("origin_country") or [])[:100],
            "directors": [p["name"] for p in credits.get("crew", []) if p["job"] == "Director"],
            "cast_names": [p["name"] for p in credits.get("cast", [])[:5]],
            "youtube_key": key,
        }
        defaults = {k: v for k, v in fields.items() if v}
        defaults.update(released_date=released, adult=False, avg_rating=data["vote_average"])
        with transaction.atomic():
            movie, _ = Movie.objects.update_or_create(pk=pk, defaults=defaults)
            if data.get("genres"):
                movie.genres.set([Genre.objects.get_or_create(
                    pk=g["id"], defaults={"genre": g["name"]})[0] for g in data["genres"]])
        return True
