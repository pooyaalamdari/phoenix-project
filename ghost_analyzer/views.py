# ghost_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
import io

# --- توابع کمکی برای استخراج نام‌های کاربری ---
# (این توابع را از اپلیکیشن‌های قبلی کپی می‌کنیم تا این اپ مستقل باشد)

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

def extract_usernames_from_story_likes(story_likes_data):
    """از داده‌های story_likes.json، نام‌های کاربری را استخراج می‌کند."""
    usernames = set() # از set استفاده می‌کنیم تا کاربران تکراری حذف شوند
    likes_list = story_likes_data.get('story_activities_story_likes', [])
    for item in likes_list:
        try:
            username = item['title']
            usernames.add(username)
        except KeyError:
            continue
    return usernames

@login_required
def analyze_ghosts_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    try:
        # --- پیدا کردن و خواندن فایل‌های مورد نیاز ---
        followers_path = next((os.path.join(r, f) for r, d, fs in os.walk(upload_dir) for f in fs if f.endswith('followers_1.json')), None)
        likes_path = next((os.path.join(r, f) for r, d, fs in os.walk(upload_dir) for f in fs if f.endswith('story_likes.json')), None)

        if not followers_path or not likes_path:
            context['error'] = 'فایل‌های followers_1.json یا story_likes.json یافت نشد.'
            return render(request, 'ghost_analyzer/report.html', context)

        with open(followers_path, 'r', encoding='utf-8') as f:
            followers_data = json.load(f)
        with open(likes_path, 'r', encoding='utf-8') as f:
            story_likes_data = json.load(f)

        # --- اجرای منطق اصلی تحلیل ---
        all_followers_set = extract_usernames_from_followers(followers_data)
        active_likers_set = extract_usernames_from_story_likes(story_likes_data)
        
        # استفاده از تفاضل مجموعه‌ها برای پیدا کردن مخاطبان خاموش
        ghost_followers_set = all_followers_set - active_likers_set
        
        # آماده‌سازی آمار برای نمایش
        total_followers = len(all_followers_set)
        total_ghosts = len(ghost_followers_set)
        ghost_percentage = (total_ghosts / total_followers * 100) if total_followers > 0 else 0
        
        context['stats'] = {
            'total_followers': total_followers,
            'active_followers': len(active_likers_set),
            'total_ghosts': total_ghosts,
            'ghost_percentage': f"{ghost_percentage:.2f}%"
        }
        # نمایش ۱۰۰ نفر اول از لیست مخاطبان خاموش
        context['ghost_followers_list'] = sorted(list(ghost_followers_set))[:100]

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'ghost_analyzer/report.html', context)