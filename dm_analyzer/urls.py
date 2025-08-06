# dm_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'dm_analyzer'

urlpatterns = [
    path('', views.analyze_dms_view, name='report'),
]