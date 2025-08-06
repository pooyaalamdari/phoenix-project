# viewed_posts_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from collections import Counter

@login_required
def analyze_viewed_posts_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'posts_viewed.json' in files:
            json_file_path = os.path.join(root, 'posts_viewed.json')
            break

    if not json_file_path:
        context['error'] = 'فایل posts_viewed.json در فایل ZIP شما یافت نشد.'
        return render(request, 'viewed_posts_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        viewed_posts_raw = data.get("impressions_history_posts_seen", [])
        
        if not viewed_posts_raw:
            context['error'] = 'هیچ پست مشاهده شده‌ای برای تحلیل یافت نشد.'
            return render(request, 'viewed_posts_analyzer/report.html', context)

        # استخراج نام کاربری سازندگان پست
        authors = [
            item['string_map_data']['Author']['value'] 
            for item in viewed_posts_raw 
            if 'Author' in item.get('string_map_data', {})
        ]
        
        # شمارش تکرار هر سازنده
        author_counts = Counter(authors)
        top_authors = author_counts.most_common(30)
        
        context['top_authors'] = top_authors
        context['total_posts_viewed'] = len(viewed_posts_raw)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'viewed_posts_analyzer/report.html', context)