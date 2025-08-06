# shopping_analyzer/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os
import json
from collections import Counter

@login_required
def analyze_shopping_view(request):
    upload_dir = request.session.get('upload_dir')
    if not upload_dir or not os.path.exists(upload_dir):
        return redirect('upload')

    context = {}
    json_file_path = None
    for root, dirs, files in os.walk(upload_dir):
        if 'recently_viewed_items.json' in files:
            json_file_path = os.path.join(root, 'recently_viewed_items.json')
            break

    if not json_file_path:
        context['error'] = 'فایل recently_viewed_items.json در فایل ZIP شما یافت نشد.'
        return render(request, 'shopping_analyzer/report.html', context)

    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        viewed_items_raw = data.get("checkout_saved_recently_viewed_products", [])
        
        if not viewed_items_raw:
            context['error'] = 'هیچ محصول مشاهده شده‌ای برای تحلیل یافت نشد.'
            return render(request, 'shopping_analyzer/report.html', context)

        # --- تحلیل بخش اول: محصولات پرطرفدار ---
        product_names = [
            item['string_map_data']['Product Name']['value'] 
            for item in viewed_items_raw 
            if 'Product Name' in item.get('string_map_data', {})
        ]
        product_counts = Counter(product_names)
        top_products = product_counts.most_common(20)

        # --- تحلیل بخش دوم: فروشگاه‌های پربازدید ---
        merchant_names = [
            item['string_map_data']['Merchant Name']['value'] 
            for item in viewed_items_raw 
            if 'Merchant Name' in item.get('string_map_data', {})
        ]
        merchant_counts = Counter(merchant_names)
        top_merchants = merchant_counts.most_common(20)
        
        context['top_products'] = top_products
        context['top_merchants'] = top_merchants
        context['total_items_viewed'] = len(viewed_items_raw)

    except Exception as e:
        context['error'] = f'خطا در هنگام تحلیل فایل: {e}'

    return render(request, 'shopping_analyzer/report.html', context)