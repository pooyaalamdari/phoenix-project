# off_platform_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from datetime import datetime

@login_required
def analyze_off_platform_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'your_activity_off_meta_technologies.json' in files:
            json_file_path = os.path.join(root, 'your_activity_off_meta_technologies.json')
            break

    if not json_file_path:
        context['error'] = 'فایل your_activity_off_meta_technologies.json یافت نشد.'
        return render(request, 'off_platform_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        off_platform_activity = data.get("apps_and_websites_off_meta_activity", [])
        
        if not off_platform_activity:
            context['error'] = 'هیچ فعالیت خارج از پلتفرمی برای تحلیل یافت نشد.'
            return render(request, 'off_platform_analyzer/report.html', context)
        
        # مرتب‌سازی فعالیت‌ها بر اساس آخرین رویداد هر کسب‌وکار
        def get_latest_timestamp(business):
            events = business.get('events', [])
            if not events:
                return 0
            return max(event.get('timestamp', 0) for event in events)

        off_platform_activity.sort(key=get_latest_timestamp, reverse=True)
        
        # تبدیل timestamp ها به تاریخ خوانا در هر رویداد
        for business in off_platform_activity:
            for event in business.get('events', []):
                ts = event.get('timestamp')
                if ts:
                    event['readable_date'] = datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M')

        context['off_platform_activity'] = off_platform_activity

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'off_platform_analyzer/report.html', context)