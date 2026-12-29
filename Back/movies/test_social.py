from rest_framework.test import APITestCase

from .models import Collection, Movie, User


class SocialTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create(username="alice", nickname="별 하나")
        self.other = User.objects.create(username="bob", nickname="달")
        self.movie = Movie.objects.create(title="Film", released_date="2020-01-01", avg_rating=8, adult=False)
        self.client.force_authenticate(self.owner)
        self.base = "/movies/collections/"
        response = self.client.post(self.base, {"title": "First", "movie_id": self.movie.pk}, format="json")
        self.assertEqual(response.status_code, 201)
        self.url = self.base + str(response.data["id"]) + "/"
        self.network = f"/movies/members/{self.owner.pk}/"

    def test_privacy(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(self.client.get(self.base, {"owner": self.owner.pk}).data, [])
        self.assertEqual(self.client.put(self.url + "save/").status_code, 404)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(self.client.post(self.base, {"title": "no"}).status_code, 401)

    def test_follow_and_feed(self):
        self.assertEqual(self.client.put(self.network).status_code, 400)
        self.client.patch(self.url, {"public": True}, format="json")
        self.client.force_authenticate(self.other)
        for _ in range(2):
            self.assertEqual(len(self.client.put(self.network).data["followers"]), 1)
        result = self.client.get("/movies/members/", {"q": "별하나"}).json()
        self.assertEqual(result, [{"id": self.owner.pk, "nickname": "별 하나", "fans": 1}])
        self.assertEqual(len(self.client.get(self.base, {"scope": "following"}).data), 1)
        self.client.delete(self.network)
        self.assertEqual(self.client.get(self.base, {"scope": "following"}).data, [])

    def test_membership_and_delete(self):
        movie_url = self.url + f"movies/{self.movie.pk}/"
        self.client.put(movie_url)
        self.assertEqual(len(self.client.get(self.url).data["movies"]), 1)
        self.client.delete(movie_url)
        self.assertEqual(self.client.get(self.url).data["movies"], [])
        self.client.delete(self.url)
        self.assertFalse(Collection.objects.exists())
        self.assertTrue(Movie.objects.exists())

    def test_shared_collection(self):
        self.client.patch(self.url, {"public": True}, format="json")
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.delete(self.url).status_code, 403)
        self.assertEqual(self.client.patch(self.url, {"title": "no"}).status_code, 403)
        self.assertEqual(self.client.delete(self.url + f"movies/{self.movie.pk}/").status_code, 404)
        self.client.put(self.url + "save/")
        self.assertEqual(len(self.client.get(self.base, {"scope":"saved"}).data), 1)
        self.client.force_authenticate(self.owner)
        self.client.patch(self.url, {"public": False}, format="json")
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(self.base, {"scope":"saved"}).data, [])
        self.assertEqual(self.client.get(self.url).status_code, 404)
