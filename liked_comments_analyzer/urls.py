# liked_comments_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'liked_comments_analyzer'

urlpatterns = [
    path('', views.analyze_liked_comments_view, name='report'),
]