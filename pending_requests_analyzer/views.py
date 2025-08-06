# pending_requests_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from datetime import datetime

@login_required
def analyze_pending_requests_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'pending_follow_requests.json' in files:
            json_file_path = os.path.join(root, 'pending_follow_requests.json')
            break

    if not json_file_path:
        context['error'] = 'فایل pending_follow_requests.json در فایل ZIP شما یافت نشد.'
        return render(request, 'pending_requests_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        pending_requests_raw = data.get("relationships_follow_requests_sent", [])
        
        if not pending_requests_raw:
            context['error'] = 'هیچ درخواست فالو در حال انتظاری یافت نشد.'
            return render(request, 'pending_requests_analyzer/report.html', context)

        pending_requests = []
        for item in pending_requests_raw:
            try:
                info = item['string_list_data'][0]
                username = info['value']
                timestamp = info['timestamp']
                date_sent = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d')
                
                pending_requests.append({
                    'username': username,
                    'date': date_sent
                })
            except (KeyError, IndexError):
                continue
        
        pending_requests.sort(key=lambda x: x['date'], reverse=True)
        
        context['pending_requests'] = pending_requests
        context['total_pending'] = len(pending_requests)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'pending_requests_analyzer/report.html', context)