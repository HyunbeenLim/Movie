from rest_framework import serializers
from .models import Movie, Genre, Review, UserMovieLike, UserGenrePreference

class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = '__all__'

class UserMovieLikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserMovieLike
        fields = '__all__'


class MovieListSerializer(serializers.ModelSerializer):
    is_liked = serializers.SerializerMethodField()  # 좋아요 상태
    is_disliked = serializers.SerializerMethodField()  # 싫어요 상태
    genres = GenreSerializer(many=True, read_only=True)
    class Meta:
        model = Movie
        fields = '__all__'

    def get_is_liked(self, obj):
        return self.context["ratings"].get(obj.pk) == 1

    def get_is_disliked(self, obj):
        return self.context["ratings"].get(obj.pk) == 0


class MovieSerializer(serializers.ModelSerializer):

    genres = GenreSerializer(many=True, read_only=True)

    class Meta:
        model = Movie
        fields = '__all__'

class GenreListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = '__all__'


# class ReviewSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Review
#         fields = '__all__'
#         read_only_fields = ('user','movie','user_likes')

class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')
    nickname = serializers.ReadOnlyField(source='user.nickname')
    rating = serializers.FloatField(source='current_score', read_only=True, default=None)
    helpful = serializers.BooleanField(read_only=True, default=False)
    helpful_count = serializers.IntegerField(read_only=True, default=0)
    content = serializers.CharField(max_length=200)

    class Meta:
        model = Review
        fields = ['id', 'movie', 'user', 'username', 'nickname', 'helpful', 'helpful_count', 'content', 'spoiler', 'rating', 'created_at']
        read_only_fields = ['user', 'movie']

class ReviewWithMovieSerializer(serializers.ModelSerializer):
    movie = MovieSerializer()
    rating = serializers.FloatField(source='current_score', read_only=True, default=None)

    class Meta:
        model = Review
        fields = ['id', 'content', 'spoiler', 'rating', 'movie', 'created_at']

class UserGenrePreferenceSerializer(serializers.ModelSerializer):
    genre_id = serializers.IntegerField(source='genre.id')
    genre_name = serializers.CharField(source='genre.genre')

    class Meta:
        model = UserGenrePreference
        fields = ['genre_id', 'genre_name', 'count']