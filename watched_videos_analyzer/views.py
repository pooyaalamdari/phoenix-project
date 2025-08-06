# watched_videos_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from collections import Counter

@login_required
def analyze_watched_videos_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'videos_watched.json' in files:
            json_file_path = os.path.join(root, 'videos_watched.json')
            break

    if not json_file_path:
        context['error'] = 'فایل videos_watched.json در فایل ZIP شما یافت نشد.'
        return render(request, 'watched_videos_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        watched_videos_raw = data.get("impressions_history_videos_watched", [])
        
        if not watched_videos_raw:
            context['error'] = 'هیچ ویدیوی مشاهده شده‌ای برای تحلیل یافت نشد.'
            return render(request, 'watched_videos_analyzer/report.html', context)

        # استخراج نام کاربری سازندگان ویدیو
        authors = [
            item['string_map_data']['Author']['value'] 
            for item in watched_videos_raw 
            if 'Author' in item.get('string_map_data', {})
        ]
        
        # شمارش تکرار هر سازنده
        author_counts = Counter(authors)
        top_authors = author_counts.most_common(30)
        
        context['top_authors'] = top_authors
        context['total_videos_watched'] = len(watched_videos_raw)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'watched_videos_analyzer/report.html', context)