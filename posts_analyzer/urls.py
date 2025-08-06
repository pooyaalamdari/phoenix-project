# posts_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'posts_analyzer'

urlpatterns = [
    path('', views.analyze_posts_view, name='report'),
]