# shopping_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'shopping_analyzer'

urlpatterns = [
    path('', views.analyze_shopping_view, name='report'),
]