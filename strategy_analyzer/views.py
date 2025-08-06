# strategy_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.conf import settings
import os
import json
from collections import Counter

def fix_encoding(text):
    """
    تابعی برای تعمیر متن‌هایی که به اشتباه کدگذاری شده‌اند.
    """
    try:
        return text.encode('latin1').decode('utf-8')
    except:
        return text

@login_required
def analyze_strategy_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {
        'top_profiles': None,
        'top_hashtags': None,
        'errors': []
    }

    # --- تحلیل بخش اول: پروفایل‌های جستجو شده ---
    try:
        profile_searches_path = None
        for root, dirs, files in os.walk(upload_dir):
            if 'profile_searches.json' in files:
                profile_searches_path = os.path.join(root, 'profile_searches.json')
                break
        
        if profile_searches_path:
            with open(profile_searches_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            searched_users_list = [
                item['string_map_data']['Search']['value']
                for item in data.get('searches_user', [])
                if 'Search' in item.get('string_map_data', {})
            ]
            user_search_counts = Counter(searched_users_list)
            context['top_profiles'] = user_search_counts.most_common(20)
    except Exception as e:
        context['errors'].append(f"خطا در تحلیل پروفایل‌های جستجو شده: {e}")

    # --- تحلیل بخش دوم: هشتگ‌های جستجو شده ---
    try:
        tag_searches_path = None
        for root, dirs, files in os.walk(upload_dir):
            if 'tag_searches.json' in files:
                tag_searches_path = os.path.join(root, 'tag_searches.json')
                break

        if tag_searches_path:
            with open(tag_searches_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            repaired_tags_list = []
            original_tags = [
                item['string_map_data']['Search']['value']
                for item in data.get('searches_hashtag', [])
                if 'Search' in item.get('string_map_data', {})
            ]
            for tag in original_tags:
                repaired_tags_list.append(fix_encoding(tag))
            
            tag_search_counts = Counter(repaired_tags_list)
            context['top_hashtags'] = tag_search_counts.most_common(30)
    except Exception as e:
        context['errors'].append(f"خطا در تحلیل هشتگ‌های جستجو شده: {e}")

    return render(request, 'strategy_analyzer/report.html', context)