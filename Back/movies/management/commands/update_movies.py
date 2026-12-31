from calendar import monthrange
from datetime import date, timedelta

from django.core.management.base import CommandError
from django.db import transaction

from movies.catalog import catalog, korean_title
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

        parser.add_argument("--status", action="store_true", help="DB의 한국어 제목 및 배경 저장 현황만 확인")
        parser.add_argument("--missing-backdrops", action="store_true", help="배경 경로가 없는 한국어 제목 영화만 보완")

    def report(self):
        count = catalog().count()
        saved = catalog().exclude(backdrop="").count()
        self.stdout.write(f"한국어 제목 {count}편 | 제외 {Movie.objects.count()-count}편 | "
                          f"배경 경로 저장 {saved}편 | 미저장 {count-saved}편")

    def handle(self, *args, **options):
        if options["status"]:
            self.report()
            return
        self.fill = options["missing_backdrops"]
        if self.fill:
            if options["new_only"]:
                raise CommandError("--new-only와 --missing-backdrops는 함께 사용할 수 없습니다.")
            rows = catalog().filter(backdrop="")
            if options["ids"]:
                rows = rows.filter(pk__in=options["ids"])
            options["ids"] = list(rows.values_list("pk", flat=True))
            if not options["ids"]:
                self.report()
                return
        try:
            super().handle(*args, **options)
        finally:
            self.report()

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
        if self.fill:
            images = self.api.get(f"movie/{pk}/images").get("backdrops") or []
            path = next((row["file_path"] for row in images if row.get("file_path")), None)
            if not path:
                return False
            return bool(catalog().filter(pk=pk, backdrop="").update(backdrop=path))
        data = self.api.get(f"movie/{pk}", language="ko-KR", append_to_response="videos,credits")
        if data["id"] != pk or data["adult"] or not data.get("release_date"):
            return False
        released = date.fromisoformat(data["release_date"])
        old = Movie.objects.filter(pk=pk).first()
        if released > date.today() or (not old and not data.get("poster_path")):
            return False
        title = korean_title(data.get("title")) or korean_title(data.get("original_title"))
        if not title and old:
            title = korean_title(old.title)
        if not title:
            return False
        key = trailer(data.get("videos", {}))
        if not key and not (old and old.youtube_key):
            key = trailer(self.api.get(f"movie/{pk}/videos", language="en-US"))
        credits = data.get("credits", {})
        fields = {
            "title": title,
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
