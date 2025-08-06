# posts_analyzer/views.py (نسخه ساده‌شده بدون PDF)
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.conf import settings
import os
import json
from datetime import datetime
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

@login_required
def analyze_posts_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'posts_1.json' in files:
            json_file_path = os.path.join(root, 'posts_1.json')
            break

    if not json_file_path:
        context['error'] = 'فایل posts_1.json در فایل ZIP شما یافت نشد.'
        return render(request, 'posts_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            posts_list = json.load(f)

        if not posts_list:
            context['error'] = 'هیچ پستی برای تحلیل در فایل یافت نشد.'
            return render(request, 'posts_analyzer/report.html', context)

        timestamps = []
        fb_cross_post_count = 0
        
        for post in posts_list:
            if post.get('media'):
                media_item = post['media'][0]
                if 'creation_timestamp' in media_item:
                    timestamps.append(media_item['creation_timestamp'])
                if media_item.get("cross_post_source", {}).get("source_app") == "FB":
                    fb_cross_post_count += 1
        
        if not timestamps:
            context['error'] = 'هیچ داده زمانی برای تحلیل پست‌ها یافت نشد.'
            return render(request, 'posts_analyzer/report.html', context)

        # --- بخش اول: آمار کلی ---
        stats = {
            "total_posts": len(posts_list),
            "first_post_date": datetime.fromtimestamp(min(timestamps)).strftime('%Y-%m-%d'),
            "last_post_date": datetime.fromtimestamp(max(timestamps)).strftime('%Y-%m-%d'),
            "fb_cross_post_count": fb_cross_post_count
        }

        # --- بخش دوم: نقشه حرارتی زمان ارسال ---
        dates = [datetime.fromtimestamp(ts) for ts in timestamps]
        df = pd.DataFrame(dates, columns=['datetime'])
        df['day_of_week'] = df['datetime'].dt.day_name()
        df['hour'] = df['datetime'].dt.hour
        activity_counts = df.groupby(['day_of_week', 'hour']).size().reset_index(name='posts_count')
        heatmap_data = activity_counts.pivot_table(values='posts_count', index='day_of_week', columns='hour', fill_value=0)
        days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        heatmap_data = heatmap_data.reindex(days_order).fillna(0)
        for hour in range(24):
            if hour not in heatmap_data.columns: heatmap_data[hour] = 0
        heatmap_data = heatmap_data.sort_index(axis=1)

        plt.figure(figsize=(20, 8))
        ax = sns.heatmap(heatmap_data, cmap="cividis", linewidths=.5, annot=True, fmt='.0f')
        ax.set_title('Your Post Publishing Heatmap', fontsize=16)
        
        result_image_name = f'user_{request.user.id}_posts_heatmap.png'
        result_image_path_on_disk = os.path.join(settings.MEDIA_ROOT, result_image_name)
        plt.savefig(result_image_path_on_disk, bbox_inches='tight')
        plt.close()
        
        result_image_url = os.path.join(settings.MEDIA_URL, result_image_name)
        
        context = {
            'stats': stats,
            'result_image_url': result_image_url,
        }
        return render(request, 'posts_analyzer/report.html', context)

    except Exception as e:
        context = {'error': f'خطا در هنگام تحلیل فایل: {e}'}
        return render(request, 'posts_analyzer/report.html', context)