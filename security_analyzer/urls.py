# security_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'security_analyzer'

urlpatterns = [
    path('', views.login_activity_view, name='report'),
]