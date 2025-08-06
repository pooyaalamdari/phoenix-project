# liked_comments_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from collections import Counter
import re

@login_required
def analyze_liked_comments_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'liked_comments.json' in files:
            json_file_path = os.path.join(root, 'liked_comments.json')
            break

    if not json_file_path:
        context['error'] = 'فایل liked_comments.json در فایل ZIP شما یافت نشد.'
        return render(request, 'liked_comments_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        liked_comments_raw = data.get("likes_comment_likes", [])
        
        if not liked_comments_raw:
            context['error'] = 'هیچ کامنت لایک شده‌ای برای تحلیل یافت نشد.'
            return render(request, 'liked_comments_analyzer/report.html', context)

        # --- بخش اول: تحلیل نویسندگان کامنت ---
        authors = [item['title'] for item in liked_comments_raw if 'title' in item]
        author_counts = Counter(authors)
        top_authors = author_counts.most_common(20)

        # --- بخش دوم: تحلیل محتوای کامنت‌ها (ایموجی و کلمات) ---
        comment_texts = [item['string_list_data'][0]['value'] for item in liked_comments_raw if item.get('string_list_data')]
        
        # تحلیل ایموجی‌ها
        emoji_list = [char for text in comment_texts for char in re.findall(r'[^\w\s,.]', text)]
        emoji_counts = Counter(emoji_list)
        top_emojis = emoji_counts.most_common(20)
        
        context['top_authors'] = top_authors
        context['top_emojis'] = top_emojis
        context['total_liked_comments'] = len(liked_comments_raw)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'liked_comments_analyzer/report.html', context)