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
        Movie.objects.create(pk=11, title="이전", poster="/old", released_date="1977-01-01",
                             avg_rating=7, adult=False, youtube_key="original")

    def test_refresh(self, get):
        get.return_value = dict(id=11, title="신작", adult=False, release_date="1977-01-01",
                                vote_average=8, credits={"cast": [{"name": "Actor"}]})
        call_command("update_movies", ids=[11])
        movie = Movie.objects.get()
        self.assertEqual((movie.title, movie.poster, movie.youtube_key, movie.cast_names),
                         ("신작", "/old", "original", ["Actor"]))

    def test_discover(self, get):
        get.side_effect = [
            dict(results=[dict(id=12, poster_path="/new")], total_pages=1),
            dict(id=12, title="영화", poster_path="/new", adult=False, vote_average=7,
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

    def test_skip_untranslated_and_recover_missing_art(self, get):
        get.return_value = dict(id=77, title="Foreign", original_title="Foreign",
                                adult=False, poster_path="/abc", release_date="2024-01-01")
        call_command("update_movies", ids=[77])
        self.assertFalse(Movie.objects.filter(pk=77).exists())
        get.reset_mock()
        get.return_value = {"backdrops": [{"file_path": "/wide.jpg"}]}
        call_command("update_movies", missing_backdrops=True)
        call_command("update_movies", missing_backdrops=True)
        get.assert_called_once_with("movie/11/images")
        self.assertEqual(Movie.objects.get(pk=11).backdrop, "/wide.jpg")

    def test_external_exclusion(self, get):
        movie = Movie.objects.create(pk=55, title="Only English", released_date="2024-01-01",
                                     avg_rating=7, adult=False)
        TMDBReview.objects.create(pk="review", movie=movie, username="user", like=1)
        self.assertEqual(merge_external([dict(movie_id=55, user_name="u", like=1)]), [])
        call_command("update_reviews", ids=[55])
        get.assert_not_called()
