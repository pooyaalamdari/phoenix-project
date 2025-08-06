# time_analyzer/views.py (نسخه نهایی با Matplotlib Heatmap)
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
def analyze_time_spent_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'time_spent_on_instagram.json' in files:
            json_file_path = os.path.join(root, 'time_spent_on_instagram.json')
            break

    if not json_file_path:
        context['error'] = 'فایل time_spent_on_instagram.json یافت نشد.'
        return render(request, 'time_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            time_spent_data = json.load(f)

        daily_usage = {}
        all_intervals = []
        for day_data in time_spent_data:
            # پیدا کردن لیست بازه‌های زمانی
            intervals_vec = next((item.get('vec', []) for item in day_data.get('label_values', []) if item.get('label') == 'Intervals'), [])
            all_intervals.extend(intervals_vec)

        if not all_intervals:
            context['error'] = 'داده‌ای برای تحلیل زمان یافت نشد.'
            return render(request, 'time_analyzer/report.html', context)
        
        # تبدیل بازه‌های زمانی به DataFrame
        time_points = []
        for interval in all_intervals:
            start_time, end_time = None, None
            for point in interval.get('dict', []):
                if point.get('label') == 'Start time': start_time = point.get('timestamp_value')
                elif point.get('label') == 'End time': end_time = point.get('timestamp_value')
            if start_time and end_time:
                time_points.append({'timestamp': start_time, 'duration_seconds': end_time - start_time})

        df = pd.DataFrame(time_points)
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
        
        # محاسبه آمار کلی
        total_minutes = df['duration_seconds'].sum() / 60
        total_days_with_activity = df['datetime'].dt.date.nunique()
        average_minutes = total_minutes / total_days_with_activity if total_days_with_activity > 0 else 0

        context['stats'] = {
            'average_minutes': f"{average_minutes:.1f}",
            'total_days': total_days_with_activity
        }

        # تولید نقشه حرارتی
        df['day_of_week'] = df['datetime'].dt.day_name()
        df['hour'] = df['datetime'].dt.hour
        # به جای شمارش، مجموع دقایق را محاسبه می‌کنیم
        df['duration_minutes'] = df['duration_seconds'] / 60
        activity_heatmap = df.groupby(['day_of_week', 'hour'])['duration_minutes'].sum().reset_index()
        heatmap_data = activity_heatmap.pivot_table(values='duration_minutes', index='day_of_week', columns='hour', fill_value=0)
        days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        heatmap_data = heatmap_data.reindex(days_order).fillna(0)
        
        plt.figure(figsize=(20, 8))
        ax = sns.heatmap(heatmap_data, cmap="rocket", linewidths=.5, annot=True, fmt='.1f')
        ax.set_title('Your Time Spent Heatmap (Minutes per Hour)', fontsize=16)
        
        result_image_name = f'user_{request.user.id}_time_spent_heatmap.png'
        result_image_path_on_disk = os.path.join(settings.MEDIA_ROOT, result_image_name)
        plt.savefig(result_image_path_on_disk, bbox_inches='tight')
        plt.close()
        
        context['result_image_url'] = os.path.join(settings.MEDIA_URL, result_image_name)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'time_analyzer/report.html', context)