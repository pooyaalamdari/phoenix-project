# link_history_analyzer/views.py (نسخه اصلاح‌شده با تابع fix_encoding)
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from datetime import datetime
from collections import Counter
from urllib.parse import urlparse

def fix_encoding(text):
    """
    تابعی برای تعمیر متن‌هایی که به اشتباه کدگذاری شده‌اند.
    """
    try:
        # این دو خط، متن خراب را به بایت‌های اصلی برگردانده و سپس با فرمت صحیح UTF-8 می‌خواند
        return text.encode('latin1').decode('utf-8')
    except:
        # اگر متنی خراب نباشد، همان را برمی‌گرداند
        return text

@login_required
def analyze_link_history_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'link_history.json' in files:
            json_file_path = os.path.join(root, 'link_history.json')
            break

    if not json_file_path:
        context['error'] = 'فایل link_history.json در فایل ZIP شما یافت نشد.'
        return render(request, 'link_history_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            link_history_raw = json.load(f)

        if not link_history_raw:
            context['error'] = 'هیچ لینکی برای تحلیل یافت نشد.'
            return render(request, 'link_history_analyzer/report.html', context)

        link_events = []
        domains = []
        
        for event in link_history_raw:
            timestamp = event.get('timestamp')
            label_values = event.get('label_values', [])
            
            url = ""
            title = ""
            
            for item in label_values:
                if item.get('label') == 'Website link you visited':
                    url = item.get('value')
                elif item.get('label') == 'Title of website page you visited':
                    # ******** خط اصلاح شده اینجاست ********
                    # ما عنوان خام را با تابع خودمان تعمیر می‌کنیم
                    raw_title = item.get('value', '')
                    title = fix_encoding(raw_title)
                    # *************************************
            
            if url and timestamp:
                link_events.append({
                    'url': url,
                    'title': title,
                    'date': datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M')
                })
                domain = urlparse(url).netloc
                if domain:
                    domains.append(domain)
        
        domain_counts = Counter(domains)
        top_domains = domain_counts.most_common(20)
        
        context['link_events'] = link_events
        context['top_domains'] = top_domains

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'link_history_analyzer/report.html', context)