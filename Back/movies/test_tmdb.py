from unittest.mock import patch

from django.core.management import call_command, CommandError
from django.test import TestCase

from movies.management.commands.train_movie_model import merge_external
from movies.models import Movie, TMDBReview
from movies.tmdb import FetchError


@patch("movies.tmdb.Client.get")
@patch.dict("os.environ", {"TMDB_READ_TOKEN": "mock"})
class SyncTests(TestCase):
    def setUp(self):
        Movie.objects.create(pk=11, title="old", poster="/old", released_date="1977-01-01",
                             avg_rating=7, adult=False, youtube_key="original")

    def test_refresh(self, get):
        get.return_value = dict(id=11, title="new", adult=False, release_date="1977-01-01",
                                vote_average=8, credits={"cast": [{"name": "Actor"}]})
        call_command("update_movies", ids=[11])
        movie = Movie.objects.get()
        self.assertEqual((movie.title, movie.poster, movie.youtube_key, movie.cast_names),
                         ("new", "/old", "original", ["Actor"]))

    def test_discover(self, get):
        get.side_effect = [
            dict(results=[dict(id=12, poster_path="/new")], total_pages=1),
            dict(id=12, title="film", poster_path="/new", adult=False, vote_average=7,
                 release_date="2024-01-01", genres=[dict(id=5, name="Drama")]),
            dict(results=[dict(site="YouTube", type="Trailer", key="abc")]),
        ]
        from datetime import date
        call_command("update_movies", since=date.today(), new_only=True)
        self.assertEqual(Movie.objects.get(pk=12).youtube_key, "abc")

    def test_reviews(self, get):
        pages = [dict(total_pages=2, results=[
            dict(id="a", author="A B", author_details=dict(username="one", rating=6)),
            dict(id="b", author="B", content="I hated this horrible movie!"),
        ]), dict(total_pages=2, results=[dict(id="c", author="C", content="I loved it!")])]
        get.side_effect = pages * 2
        for _ in range(2):
            call_command("update_reviews")
        self.assertEqual(TMDBReview.objects.count(), 3)
        ratings = merge_external([dict(movie_id=11, user_name="AB", like=0)])
        self.assertEqual({r["user_name"]: r["like"] for r in ratings},
                         {"tmdb:one": 1, "tmdb:b": 0, "tmdb:c": 1})

    def test_interrupted(self, get):
        get.side_effect = [dict(total_pages=2, results=[dict(id="c", author="C")]),
                           FetchError("HTTP 404")]
        with self.assertRaises(CommandError):
            call_command("update_reviews")
        self.assertFalse(TMDBReview.objects.exists())
