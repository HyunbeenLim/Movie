from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from movies.models import Movie, Review, TMDBReview


class Command(BaseCommand):
    help = "테스트 DB의 모든 계정(관리자 포함)과 회원 활동을 삭제하고 추천 모델을 다시 학습합니다."

    def add_arguments(self, parser):
        parser.add_argument("--confirm", action="store_true", help="전체 회원 삭제 실행")

    def handle(self, *args, **options):
        users = get_user_model().objects.all()
        self.stdout.write(f"삭제 대상 회원 {users.count()}명, 한줄평 {Review.objects.count()}개")
        if not options["confirm"]:
            self.stdout.write("미리보기입니다. 실제 삭제는 --confirm 옵션을 추가하세요.")
            return
        with transaction.atomic():
            before = Movie.objects.count(), TMDBReview.objects.count()
            users.delete()
            Session.objects.all().delete()
            if before != (Movie.objects.count(), TMDBReview.objects.count()):
                raise CommandError("영화 또는 외부 리뷰 수가 달라져 초기화를 취소합니다.")
            call_command("train_movie_model", stdout=self.stdout)
        self.stdout.write(self.style.SUCCESS("전체 회원 및 활동 삭제, 추천 모델 재학습 완료"))
