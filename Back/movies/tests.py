from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .management.commands.train_movie_model import similar_movies
from .models import Genre, Movie, Review, StarRating, UserMovieLike


class MovieTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.me = get_user_model().objects.create(username="one", nickname="first")
        cls.other = get_user_model().objects.create(username="two", nickname="second")
        for pk, year, rating in [(1, 2020, 9), (2, 2024, 5), (3, 2021, 8)]:
            Movie.objects.create(pk=pk, title=f"영화 {pk}", released_date=f"{year}-01-01",
                                 avg_rating=rating, adult=False)
        Movie.objects.get(pk=1).genres.add(Genre.objects.create(genre="SF"))

    def setUp(self):
        self.client.force_authenticate(self.me)

    def test_model_version_follows_replacement(self):
        with TemporaryDirectory() as folder, self.settings(BASE_DIR=folder):
            path = Path(folder) / "movie_model.npz"
            def version():
                return self.client.get("/movies/liked/count/").json()["model_version"]

            self.assertIsNone(version())
            np.savez(path, beta=np.array([[.7, .3]]), movie_ids=[1, 2])
            first = version()
            self.assertTrue(first)
            self.assertEqual(self.client.get("/movies/recommendations/").json()["model_version"], first)
            new = path.with_name("new.npz")
            np.savez(new, catalog_size=12, beta=np.array([[.1, .2, .7]]), movie_ids=[1, 2, 3])
            new.replace(path)
            self.assertNotEqual(version(), first)
            result = self.client.get("/movies/recommendations/").json()
            self.assertEqual(result["model_version"], version())
            self.assertEqual(result["recommendations"][0], 3)
            self.assertEqual(result["catalog_size"], 12)
            self.assertEqual(self.client.get("/movies/liked/count/").json()["catalog_size"], 12)

    def test_bookmarks_private_counts_public(self):
        url = "/movies/1/bookmark/"
        for _ in range(2):
            self.assertEqual(self.client.put(url).data["count"], 1)
        self.assertEqual(self.client.get("/movies/bookmarks/?ids=1").data, [1])
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get("/movies/bookmarks/").data, [])
        self.assertEqual(self.client.put(url).data["count"], 2)
        self.assertEqual(self.client.delete(url).data["count"], 1)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/movies/1/").data["bookmark_count"], 1)
        self.assertEqual(self.client.get("/movies/bookmarks/").status_code, 401)

    def test_rating_and_review_independent(self):
        url = "/movies/1/reviews/"
        pk = self.client.post(url + "create/", {"content": "great"}).data["id"]
        self.assertIsNone(self.client.get(url).data[0]["rating"])
        stars = "/movies/1/stars/"
        for score in [0, 1.2, 6]:
            self.assertEqual(self.client.put(stars, {"score": score}, format="json").status_code, 400)
        for score in [3, 4.5]:
            self.client.put(stars, {"score": score}, format="json")
            self.assertEqual(self.client.get(url).data[0]["rating"], score)
            self.assertEqual(self.client.get("/movies/user-reviews/1/").data[0]["rating"], score)
        self.client.delete(f"{url}{pk}/")
        self.assertEqual(self.client.get("/movies/1/").data["score"], 4.5)
        self.client.delete(stars)
        self.assertFalse(StarRating.objects.exists())

    def test_helpful(self):
        row = Review.objects.create(movie_id=1, user=self.me, content="review")
        url = f"/movies/1/reviews/{row.pk}/helpful/"
        self.assertEqual(self.client.put(url).status_code, 403)
        self.client.force_authenticate(self.other)
        for _ in range(2):
            self.assertEqual(self.client.put(url).data["count"], 1)
        self.assertTrue(self.client.get("/movies/1/reviews/").data[0]["helpful"])
        self.client.force_authenticate(None)
        self.assertFalse(self.client.get("/movies/1/reviews/").data[0]["helpful"])
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.delete(url).data["count"], 0)

    def test_catalog_and_summary(self):
        for pk in [1, 2]:
            UserMovieLike.objects.create(movie_id=pk, user=self.me, like=int(pk == 1))
        self.assertEqual(self.client.get("/movies/taste/1/").data, {"liked": 1, "rated": 2, "genre": "SF"})
        for params, ids in [("", [2, 3, 1]), ("&sort=rating", [1, 3, 2]), ("&unrated=1", [3])]:
            rows = self.client.get("/movies/?page=1" + params).data["results"]
            self.assertEqual([r["id"] for r in rows], ids)

    def test_similar_uses_movie_mapping(self):
        ids = np.array([3, 1, 2])
        beta = np.array([[1., 0., .9], [0., 1., .1]])
        neighbors = similar_movies(beta, ids)
        self.assertEqual(neighbors[3], [2])
        self.assertEqual(neighbors[2], [3, 1])
        self.client.force_authenticate(None)
        with TemporaryDirectory() as folder, self.settings(BASE_DIR=folder):
            path = Path(folder) / "movie_model.npz"
            np.savez(path, beta=beta, movie_ids=ids)
            self.assertEqual(self.client.get("/movies/2/").data["similar"], [])
            np.savez(path, similar_2=neighbors[2])
            rows = self.client.get("/movies/2/").data["similar"]
            self.assertEqual([r["id"] for r in rows], [3, 1])

    def test_hidden_movie_keeps_activity_but_is_not_recommended(self):
        Movie.objects.filter(pk=2).update(title="1917")
        Movie.objects.filter(pk=3).update(title="Title")
        UserMovieLike.objects.create(movie_id=2, user=self.me, like=1)
        self.assertEqual(self.client.get("/movies/taste/1/").data["rated"], 0)
        self.assertEqual(self.client.get("/movies/2/").status_code, 404)
        self.assertEqual([r["id"] for r in self.client.get("/movies/?latest=1").data], [1])
        with TemporaryDirectory() as folder, self.settings(BASE_DIR=folder):
            np.savez(Path(folder) / "movie_model.npz", beta=np.array([[.1, .2, .7]]), movie_ids=[1, 2, 3])
            self.assertEqual(self.client.get("/movies/recommendations/").json()["recommendations"], [1])
        self.assertTrue(UserMovieLike.objects.filter(movie_id=2).exists())
