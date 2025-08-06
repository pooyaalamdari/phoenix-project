# ad_strategy_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json

@login_required
def analyze_ad_strategy_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'advertisers_using_your_activity_or_information.json' in files:
            json_file_path = os.path.join(root, 'advertisers_using_your_activity_or_information.json')
            break

    if not json_file_path:
        context['error'] = 'فایل advertisers_using_your_activity_or_information.json یافت نشد.'
        return render(request, 'ad_strategy_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        advertisers_raw = data.get("ig_custom_audiences_all_types", [])
        
        if not advertisers_raw:
            context['error'] = 'هیچ داده تبلیغاتی برای تحلیل یافت نشد.'
            return render(request, 'ad_strategy_analyzer/report.html', context)

        # دسته‌بندی تبلیغ‌دهندگان بر اساس نوع هدف‌گیری
        by_data_file = []
        by_remarketing = []
        by_store_visit = []

        for ad in advertisers_raw:
            advertiser_name = ad.get('advertiser_name')
            if not advertiser_name:
                continue
            
            if ad.get('has_data_file_custom_audience'):
                by_data_file.append(advertiser_name)
            if ad.get('has_remarketing_custom_audience'):
                by_remarketing.append(advertiser_name)
            if ad.get('has_in_person_store_visit'):
                by_store_visit.append(advertiser_name)
        
        context['by_data_file'] = by_data_file
        context['by_remarketing'] = by_remarketing
        context['by_store_visit'] = by_store_visit
        context['total_advertisers'] = len(advertisers_raw)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'ad_strategy_analyzer/report.html', context)