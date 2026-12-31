"""Shared eligibility for catalog, user signals and training. Keep source rows intact."""
import re
import unicodedata

from .models import Movie, UserMovieLike

HANGUL = r"[가-힣]"


def korean_title(value):
    title = unicodedata.normalize("NFC", value or "").strip()
    return title if re.search(HANGUL, title) else ""


def catalog():
    return Movie.objects.filter(title__regex=HANGUL)


def ratings_in_catalog():
    return UserMovieLike.objects.filter(movie_id__in=catalog().values("pk"))
