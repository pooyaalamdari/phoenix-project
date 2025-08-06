# core/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'core/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form})

def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('login')


# core/views.py

# ... (سایر ایمپورت‌ها و ویوهای دیگر مانند upload_view, login_view و...)

@login_required
def dashboard_view(request):
    """
    داشبورد اصلی که لیست تحلیل‌های موجود را نشان می‌دهد.
    این نسخه اصلاح شده تضمین می‌کند که همیشه یک پاسخ برگردانده می‌شود.
    """
    # .pop() پیام موفقیت را می‌خواند و بلافاصله آن را از session پاک می‌کند
    # تا در بازدیدهای بعدی دوباره نمایش داده نشود.
    upload_success = request.session.pop('upload_success', False)
    
    # بررسی می‌کنیم که آیا مسیر پوشه فایل‌های کاربر در session وجود دارد یا خیر
    upload_dir = request.session.get('upload_dir')
    files_exist = False
    if upload_dir and os.path.exists(upload_dir):
        files_exist = True
    
    # آماده‌سازی context برای ارسال به قالب HTML
    context = {
        'upload_success': upload_success,
        'files_exist': files_exist
    }
    
    # این خط تضمین می‌کند که در هر صورت، یک صفحه HTML به کاربر بازگردانده می‌شود
    return render(request, 'core/dashboard.html', context)

# ... (ویوهای دیگر مانند signup_view و...)



# core/views.py (این تابع را به فایل اضافه کنید)
import os
import zipfile
from django.conf import settings

@login_required
def upload_view(request):
    if request.method == 'POST':
        zip_file = request.FILES.get('zip_file')
        if not zip_file:
            return render(request, 'core/upload.html', {'error': 'هیچ فایلی انتخاب نشده است.'})
        
        try:
            # ایجاد یک پوشه اختصاصی برای هر کاربر
            user_upload_dir = os.path.join(settings.MEDIA_ROOT, str(request.user.id))
            if not os.path.exists(user_upload_dir):
                os.makedirs(user_upload_dir)
            
            # استخراج تمام فایل‌های JSON
            with zipfile.ZipFile(zip_file, 'r') as zf:
                for member in zf.infolist():
                    if member.filename.lower().endswith('.json'):
                        zf.extract(member, user_upload_dir)
            
            # --- بخش اصلاح شده ---
            # ۱. مسیر پوشه را در session کاربر ذخیره کن
            request.session['upload_dir'] = user_upload_dir
            # ۲. یک پیام موفقیت نیز در session قرار بده
            request.session['upload_success'] = True
            # ۳. به صورت صریح به جنگو بگو که session را ذخیره کند
            request.session.save()
            # --------------------
            
            return redirect('dashboard')

        except Exception as e:
            return render(request, 'core/upload.html', {'error': f'خطا در پردازش فایل: {e}'})
    
    return render(request, 'core/upload.html')

