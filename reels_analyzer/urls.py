# reels_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'reels_analyzer'

urlpatterns = [
    path('', views.analyze_reels_comments_view, name='report'),
]