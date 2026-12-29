from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Movie, UserMovieLike


class InsightTests(APITestCase):
    def setUp(self):
        self.me, self.other = [
            get_user_model().objects.create(username=name, nickname=name)
            for name in ("one", "two")
        ]
        self.client.force_authenticate(self.me)
        for pk in range(1, 7):
            Movie.objects.create(pk=pk, title=f"작품 {pk}", released_date="2020-01-01",
                                 avg_rating=8, adult=False)
        Movie.objects.filter(pk=1).update(directors=["봉 준호"], cast_names=["송 강호"])

    def test_search(self):
        for q in ["봉준", "송강호", "작품 1", "작품1", "작 품1"]:
            for url in ["/movies/suggestions/", "/movies/"]:
                data = self.client.get(url, {"q": q, "page": 1}).json()
                rows = data if isinstance(data, list) else data["results"]
                self.assertEqual([row["id"] for row in rows], [1])

    def test_spoiler(self):
        url = "/movies/1/reviews/"
        row = self.client.post(url + "create/", {"content": "반전", "spoiler": True}, format="json")
        self.assertEqual(row.status_code, 201)
        self.assertTrue(self.client.get(url).json()[0]["spoiler"])
        profile = f"/movies/user-reviews/{self.me.pk}/"
        self.assertTrue(self.client.get(profile).json()[0]["spoiler"])
        self.client.put(url + str(row.json()["id"]) + "/update/",
                        {"content": "수정", "spoiler": False}, format="json")
        self.assertFalse(self.client.get(profile).json()[0]["spoiler"])

    def test_match_and_reason(self):
        url = f"/movies/insights/{self.me.pk}/"
        with TemporaryDirectory() as folder, self.settings(BASE_DIR=folder):
            self.assertTrue(self.client.get(url).json()["unavailable"])
            beta = np.array([[.4, .1, .1, .1, .1, .2], [.1, .2, .2, .2, .2, .1]])
            np.savez(Path(folder) / "movie_model.npz", beta=beta, movie_ids=np.arange(1, 7))
            self.assertFalse(self.client.get(url).json()["topics"])
            for user in [self.me, self.other]:
                for pk in range(1, 6):
                    UserMovieLike.objects.create(movie_id=pk, user=user, like=1)
            data = self.client.get(url).json()
            self.assertEqual(data["matches"][0]["score"], 100)
            self.assertEqual(len(self.client.get(url, {"guide": 1}).json()["topics"]), 2)
            comparison = self.client.get(f"/movies/insights/{self.other.pk}/").json()
            self.assertEqual(comparison["score"], 100)
            self.assertEqual(len(comparison["common"]), 5)
            self.assertIn("poster", comparison["common"][0])
            result = self.client.get("/movies/recommendations/").json()
            self.assertEqual(result["recommendations"], [6])
            self.assertIn("6", result["reasons"])
            self.client.force_authenticate(None)
            self.assertIn(self.client.get(url).status_code, (401, 403))
