# ghost_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'ghost_analyzer'

urlpatterns = [
    path('', views.analyze_ghosts_view, name='report'),
]