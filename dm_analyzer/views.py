# dm_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from collections import Counter

@login_required
def analyze_dms_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    message_files = []
    # پیدا کردن تمام فایل‌های message_1.json در تمام زیرپوشه‌های inbox
    inbox_path = os.path.join(upload_dir, 'your_instagram_activity', 'messages', 'inbox')
    if os.path.exists(inbox_path):
        for root, dirs, files in os.walk(inbox_path):
            if 'message_1.json' in files:
                message_files.append(os.path.join(root, 'message_1.json'))

    if not message_files:
        context['error'] = 'هیچ فایل پیامی برای تحلیل یافت نشد.'
        return render(request, 'dm_analyzer/report.html', context)

    try:
        conversation_stats = []
        for file_path in message_files:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # استخراج نام شرکت‌کنندگان و تعداد پیام‌ها
            participants = [p.get('name') for p in data.get('participants', [])]
            # حذف نام کاربری خودمان از لیست شرکت‌کنندگان
            other_participants = [p for p in participants if p != request.user.username]
            
            conversation_partner = other_participants[0] if other_participants else "Unknown"
            message_count = len(data.get('messages', []))
            
            conversation_stats.append({
                'partner': conversation_partner,
                'message_count': message_count
            })
        
        # مرتب‌سازی گفتگوها بر اساس تعداد پیام‌ها، از بیشترین به کمترین
        conversation_stats.sort(key=lambda x: x['message_count'], reverse=True)
        
        context['top_conversations'] = conversation_stats[:30] # نمایش ۳۰ گفتگوی برتر

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل‌ها: {e}'

    return render(request, 'dm_analyzer/report.html', context)