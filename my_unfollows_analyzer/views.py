# unfollowers_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from datetime import datetime

@login_required
def analyze_unfollowers_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'recently_unfollowed_profiles.json' in files:
            json_file_path = os.path.join(root, 'recently_unfollowed_profiles.json')
            break

    if not json_file_path:
        context['error'] = 'فایل recently_unfollowed_profiles.json در فایل ZIP شما یافت نشد.'
        return render(request, 'unfollowers_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        unfollowed_list_raw = data.get("relationships_unfollowed_users", [])
        
        unfollow_events = []
        for event in unfollowed_list_raw:
            try:
                # استخراج اطلاعات از ساختار فایل
                info = event['string_list_data'][0]
                username = info['value']
                timestamp = info['timestamp']
                unfollow_date = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d')
                
                unfollow_events.append({
                    'username': username,
                    'date': unfollow_date
                })
            except (KeyError, IndexError):
                # نادیده گرفتن رکوردهایی که ساختار مورد انتظار را ندارند
                continue
        
        # مرتب‌سازی لیست بر اساس تاریخ، از جدیدترین به قدیمی‌ترین
        unfollow_events.sort(key=lambda x: x['date'], reverse=True)
        
        context['unfollow_events'] = unfollow_events
        context['total_unfollows'] = len(unfollow_events)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'unfollowers_analyzer/report.html', context)