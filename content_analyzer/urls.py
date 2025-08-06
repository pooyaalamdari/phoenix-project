# content_analyzer/urls.py (فایل جدید)
from django.urls import path
from . import views

app_name = 'content_analyzer'

urlpatterns = [
    path('', views.analyze_stories_view, name='report'),
]