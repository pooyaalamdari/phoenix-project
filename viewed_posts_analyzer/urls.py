# viewed_posts_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'viewed_posts_analyzer'

urlpatterns = [
    path('', views.analyze_viewed_posts_view, name='report'),
]