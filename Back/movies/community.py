from django.db.models import Count, Exists, OuterRef, Subquery
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .catalog import catalog, ratings_in_catalog
from .models import Bookmark, Genre, Movie, Review, StarRating, UserMovieLike
from .serializers import MovieSerializer


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def bookmarks(request):
    saved = Bookmark.objects.filter(user=request.user, movie__in=catalog()).order_by("-pk")
    if request.GET.get("ids"):
        return Response(list(saved.values_list("movie_id", flat=True)))
    rows = saved.select_related("movie").prefetch_related("movie__genres")
    return Response(MovieSerializer([r.movie for r in rows], many=True).data)


@api_view(["PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def bookmark(request, movie_pk):
    movie = get_object_or_404(catalog(), pk=movie_pk)
    if request.method == "PUT":
        Bookmark.objects.get_or_create(user=request.user, movie=movie)
    else:
        Bookmark.objects.filter(user=request.user, movie=movie).delete()
    return Response({"count": movie.bookmark_set.count()})


@api_view(["PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def stars(request, movie_pk):
    movie = get_object_or_404(catalog(), pk=movie_pk)
    if request.method == "DELETE":
        StarRating.objects.filter(movie=movie, user=request.user).delete()
        return Response({"score": None})
    score = request.data.get("score")
    if type(score) not in (float, int) or score not in [n / 2 for n in range(1, 11)]:
        return Response({"detail": "0.5점부터 5점까지 선택해 주세요."}, status=400)
    StarRating.objects.update_or_create(movie=movie, user=request.user, defaults={"score": score})
    return Response({"score": score})


@api_view(["PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def helpful(request, movie_pk, review_pk):
    review = get_object_or_404(Review.objects.filter(movie__in=catalog()), pk=review_pk, movie_id=movie_pk)
    if review.user_id == request.user.pk:
        return Response(status=403)
    if request.method == "PUT":
        review.user_likes.add(request.user)
    else:
        review.user_likes.remove(request.user)
    return Response({"count": review.user_likes.count()})


def review_rows(user):
    score = StarRating.objects.filter(movie_id=OuterRef("movie_id"), user_id=OuterRef("user_id"))
    voted = Review.user_likes.through.objects.filter(review_id=OuterRef("pk"), user_id=user.pk)
    return Review.objects.filter(movie__in=catalog()).select_related("user").annotate(
        current_score=Subquery(score.values("score")[:1]),
        helpful_count=Count("user_likes"), helpful=Exists(voted),
    ).order_by("-created_at", "-pk")


@api_view(["GET"])
def taste(request, user_id):
    ratings = ratings_in_catalog().filter(user_id=user_id)
    likes = ratings.filter(like=1).values("movie_id")
    top = Genre.objects.filter(movies__in=likes).annotate(
        total=Count("movies")
    ).order_by("-total", "pk").first()
    return Response({"rated": ratings.count(), "liked": likes.count(),
                     "genre": top.genre if top else None})
