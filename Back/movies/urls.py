from . import social
from . import insights
from . import views, community
from django.urls import path, include

app_name = 'movies'
urlpatterns = [
    path("members/", social.members),
    path("members/<int:user_id>/", social.network),
    path("collections/", social.collections),
    path("collections/<int:pk>/", social.collection),
    path("collections/<int:pk>/movies/<int:movie_id>/", social.collection_movie),
    path("collections/<int:pk>/save/", social.save_collection),
    path("insights/<int:user_id>/", insights.insights),
    path("suggestions/", insights.suggestions),
    path('bookmarks/', community.bookmarks),
    path('<int:movie_pk>/bookmark/', community.bookmark),
    path('<int:movie_pk>/stars/', community.stars),
    path('<int:movie_pk>/reviews/<int:review_pk>/helpful/', community.helpful),
    path('taste/<int:user_id>/', community.taste),
    path('', views.index, name='index'),
    path('search/', views.search, name='search'),
    path('genre/', views.genre, name='genre'),
    path('genre/count/', views.userGenre_count, name='userGenre_count'),
    path('genre/<int:genre_id>/', views.movie_genre, name='movie_genre'), # 특정 장르(<str:genre>)가 포함된 영화 출력
    path('<int:movie_pk>/', views.movie_detail, name='movie_detail'),
    path('<int:movie_pk>/like/<int:preference>/', views.movie_like, name='movie_like'),
    path('<int:movie_pk>/reviews/', views.reviews, name='reviews'),
    path('<int:movie_pk>/reviews/create/', views.reviews, name='review_create'),
    path('<int:movie_pk>/reviews/<int:review_pk>/', views.delete_review, name='delete_review'),
    path('<int:movie_pk>/reviews/<int:review_pk>/update/', views.update_review, name='update_review'),
    path('liked/<int:user_id>/', views.liked_movies, name='liked_movies'),
    path('liked/count/', views.like_unlike_count, name='like_unlike_count'),
    path('user-reviews/<int:user_id>/', views.user_reviews, name='user_reviews'),
    path('recommendations/', views.make_recommendations, name='recommendations'),
    path('chatbot/', views.chatbot_view, name='chatbot'),
    path('chatbot/initial/', views.initial_chat_view, name='initial-chat'),
]
