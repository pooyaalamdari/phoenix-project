# time_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'time_analyzer'

urlpatterns = [
    path('', views.analyze_time_spent_view, name='report'),
]