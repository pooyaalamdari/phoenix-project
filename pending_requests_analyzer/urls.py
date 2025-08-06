# pending_requests_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'pending_requests_analyzer'

urlpatterns = [
    path('', views.analyze_pending_requests_view, name='report'),
]