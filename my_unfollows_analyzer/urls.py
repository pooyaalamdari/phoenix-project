# my_unfollows_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'my_unfollows_analyzer' # <--- تغییر نام یافت

urlpatterns = [
    path('', views.analyze_unfollowers_view, name='report'),
]