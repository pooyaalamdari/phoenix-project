# strategy_analyzer/urls.py (فایل جدید)
from django.urls import path
from . import views

app_name = 'strategy_analyzer'

urlpatterns = [
    path('', views.analyze_strategy_view, name='report'),
]