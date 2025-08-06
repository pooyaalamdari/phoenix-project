# off_platform_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'off_platform_analyzer'

urlpatterns = [
    path('', views.analyze_off_platform_view, name='report'),
]