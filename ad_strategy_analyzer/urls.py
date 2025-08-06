# ad_strategy_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'ad_strategy_analyzer'

urlpatterns = [
    path('', views.analyze_ad_strategy_view, name='report'),
]