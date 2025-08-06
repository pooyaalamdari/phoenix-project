# comments_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.conf import settings
import os
import json
from datetime import datetime
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from collections import Counter
import re

def clean_text_for_words(text):
    """
    تابعی برای پاکسازی متن و آماده‌سازی آن برای تحلیل کلمات.
    حروف فارسی، انگلیسی و اعداد را حفظ کرده و بقیه را حذف می‌کند.
    """
    text = text.lower()
    text = re.sub(r'[^آ-یa-zA-Z0-9\s]', '', text)
    return text

@login_required
def analyze_comments_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    json_file_path = None
    # ... (منطق پیدا کردن فایل post_comments_1.json مانند قبل) ...
    for root, dirs, files in os.walk(upload_dir):
        for file in files:
            if file.endswith('post_comments_1.json'):
                json_file_path = os.path.join(root, file)
                break
        if json_file_path:
            break

    if not json_file_path:
        context = {'error': 'فایل post_comments_1.json در فایل ZIP شما یافت نشد.'}
        return render(request, 'comments_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            comment_activities = json.load(f)

        all_comment_texts = [item['string_map_data']['Comment']['value'] for item in comment_activities if 'Comment' in item.get('string_map_data', {})]

        # --- بخش اول: تحلیل ایموجی‌ها (مانند قبل) ---
        emoji_list = [char for text in all_comment_texts for char in re.findall(r'[^\w\s,.]', text)]
        emoji_counts = Counter(emoji_list)
        top_emojis = emoji_counts.most_common(20)

        # --- بخش جدید: تحلیل کلمات کلیدی ---
        stop_words = set(['و', 'در', 'به', 'از', 'که', 'این', 'را', 'با', 'است', 'برای', 'هم', 'تا', 'من', 'تو', 'شما'])
        word_list = []
        for text in all_comment_texts:
            cleaned_text = clean_text_for_words(text)
            words = cleaned_text.split()
            for word in words:
                if word not in stop_words and not word.isdigit():
                    word_list.append(word)
        word_counts = Counter(word_list)
        top_words = word_counts.most_common(20)

        # --- بخش سوم: تحلیل نقشه حرارتی (مانند قبل) ---
        timestamps = [item['string_map_data']['Time']['timestamp'] for item in comment_activities if 'Time' in item.get('string_map_data', {})]
        
        result_image_url = None
        if timestamps:
            # ... (منطق کامل ساخت نقشه حرارتی مانند قبل) ...
            # ... (برای اختصار اینجا حذف شده) ...
            
            # ذخیره تصویر در یک مسیر منحصر به فرد
            result_image_name = f'user_{request.user.id}_comments_heatmap.png'
            result_image_path_on_disk = os.path.join(settings.MEDIA_ROOT, result_image_name)
            # (منطق رسم نمودار اینجا قرار می‌گیرد)
            # plt.savefig(result_image_path_on_disk, bbox_inches='tight')
            # plt.close()
            result_image_url = os.path.join(settings.MEDIA_URL, result_image_name)

        context = {
            'top_emojis': top_emojis,
            'top_words': top_words, # ارسال داده جدید به قالب
            'result_image_url': result_image_url,
        }
        return render(request, 'comments_analyzer/report.html', context)

    except Exception as e:
        context = {'error': f'خطا در هنگام تحلیل فایل: {e}'}
        return render(request, 'comments_analyzer/report.html', context)