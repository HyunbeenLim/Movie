from .insights import search_movies, reasons
from functools import lru_cache
from .community import review_rows
from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework import status
from rest_framework.authentication import TokenAuthentication, BasicAuthentication
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from .serializers import MovieListSerializer, MovieSerializer, GenreListSerializer, ReviewSerializer, ReviewWithMovieSerializer, UserGenrePreferenceSerializer
from .catalog import catalog, ratings_in_catalog
from .models import Movie, Genre, UserMovieLike, UserGenrePreference, Review
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
# 추천 함수
import numpy as np
import pandas as pd
from scipy.special import digamma, polygamma
from .recommender_system import safe_log, logsumexp, safe_tri, psi_vec, vector_int_sum, vector_int_prod, vector_sum, vector_diff, vector_prod, make_id, df2triplet, get_top_indices, find_user, recommend, lda, infer_user_theta 
from pathlib import Path
import json
## 사용자 데이터 가져오기
from django.contrib.auth import get_user_model
## sentiment 파일 가져올 때
import os
from django.conf import settings
# 챗봇
from .models import ChatMessage
from .utils.openai_api import chat_with_gpt
# 검색용도
from django.db.models import Q                  # 조건문 Q객체로 만들기
from django.core.paginator import Paginator

# Create your views here.
def serialize_movie_list(request, movies):
    ratings = {}

    if request.user.is_authenticated:
        ratings = dict(
            ratings_in_catalog().filter(user=request.user)
            .values_list("movie_id", "like")
        )

    return MovieListSerializer(
        movies.prefetch_related("genres"),
        many=True,
        context={"ratings": ratings},
    ).data

@api_view(['GET'])
def index(request):
    movies = catalog()
    if request.query_params.get("latest") == "1":
        latest = movies.order_by("-released_date", "id")[:5]
        return Response(serialize_movie_list(request, latest))

    if "ids" in request.query_params:
        try:
            ids = list(dict.fromkeys(int(value) for value in request.query_params["ids"].split(",")))
        except ValueError:
            return Response({"detail": "올바르지 않은 영화 번호입니다."}, status=400)
        if len(ids) > 30:
            return Response({"detail": "영화는 최대 30편까지 조회할 수 있습니다."}, status=400)
        cards = serialize_movie_list(request, movies.filter(pk__in=ids))
        by_id = {card["id"]: card for card in cards}
        return Response([by_id[pk] for pk in ids if pk in by_id])

    if "page" not in request.query_params:
        return Response(serialize_movie_list(request, movies))

    genre_id = request.query_params.get("genre")
    if genre_id:
        try:
            genre_id = int(genre_id)
        except ValueError:
            return Response(
                {"detail": "장르 번호가 올바르지 않습니다."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        movies = movies.filter(genres__id=genre_id)

    query = request.query_params.get("q", "").strip()
    if query:
        movies = search_movies(movies, query)

    if request.user.is_authenticated and request.GET.get("unrated") == "1":
        rated = ratings_in_catalog().filter(user=request.user).values("movie_id")
        movies = movies.exclude(pk__in=rated)
    order = "-avg_rating" if request.GET.get("sort") == "rating" else "-released_date"
    paginator = Paginator(movies.order_by(order, "id"), 30)
    page = paginator.get_page(request.query_params["page"])
    return Response({
        "results": serialize_movie_list(request, page.object_list),
        "page": page.number,
        "total": paginator.count,
        "total_pages": paginator.num_pages,
    })

# 검색기능
@api_view(['GET'])
def search(request):
    if request.method == 'GET':
        # 검색 쿼리 설정
        search_query = request.GET.get('search', '')
        movies = catalog()
        if search_query:
            movies = movies.filter(Q(title__icontains=search_query) | Q(overview__icontains=search_query))
            print('검색 동작!!')
            search_movie_ids = [
            movie.id for movie in movies
            ]
        return JsonResponse({'search_movie_ids':search_movie_ids})

@api_view(['GET'])
def genre(request):
    if request.method == 'GET':
        genres = Genre.objects.all()
        serializer = GenreListSerializer(genres, many=True)
        return Response(serializer.data)
    

@api_view(['GET'])
def movie_genre(request, genre_id):
    if request.method == 'GET':
        genre = Genre.objects.get(id=genre_id)
        movies = catalog().filter(genres=genre)
        return Response(serialize_movie_list(request, movies))

@api_view(['GET'])
def movie_detail(request, movie_pk):
    movie = get_object_or_404(catalog().prefetch_related("genres"), pk=movie_pk)
    ratings = {}
    if request.user.is_authenticated:
        ratings = dict(
            ratings_in_catalog().filter(user=request.user, movie=movie)
            .values_list("movie_id", "like")
        )
    data = MovieListSerializer(movie, context={"ratings": ratings}).data
    data["bookmark_count"] = movie.bookmark_set.count()
    data["score"] = (movie.starrating_set.filter(user=request.user)
                     .values_list("score", flat=True).first() if request.user.is_authenticated else None)
    data["similar"] = []
    try:
        with np.load(Path(settings.BASE_DIR) / "movie_model.npz", allow_pickle=False) as model:
            ids = model[f"similar_{movie_pk}"].tolist()
    except (FileNotFoundError, KeyError):
        # Older models and films without training data have no neighbors.
        return Response(data)
    cards = serialize_movie_list(request, catalog().filter(pk__in=ids))
    by_id = {card["id"]: card for card in cards}
    data["similar"] = [by_id[pk] for pk in ids if pk in by_id]
    return Response(data)


@api_view(['GET', 'POST'])
def reviews(request, movie_pk):
    movie = get_object_or_404(catalog(), pk=movie_pk)
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return Response(status=401)
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user, movie=movie)
        return Response(serializer.data, status=201)
    rows = review_rows(request.user).filter(movie=movie)
    return Response(ReviewSerializer(rows, many=True).data)


@api_view(['POST'])
@authentication_classes([TokenAuthentication, BasicAuthentication])
def movie_like(request, movie_pk, preference):
    if request.method == 'POST':
        movie = get_object_or_404(catalog(), pk=movie_pk)
        # UserMovieLike 인스턴스를 조회하거나 생성
        user_like, created = UserMovieLike.objects.get_or_create(user=request.user, movie=movie)

        if created:
            if preference:  # 좋아요를 눌렀는데 새로 만들어진 경우
                user_like.like = 1
                user_like.save()
                # 영화 장르 기반으로 UserGenrePreference 업데이트
                for genre in movie.genres.all():
                    user_genre_pref, _ = UserGenrePreference.objects.get_or_create(
                        user=request.user, genre=genre
                    )
                    user_genre_pref.count += 1
                    user_genre_pref.save()
                isLike = True
                isDislike = False
            else:
                isLike = False
                isDislike = True
        else:
            if preference and user_like.like == 0:  # 싫어요에서 좋아요로 변경
                isLike = True
                isDislike = False
                user_like.like = 1
                user_like.save()
                # 장르 선호도 증가
                for genre in movie.genres.all():
                    user_genre_pref, _ = UserGenrePreference.objects.get_or_create(
                        user=request.user, genre=genre
                    )
                    user_genre_pref.count += 1
                    user_genre_pref.save()
            elif preference and user_like.like == 1:  # 좋아요 취소
                isLike = False
                isDislike = False
                user_like.delete()
                # 장르 선호도 감소
                for genre in movie.genres.all():
                    user_genre_pref = UserGenrePreference.objects.filter(
                        user=request.user, genre=genre
                    ).first()
                    if user_genre_pref:
                        user_genre_pref.count -= 1
                        if user_genre_pref.count == 0:  # count가 0이면 삭제
                            user_genre_pref.delete()
                        else:
                            user_genre_pref.save()
            elif not preference and user_like.like == 1:  # 좋아요에서 싫어요로 변경
                isLike = False
                isDislike = True
                user_like.like = 0
                user_like.save()
                # 장르 선호도 감소
                for genre in movie.genres.all():
                    user_genre_pref = UserGenrePreference.objects.filter(
                        user=request.user, genre=genre
                    ).first()
                    if user_genre_pref:
                        user_genre_pref.count -= 1
                        if user_genre_pref.count == 0:  # count가 0이면 삭제
                            user_genre_pref.delete()
                        else:
                            user_genre_pref.save()
            elif not preference and user_like.like == 0:  # 싫어요 취소
                user_like.delete()
                isLike = False
                isDislike = False

        return JsonResponse({'isLike': isLike, 'isDislike': isDislike, 'userId': request.user.id})

# 좋아요한 영화 출력
# @permission_classes([IsAuthenticated])
@api_view(['GET'])
def liked_movies(request, user_id):
    liked_ids = ratings_in_catalog().filter(user_id=user_id, like=1).values("movie_id")
    movies = catalog().filter(pk__in=liked_ids).prefetch_related("genres").order_by("id")
    return Response(MovieSerializer(movies, many=True).data)

def model_version(stat):
    # Training atomically replaces the NPZ. No need to read beta on each click.
    return f"{stat.st_mtime_ns}-{stat.st_size}"


@lru_cache(maxsize=4)
def trained_catalog_size(path, version):
    # Read metadata once per model, not on every rating. Older files have no snapshot.
    with path.open("rb") as source, np.load(source, allow_pickle=False) as model:
        if model_version(os.fstat(source.fileno())) != version:
            return None
        if "catalog_size" in model.files:
            return int(model["catalog_size"])
        return catalog().count()


# 좋아요/싫어요 개수 출력
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def like_unlike_count(request):
    user = request.user
    like_unlike_count = ratings_in_catalog().filter(user_id=user.pk).count()
    try:
        path = Path(settings.BASE_DIR) / "movie_model.npz"
        version = model_version(path.stat())
        size = trained_catalog_size(path, version)
    except FileNotFoundError:
        version = size = None
    return JsonResponse({"like_unlike_count": like_unlike_count, "model_version": version,
                         "catalog_size": size})

@api_view(['GET'])
def user_reviews(request, user_id):
    User = get_user_model()
    user = User.objects.get(pk=user_id)
    reviews = review_rows(request.user).filter(user=user).select_related('movie').prefetch_related('movie__genres')
    serializer = ReviewWithMovieSerializer(reviews, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def make_recommendations(request):
    model_path = Path(settings.BASE_DIR) / "movie_model.npz"

    try:
        with model_path.open("rb") as source, np.load(source, allow_pickle=False) as model:
            version = model_version(os.fstat(source.fileno()))
            size = int(model["catalog_size"]) if "catalog_size" in model.files else None
            beta = model["beta"]
            movie_ids = model["movie_ids"]
    except FileNotFoundError:
        return Response(
            {"detail": "추천 모델을 준비 중입니다."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    ratings = list(
        ratings_in_catalog().filter(user=request.user)
        .values_list("movie_id", "like")
    )
    rated_ids = {movie_id for movie_id, _ in ratings}
    liked_ids = {movie_id for movie_id, like in ratings if like == 1}

    liked_columns = np.flatnonzero(np.isin(movie_ids, list(liked_ids)))
    theta = infer_user_theta(beta, liked_columns)

    scores = theta @ beta
    ranked_columns = np.argsort(-scores, kind="stable")
    eligible = set(catalog().values_list("pk", flat=True))
    recommendations = [
        int(movie_ids[column])
        for column in ranked_columns
        if movie_ids[column] in eligible and movie_ids[column] not in rated_ids
    ][:10]

    return JsonResponse({"recommendations": recommendations, "model_version": version,
                         "reasons": reasons(beta, theta, movie_ids, liked_columns, recommendations),
                         "catalog_size": size, "rating_count": len(ratings)})
    

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_review(request, movie_pk, review_pk):
    review = get_object_or_404(Review.objects.filter(movie__in=catalog()), pk=review_pk, movie__pk=movie_pk)
    
    # 리뷰 작성자와 현재 사용자가 같은지 확인
    if review.user != request.user:
        return Response({'error': 'You do not have permission to delete this review.'}, 
                        status=status.HTTP_403_FORBIDDEN)
    
    review.delete()
    return Response({'message': 'Review successfully deleted.'}, 
                    status=status.HTTP_204_NO_CONTENT)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_review(request, movie_pk, review_pk):
    review = get_object_or_404(Review.objects.filter(movie__in=catalog()), pk=review_pk, movie__pk=movie_pk)
    
    # 리뷰 작성자와 현재 사용자가 같은지 확인
    if review.user != request.user:
        return Response({'error': 'You do not have permission to update this review.'}, 
                        status=status.HTTP_403_FORBIDDEN)
    
    serializer = ReviewSerializer(review, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def userGenre_count(request):
    user = request.user
    genre_preferences = UserGenrePreference.objects.filter(user=user).order_by('-count')
    serializer = UserGenrePreferenceSerializer(genre_preferences, many=True)
    return Response(serializer.data)
    
    pass

# 챗봇
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def chatbot_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')

            if not user_message:
                return JsonResponse({'error': 'Message is required.'}, status=400)

            # GPT와 대화
            user = request.user
            gpt_response = chat_with_gpt(user, user_message)

            return JsonResponse({'response': gpt_response})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Invalid request method.'}, status=405)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def initial_chat_view(request):
    user = request.user
    chat_history = ChatMessage.objects.filter(user=user).exists()  # 기록 확인

    if chat_history:
        # 이전 대화 기록이 있는 경우
        first_message = {
            "role": "도우미",
            "content": "다시 오셨네요! 무엇을 도와드릴까요?"
        }
    else:
        # 첫 대화인 경우
        first_message = {
            "role": "도우미",
            "content": "안녕하세요! 처음 만나 뵙게 되어 반가워요. \n저는 이 사이트의 챗봇이에요. 사이트 이용 방법이나 궁금한 점을 알려드릴게요. \n이곳에서는 좋아요를 누른 영화들을 바탕으로 취향에 맞는 영화를 추천받을 수 있어요. \n또한, 다른 사용자들이 좋아하는 영화와 리뷰를 확인해 볼 수도 있답니다. \n궁금한 점이 있다면 언제든 물어보세요! "
        }

    return JsonResponse(first_message)