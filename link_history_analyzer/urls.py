# link_history_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'link_history_analyzer'

urlpatterns = [
    path('', views.analyze_link_history_view, name='report'),
]