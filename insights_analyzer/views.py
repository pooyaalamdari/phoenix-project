# insights_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json

@login_required
def insights_report_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'content_interactions.json' in files:
            json_file_path = os.path.join(root, 'content_interactions.json')
            break

    if not json_file_path:
        context['error'] = 'فایل content_interactions.json در فایل ZIP شما یافت نشد.'
        return render(request, 'insights_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # استخراج داده‌های اصلی از اولین آیتم لیست
        insights_data = data.get("organic_insights_interactions", [{}])[0].get("string_map_data", {})
        
        # یک تابع کمکی برای استخراج مقدار از هر کلید
        def get_value(key):
            return insights_data.get(key, {}).get('value')

        # استخراج تمام KPI ها از فایل
        kpis = {
            'date_range': get_value('Date Range'),
            'accounts_engaged': get_value('Accounts engaged'),
            'accounts_engaged_delta': get_value('Accounts Engaged Delta'),
            'content_interactions': get_value('Content Interactions'),
            'content_interactions_delta': get_value('Content Interactions Delta'),
            'post_interactions': get_value('Post Interactions'),
            'post_likes': get_value('Post Likes'),
            'post_comments': get_value('Post Comments'),
            'post_shares': get_value('Post Shares'),
            'post_saves': get_value('Post Saves'),
            'story_interactions': get_value('Story Interactions'),
            'reels_interactions': get_value('Reels Interactions'),
            'reels_likes': get_value('Reels Likes'),
            'engaged_by_follow_type': get_value('Engaged Account By Follow Type'),
        }
        
        context['kpis'] = kpis

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'insights_analyzer/report.html', context)