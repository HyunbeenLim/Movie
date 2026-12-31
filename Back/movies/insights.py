from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import connection
from django.db.models import Q, Value, TextField
from django.db.models.functions import Cast, Replace
from django.db.models.expressions import RawSQL
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .catalog import catalog, ratings_in_catalog
from .models import Movie, UserMovieLike
from .recommender_system import infer_user_theta

MIN_LIKES = 5


def search_movies(movies, query):
    # SQLite stores non-ASCII JSON strings with escapes. Search decoded names.
    query = "".join(query.split())
    def compact(field):
        plain = Replace(Cast(field, TextField()), Value(" "), Value(""), output_field=TextField())
        return Replace(plain, Value("　"), Value(""), output_field=TextField())

    movies = movies.alias(search_title=compact("title"))
    match = Q(search_title__icontains=query)
    if connection.vendor == "sqlite":
        people = RawSQL("""
            SELECT m.id FROM movies_movie m
            WHERE EXISTS (SELECT 1 FROM json_each(m.directors)
                          WHERE instr(lower(replace(replace(value, ' ', ''), '　', '')), lower(%s)) > 0)
               OR EXISTS (SELECT 1 FROM json_each(m.cast_names)
                          WHERE instr(lower(replace(replace(value, ' ', ''), '　', '')), lower(%s)) > 0)
        """, (query, query))
        return movies.filter(match | Q(pk__in=people))
    return movies.alias(crew=compact("directors"), actors=compact("cast_names")).filter(
        match | Q(crew__icontains=query) | Q(actors__icontains=query))


@api_view(["GET"])
def suggestions(request):
    q = request.GET.get("q", "").strip()[:100]
    if not q:
        return Response([])
    rows = search_movies(catalog(), q).order_by("-avg_rating", "pk")
    return Response(list(rows.values("id", "title", "poster", "released_date",
                                     "directors", "cast_names")[:6]))


def reasons(beta, theta, ids, liked, recommendations):
    if not len(liked):
        return {}
    columns = {int(pk): i for i, pk in enumerate(ids)}
    refs = {}
    for pk in recommendations:
        topic = int(np.argmax(theta * beta[:, columns[pk]]))
        weights = beta[topic, liked]
        if weights.max() > 0 and beta[topic, columns[pk]] > 0:
            refs[pk] = int(ids[liked[weights.argmax()]])
    names = dict(catalog().filter(pk__in=refs.values()).values_list("pk", "title"))
    return {pk: names[ref] for pk, ref in refs.items() if ref in names}


def similarity(a, b):
    score = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    return round(float(np.clip(score, 0, 1)) * 100, 1)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def insights(request, user_id):
    User = get_user_model()
    get_object_or_404(User, pk=user_id, is_active=True)
    me = request.user.pk
    own = user_id == me
    likes = ratings_in_catalog().filter(like=1, user__is_active=True)
    guide = own and request.GET.get("guide") == "1"
    if not own or guide:
        likes = likes.filter(user_id__in=[me, user_id])
    by_user = defaultdict(set)
    for uid, mid in likes.values_list("user_id", "movie_id"):
        by_user[uid].add(mid)
    result = {"minimum": MIN_LIKES, "topics": [], "matches": [], "genres": []}
    if not own:
        result["common"] = list(catalog().filter(pk__in=by_user[me] & by_user[user_id])
                                .order_by("-avg_rating", "pk").values("id", "title", "poster"))
    if own and not guide:
        genres = Counter(catalog().filter(pk__in=by_user[me], genres__isnull=False)
                         .values_list("genres__genre", flat=True))
        result["genres"] = genres.most_common(5)
    try:
        with np.load(Path(settings.BASE_DIR) / "movie_model.npz", allow_pickle=False) as model:
            beta, ids = model["beta"], model["movie_ids"]
    except FileNotFoundError:
        return Response({**result, "unavailable": True})
    columns = {int(pk): i for i, pk in enumerate(ids)}

    def evidence(uid):
        return sorted(columns[pk] for pk in by_user[uid] if pk in columns)

    mine = evidence(me)
    result["used"] = len(mine)
    if len(mine) < MIN_LIKES:
        return Response(result)
    theta = infer_user_theta(beta, np.asarray(mine))
    if not own:
        other = evidence(user_id)
        if len(other) >= MIN_LIKES:
            result["score"] = similarity(theta, infer_user_theta(beta, np.asarray(other)))
        return Response(result)

    if guide:
        top = [[int(ids[j]) for j in np.argsort(-row)[:3]] for row in beta]
        titles = dict(catalog().filter(pk__in=sum(top, [])).values_list("pk", "title"))
        result["topics"] = [
            {"percent": round(float(theta[i]) * 100, 1),
             "examples": [titles[pk] for pk in top[i] if pk in titles]}
            for i in np.argsort(-theta)
        ]
        return Response(result)
    scores = []
    for uid in by_user:
        if uid == me:
            continue
        items = evidence(uid)
        if len(items) >= MIN_LIKES:
            scores.append((similarity(theta, infer_user_theta(beta, np.asarray(items))), uid))
    best = sorted(scores, reverse=True)[:5]
    names = dict(User.objects.filter(pk__in=[uid for _, uid in best]).values_list("pk", "nickname"))
    result["matches"] = [{"id": uid, "name": names[uid] or "회원", "score": score}
                         for score, uid in best if uid in names]
    return Response(result)
