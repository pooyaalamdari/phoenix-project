# privacy_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from datetime import datetime

@login_required
def analyze_blocked_profiles_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'blocked_profiles.json' in files:
            json_file_path = os.path.join(root, 'blocked_profiles.json')
            break

    if not json_file_path:
        context['error'] = 'فایل blocked_profiles.json در فایل ZIP شما یافت نشد.'
        return render(request, 'privacy_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        blocked_list_raw = data.get("relationships_blocked_users", [])
        
        blocked_events = []
        for event in blocked_list_raw:
            try:
                username = event['title']
                timestamp = event['string_list_data'][0]['timestamp']
                block_date = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d')
                
                blocked_events.append({
                    'username': username,
                    'date': block_date
                })
            except (KeyError, IndexError):
                continue
        
        blocked_events.sort(key=lambda x: x['date'], reverse=True)
        
        context['blocked_events'] = blocked_events
        context['total_blocked'] = len(blocked_events)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'privacy_analyzer/report.html', context)


# privacy_analyzer/views.py

# ... (ایمپورت‌ها و تابع analyze_blocked_profiles_view از قبل وجود دارند) ...

@login_required
def analyze_restricted_profiles_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'restricted_profiles.json' in files:
            json_file_path = os.path.join(root, 'restricted_profiles.json')
            break

    if not json_file_path:
        context['error'] = 'فایل restricted_profiles.json در فایل ZIP شما یافت نشد.'
        return render(request, 'privacy_analyzer/report_restricted.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        restricted_list_raw = data.get("relationships_restricted_users", [])
        
        restricted_events = []
        for event in restricted_list_raw:
            try:
                info = event['string_list_data'][0]
                username = info['value']
                timestamp = info['timestamp']
                restriction_date = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d')
                
                restricted_events.append({
                    'username': username,
                    'date': restriction_date
                })
            except (KeyError, IndexError):
                continue
        
        restricted_events.sort(key=lambda x: x['date'], reverse=True)
        
        context['restricted_events'] = restricted_events
        context['total_restricted'] = len(restricted_events)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'privacy_analyzer/report_restricted.html', context)