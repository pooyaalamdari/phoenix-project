# core/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'), # صفحه اصلی پس از ورود
    path('upload/', views.upload_view, name='upload'), # صفحه آپلود فایل
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]