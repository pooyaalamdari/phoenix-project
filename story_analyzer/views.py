# story_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.conf import settings
import os
import json
import io
from datetime import datetime
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

@login_required
def analyze_story_likes_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        for file in files:
            if file.endswith('story_likes.json'):
                json_file_path = os.path.join(root, file)
                break
        if json_file_path:
            break

    if not json_file_path:
        context = {'error': 'فایل story_likes.json در فایل ZIP شما یافت نشد.'}
        return render(request, 'story_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        like_activities = data.get("story_activities_story_likes", [])
        timestamps = [item['string_list_data'][0]['timestamp'] for item in like_activities if item.get('string_list_data')]

        if not timestamps:
            context = {'error': 'هیچ داده‌ای برای تحلیل در story_likes.json یافت نشد.'}
            return render(request, 'story_analyzer/report.html', context)

        dates = [datetime.fromtimestamp(ts) for ts in timestamps]
        df = pd.DataFrame(dates, columns=['datetime'])
        df['day_of_week'] = df['datetime'].dt.day_name()
        df['hour'] = df['datetime'].dt.hour
        activity_counts = df.groupby(['day_of_week', 'hour']).size().reset_index(name='likes_count')
        heatmap_data = activity_counts.pivot_table(values='likes_count', index='day_of_week', columns='hour', fill_value=0)
        days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        heatmap_data = heatmap_data.reindex(days_order).fillna(0)
        for hour in range(24):
            if hour not in heatmap_data.columns: heatmap_data[hour] = 0
        heatmap_data = heatmap_data.sort_index(axis=1)

        plt.figure(figsize=(20, 8))
        ax = sns.heatmap(heatmap_data, cmap="viridis", linewidths=.5, annot=True, fmt='.0f')
        ax.set_title('Audience Activity Heatmap (Based on Story Likes)', fontsize=16)
        
        result_image_name = f'user_{request.user.id}_story_likes_heatmap.png'
        result_image_path_on_disk = os.path.join(settings.MEDIA_ROOT, result_image_name)
        plt.savefig(result_image_path_on_disk, bbox_inches='tight')
        plt.close()
        
        result_image_url = os.path.join(settings.MEDIA_URL, result_image_name)
        
        context = {'result_image_url': result_image_url}
        return render(request, 'story_analyzer/report.html', context)

    except Exception as e:
        context = {'error': f'خطا در هنگام تحلیل فایل: {e}'}
        return render(request, 'story_analyzer/report.html', context)