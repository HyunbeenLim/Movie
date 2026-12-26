import os
import time
from pathlib import Path

import environ
import requests
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class FetchError(Exception):
    pass


class Client:
    def __init__(self):
        path = Path(settings.BASE_DIR) / ".env"
        if path.exists():
            environ.Env.read_env(str(path))
        token = os.getenv("TMDB_READ_TOKEN", "").strip()
        key = os.getenv("TMDB_API_KEY", "").strip()
        self.session = requests.Session()
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        elif key:
            self.session.params["api_key"] = key
        else:
            raise CommandError("Back/.env에 TMDB_READ_TOKEN 또는 TMDB_API_KEY가 필요합니다.")

    def get(self, path, **params):
        # Never print request URLs or exceptions containing credentials.
        for attempt in range(4):
            time.sleep(.12)
            delay = 2 ** attempt
            try:
                response = self.session.get(
                    f"https://api.themoviedb.org/3/{path}", params=params,
                    timeout=(5, 25), allow_redirects=False,
                )
                code = response.status_code
                if code == 200:
                    return response.json()
                if code in (401, 403):
                    raise CommandError(f"TMDB 인증 실패 ({code}). Back/.env를 확인하세요.")
                if code != 429 and code < 500:
                    raise FetchError(f"HTTP {code}")
                retry = response.headers.get("Retry-After", "")
                if retry.isdigit():
                    delay = max(delay, int(retry))
            except requests.RequestException:
                code = "연결 또는 응답 오류"
            if attempt < 3:
                time.sleep(delay)
        raise FetchError(str(code))

    def pages(self, path, limit=None, **params):
        page = 1
        while True:
            data = self.get(path, page=page, **params)
            yield from data["results"]
            if page >= data["total_pages"] or (limit and page >= limit):
                return
            page += 1


class SyncCommand(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument("--ids", nargs="+", type=int, help="지정한 TMDB ID만 처리")

    def handle(self, *args, **options):
        self.api = Client()
        try:
            try:
                ids = list(dict.fromkeys(options["ids"] or self.targets(options)))
            except FetchError as exc:
                raise CommandError(f"목록 조회 실패 ({exc})") from None
            if not ids:
                raise CommandError("대상 영화가 없습니다. 영화 데이터를 먼저 확인하세요.")
            failed = []
            skipped = 0
            for i, pk in enumerate(ids, 1):
                try:
                    if not self.sync(pk):
                        skipped += 1
                except (FetchError, KeyError, ValueError, TypeError) as exc:
                    failed.append(pk)
                    reason = str(exc) if isinstance(exc, FetchError) else "응답 형식 오류"
                    self.stderr.write(f"{pk} 실패 ({reason})")
                if i % 25 == 0 or i == len(ids):
                    self.stdout.write(f"{i}/{len(ids)} 처리 | 제외 {skipped} | 실패 {len(failed)}")
            if failed:
                raise CommandError("성공분 저장 완료. 재시도 대상 --ids " + " ".join(map(str, failed)))
        finally:
            self.api.session.close()
