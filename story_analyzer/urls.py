# story_analyzer/urls.py (فایل جدید)
from django.urls import path
from . import views

app_name = 'story_analyzer'

urlpatterns = [
    path('', views.analyze_story_likes_view, name='report'),
]