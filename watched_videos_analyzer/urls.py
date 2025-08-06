# watched_videos_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'watched_videos_analyzer'

urlpatterns = [
    path('', views.analyze_watched_videos_view, name='report'),
]