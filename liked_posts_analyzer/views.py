# liked_posts_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from collections import Counter

@login_required
def analyze_liked_posts_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'liked_posts.json' in files:
            json_file_path = os.path.join(root, 'liked_posts.json')
            break

    if not json_file_path:
        context['error'] = 'فایل liked_posts.json در فایل ZIP شما یافت نشد.'
        return render(request, 'liked_posts_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        liked_media_list = data.get("likes_media_likes", [])
        if not liked_media_list:
            context['error'] = 'هیچ پست لایک شده‌ای برای تحلیل در فایل یافت نشد.'
            return render(request, 'liked_posts_analyzer/report.html', context)
        
        # استخراج نام کاربری سازندگان محتوا از فیلد 'title'
        creator_usernames = [item['title'] for item in liked_media_list if 'title' in item]
        
        # شمارش تکرار هر نام کاربری
        creator_counts = Counter(creator_usernames)
        
        # پیدا کردن ۳۰ حساب کاربری برتر
        top_creators = creator_counts.most_common(30)
        
        context['top_creators'] = top_creators
        return render(request, 'liked_posts_analyzer/report.html', context)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'
        return render(request, 'liked_posts_analyzer/report.html', context)