from django.db import transaction
from django.db.models import Count, Exists, OuterRef, Q, Value
from django.db.models.functions import Replace
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .catalog import catalog
from .models import Collection, Movie, User


class CollectionForm(serializers.ModelSerializer):
    class Meta:
        model = Collection
        fields = ("title", "description", "public")


def users():
    return User.objects.filter(is_active=True)


@api_view(["GET"])
def members(request):
    q = "".join(request.GET.get("q", "").split())[:30]
    if not q:
        return Response([])
    rows = users().alias(name=Replace("nickname", Value(" "), Value(""))).filter(
        name__icontains=q).annotate(fans=Count("followers", filter=Q(followers__is_active=True)))
    return Response(list(rows.order_by("-fans", "nickname").values("id", "nickname", "fans")[:30]))


@api_view(["GET", "PUT", "DELETE"])
def network(request, user_id):
    person = get_object_or_404(users(), pk=user_id)
    me = request.user
    if request.method != "GET":
        if not me.is_authenticated:
            return Response(status=401)
        if person.pk == me.pk:
            return Response(status=400)
        if request.method == "PUT":
            me.followings.add(person)
        else:
            me.followings.remove(person)

    def names(manager):
        return list(manager.filter(is_active=True).order_by("nickname").values("id", "nickname"))

    return Response({"followers": names(person.followers), "following": names(person.followings)})


def visible(user):
    allowed = Q(public=True)
    if user.is_authenticated:
        allowed |= Q(owner=user)
    return Collection.objects.filter(allowed, owner__is_active=True).select_related("owner")


def summary(item):
    return {"id": item.pk, "owner": item.owner_id, "nickname": item.owner.nickname,
            "title": item.title, "description": item.description, "public": item.public}


@api_view(["GET", "POST"])
def collections(request):
    me = request.user
    if request.method == "POST":
        if not me.is_authenticated:
            return Response(status=401)
        form = CollectionForm(data=request.data)
        form.is_valid(raise_exception=True)
        movie_id = request.data.get("movie_id")
        movie = None
        if movie_id is not None:
            movie = get_object_or_404(catalog(), pk=serializers.IntegerField(min_value=1).run_validation(movie_id))
        with transaction.atomic():
            item = form.save(owner=me)
            if movie:
                item.movies.add(movie)
        return Response(summary(item), status=201)

    rows = visible(me)
    scope = request.GET.get("scope")
    if scope in ("saved", "following"):
        if not me.is_authenticated:
            return Response(status=401)
        if scope == "saved":
            rows = rows.filter(saved_by=me, public=True)
        else:
            rows = rows.filter(owner__in=me.followings.all(), public=True)
    else:
        owner = serializers.IntegerField(min_value=1).run_validation(request.GET.get("owner"))
        rows = rows.filter(owner_id=owner)
    entries = Collection.movies.through.objects.filter(collection_id=OuterRef("pk"), movie__in=catalog())
    movie_id = request.GET.get("movie")
    if movie_id:
        entries = entries.filter(movie_id=serializers.IntegerField(min_value=1).run_validation(movie_id))
    rows = rows.annotate(total=Count("movies", filter=Q(movies__in=catalog())), contains=Exists(entries)).order_by("-updated", "-pk")
    return Response([{**summary(c), "count": c.total, "contains": c.contains} for c in rows])


@api_view(["GET", "PATCH", "DELETE"])
def collection(request, pk):
    item = get_object_or_404(visible(request.user), pk=pk)
    if request.method != "GET":
        if request.user.pk != item.owner_id:
            return Response(status=403)
        if request.method == "DELETE":
            item.delete()
            return Response(status=204)
        form = CollectionForm(item, data=request.data, partial=True)
        form.is_valid(raise_exception=True)
        form.save()
    movies = item.movies.filter(pk__in=catalog()).order_by("-released_date", "pk").values("id", "title", "poster")
    return Response({**summary(item), "movies": list(movies),
                     "saved": request.user.is_authenticated and item.saved_by.filter(pk=request.user.pk).exists()})


@api_view(["PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def collection_movie(request, pk, movie_id):
    item = get_object_or_404(Collection, pk=pk, owner=request.user)
    movie = get_object_or_404(catalog(), pk=movie_id)
    with transaction.atomic():
        if request.method == "PUT":
            item.movies.add(movie)
        else:
            item.movies.remove(movie)
        item.save(update_fields=["updated"])
    return Response(status=204)


@api_view(["PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def save_collection(request, pk):
    item = get_object_or_404(visible(request.user), pk=pk, public=True)
    if item.owner_id == request.user.pk:
        return Response(status=400)
    if request.method == "PUT":
        item.saved_by.add(request.user)
    else:
        item.saved_by.remove(request.user)
    return Response(status=204)
