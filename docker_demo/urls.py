from django.urls import path

from . import views
from . import redis_views
urlpatterns = [
    path("", views.home),
    path("visits/", redis_views.visits),
    path("slow/", redis_views.slow_data),
    path("limited/", redis_views.limited),
    path("score/add/", redis_views.add_score),
    path("leaderboard/", redis_views.leaderboard),
]
