# liked_posts_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'liked_posts_analyzer'

urlpatterns = [
    path('', views.analyze_liked_posts_view, name='report'),
]