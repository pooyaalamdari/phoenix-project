# privacy_analyzer/urls.py
from django.urls import path
from . import views

app_name = 'privacy_analyzer'

urlpatterns = [
    # مسیر قبلی برای حساب‌های بلاک شده
    path('blocked/', views.analyze_blocked_profiles_view, name='report_blocked'),
    # مسیر جدید برای حساب‌های محدود شده
    path('restricted/', views.analyze_restricted_profiles_view, name='report_restricted'),
]