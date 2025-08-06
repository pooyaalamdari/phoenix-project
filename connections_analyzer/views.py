# connections_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
import io

# --- توابع کمکی برای استخراج نام‌های کاربری ---
def extract_usernames_from_followers(followers_data):
    """از داده‌های followers_1.json، نام‌های کاربری را استخراج می‌کند."""
    usernames = set()
    for item in followers_data:
        try:
            username = item['string_list_data'][0]['value']
            usernames.add(username)
        except (KeyError, IndexError):
            continue
    return usernames

def extract_usernames_from_following(following_data):
    """از داده‌های following.json، نام‌های کاربری را استخراج می‌کند."""
    usernames = set()
    following_list = following_data.get('relationships_following', [])
    for item in following_list:
        try:
            username = item['string_list_data'][0]['value']
            usernames.add(username)
        except (KeyError, IndexError):
            continue
    return usernames

@login_required
def analyze_connections_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    try:
        # --- پیدا کردن و خواندن فایل‌های مورد نیاز ---
        followers_path = next((os.path.join(r, f) for r, d, fs in os.walk(upload_dir) for f in fs if f.endswith('followers_1.json')), None)
        following_path = next((os.path.join(r, f) for r, d, fs in os.walk(upload_dir) for f in fs if f.endswith('following.json')), None)

        if not followers_path or not following_path:
            context['error'] = 'فایل‌های followers_1.json یا following.json یافت نشد.'
            return render(request, 'connections_analyzer/report.html', context)

        with open(followers_path, 'r', encoding='utf-8') as f:
            followers_data = json.load(f)
        with open(following_path, 'r', encoding='utf-8') as f:
            following_data = json.load(f)

        # --- اجرای منطق اصلی تحلیل (تفاضل مجموعه‌ها) ---
        followers_set = extract_usernames_from_followers(followers_data)
        following_set = extract_usernames_from_following(following_data)
        
        unreciprocated_follows = following_set - followers_set
        
        # آماده‌سازی آمار برای نمایش
        total_following = len(following_set)
        unreciprocated_count = len(unreciprocated_follows)
        percentage = (unreciprocated_count / total_following * 100) if total_following > 0 else 0
        
        context['stats'] = {
            'total_following': total_following,
            'total_followers': len(followers_set),
            'unreciprocated_count': unreciprocated_count,
            'percentage': f"{percentage:.2f}%"
        }
        # نمایش ۲۰۰ نفر اول از لیست
        context['unreciprocated_list'] = sorted(list(unreciprocated_follows))[:200]

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'connections_analyzer/report.html', context)