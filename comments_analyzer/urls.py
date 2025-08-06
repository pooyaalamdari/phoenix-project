# comments_analyzer/urls.py (فایل جدید)
from django.urls import path
from . import views

app_name = 'comments_analyzer'

urlpatterns = [
    path('', views.analyze_comments_view, name='report'),
]