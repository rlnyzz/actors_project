from django.urls import path
from . import views

app_name = "actors"

urlpatterns = [
    path("", views.ActorListView.as_view(), name="list"),
    path("<int:pk>/", views.ActorDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", views.ActorUpdateView.as_view(), name="edit"),
    path("create/", views.ActorCreateView.as_view(), name="create"),
    path("movies/", views.MovieListView.as_view(), name="movies"),
    path("movies/<slug:slug>/", views.MovieDetailView.as_view(), name="movie_detail"),
    path("statistics/", views.StatisticsView.as_view(), name="statistics"),
]
