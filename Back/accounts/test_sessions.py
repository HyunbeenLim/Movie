from datetime import timedelta
from unittest.mock import patch

from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import LoginSession, User
from movies.models import Movie, Review, TMDBReview, UserMovieLike


class SessionTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("sample", password="test-only-pass", nickname="sample")

    def login(self, remember=False):
        result = self.client.post("/dj-rest-auth/login/", {
            "username": "sample", "password": "test-only-pass", "remember": remember,
        }, format="json")
        self.assertEqual(result.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + result.data["key"])

    def test_idle_and_expiry(self):
        self.login()
        now = timezone.now()
        with patch("accounts.authentication.timezone.now", return_value=now + timedelta(minutes=110)):
            self.assertEqual(self.client.get("/accounts/user/").status_code, 200)
        with patch("accounts.authentication.timezone.now", return_value=now + timedelta(minutes=130)):
            self.assertEqual(self.client.get("/accounts/user/").status_code, 200)
        with patch("accounts.authentication.timezone.now", return_value=now + timedelta(minutes=251)):
            self.assertEqual(self.client.get("/accounts/user/").status_code, 401)

    def test_fixed_deadline_and_logout(self):
        self.login(True)
        now = timezone.now()
        with patch("accounts.authentication.timezone.now", return_value=now + timedelta(days=13)):
            self.assertEqual(self.client.get("/accounts/user/").status_code, 200)
        with patch("accounts.authentication.timezone.now", return_value=now + timedelta(days=15)):
            self.assertEqual(self.client.get("/accounts/user/").status_code, 401)
        self.login(True)
        self.assertEqual(self.client.post("/accounts/logout/").status_code, 204)
        self.assertEqual(self.client.get("/accounts/user/").status_code, 401)

    @patch("movies.management.commands.reset_test_users.call_command")
    def test_reset(self, train):
        self.login()
        movie = Movie.objects.create(title="영화", released_date="2020-01-01", avg_rating=7, adult=False)
        Review.objects.create(movie=movie, user=self.user, content="test")
        UserMovieLike.objects.create(movie=movie, user=self.user, like=1)
        TMDBReview.objects.create(pk="external", movie=movie, author="a", username="a", like=1)
        call_command("reset_test_users")
        self.assertTrue(User.objects.exists())
        call_command("reset_test_users", confirm=True)
        train.assert_called_once()
        for model in (User, LoginSession, Review, UserMovieLike):
            self.assertFalse(model.objects.exists())
        self.assertEqual(TMDBReview.objects.count(), 1)
        self.assertEqual(Movie.objects.count(), 1)
