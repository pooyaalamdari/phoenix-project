# security_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from datetime import datetime

@login_required
def login_activity_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    # جستجو برای پیدا کردن فایل در مسیرهای تو در تو
    for root, dirs, files in os.walk(upload_dir):
        if 'login_activity.json' in files:
            json_file_path = os.path.join(root, 'login_activity.json')
            break

    if not json_file_path:
        context['error'] = 'فایل login_activity.json در فایل ZIP شما یافت نشد.'
        return render(request, 'security_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        login_history_raw = data.get("account_history_login_history", [])
        
        login_events = []
        for event in login_history_raw:
            smd = event.get('string_map_data', {})
            timestamp = smd.get('Time', {}).get('timestamp')
            ip_address = smd.get('IP Address', {}).get('value')
            user_agent = smd.get('User Agent', {}).get('value')

            if timestamp:
                login_time = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
                login_events.append({
                    'time': login_time,
                    'ip': ip_address,
                    'device': user_agent
                })
        
        # مرتب‌سازی بر اساس زمان، از جدیدترین به قدیمی‌ترین
        login_events.sort(key=lambda x: x['time'], reverse=True)
        
        context['login_events'] = login_events

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'security_analyzer/report.html', context)