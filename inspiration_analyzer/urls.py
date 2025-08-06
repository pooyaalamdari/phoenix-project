# inspiration_analyzer/urls.py (فایل جدید)
from django.urls import path
from . import views

app_name = 'inspiration_analyzer'

urlpatterns = [
    path('', views.analyze_inspiration_view, name='report'),
]