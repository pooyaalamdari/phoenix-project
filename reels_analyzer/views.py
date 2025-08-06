# reels_analyzer/views.py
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
    text = text.lower()
    text = re.sub(r'[^آ-یa-zA-Z0-9\s]', '', text)
    return text

@login_required
def analyze_reels_comments_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'reels_comments.json' in files:
            json_file_path = os.path.join(root, 'reels_comments.json')
            break

    if not json_file_path:
        context['error'] = 'فایل reels_comments.json در فایل ZIP شما یافت نشد.'
        return render(request, 'reels_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        comments_raw = data.get("comments_reels_comments", [])
        if not comments_raw:
            context['error'] = 'هیچ کامنتی برای ریلزها یافت نشد.'
            return render(request, 'reels_analyzer/report.html', context)

        comment_texts = [item['string_map_data']['Comment']['value'] for item in comments_raw if 'Comment' in item.get('string_map_data', {})]
        timestamps = [item['string_map_data']['Time']['timestamp'] for item in comments_raw if 'Time' in item.get('string_map_data', {})]

        # تحلیل ایموجی‌ها
        emoji_list = [char for text in comment_texts for char in re.findall(r'[^\w\s,.]', text)]
        top_emojis = Counter(emoji_list).most_common(20)

        # تحلیل کلمات کلیدی
        stop_words = set(['و', 'در', 'به', 'از', 'که', 'این', 'را', 'با', 'است'])
        word_list = [word for text in comment_texts for word in clean_text_for_words(text).split() if word not in stop_words and not word.isdigit()]
        top_words = Counter(word_list).most_common(20)

        # تحلیل نقشه حرارتی
        result_image_url = None
        if timestamps:
            dates = [datetime.fromtimestamp(ts) for ts in timestamps]
            df = pd.DataFrame(dates, columns=['datetime'])
            df['day_of_week'] = df['datetime'].dt.day_name()
            df['hour'] = df['datetime'].dt.hour
            activity_counts = df.groupby(['day_of_week', 'hour']).size().reset_index(name='count')
            heatmap_data = activity_counts.pivot_table(values='count', index='day_of_week', columns='hour', fill_value=0)
            days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            heatmap_data = heatmap_data.reindex(days_order).fillna(0)
            for hour in range(24):
                if hour not in heatmap_data.columns: heatmap_data[hour] = 0
            heatmap_data = heatmap_data.sort_index(axis=1)

            plt.figure(figsize=(20, 8))
            ax = sns.heatmap(heatmap_data, cmap="coolwarm", linewidths=.5, annot=True, fmt='.0f')
            ax.set_title('Reels Comment Activity Heatmap', fontsize=16)
            
            result_image_name = f'user_{request.user.id}_reels_comments_heatmap.png'
            result_image_path_on_disk = os.path.join(settings.MEDIA_ROOT, result_image_name)
            plt.savefig(result_image_path_on_disk, bbox_inches='tight')
            plt.close()
            
            result_image_url = os.path.join(settings.MEDIA_URL, result_image_name)

        context = {
            'top_emojis': top_emojis,
            'top_words': top_words,
            'result_image_url': result_image_url
        }

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'reels_analyzer/report.html', context)