# insights_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'insights_analyzer'

urlpatterns = [
    path('', views.insights_report_view, name='report'),
]