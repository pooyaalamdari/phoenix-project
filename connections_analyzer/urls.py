# connections_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'connections_analyzer'

urlpatterns = [
    path('', views.analyze_connections_view, name='report'),
]