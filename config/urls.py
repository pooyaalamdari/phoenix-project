# config/urls.py

from django.contrib import admin
from django.urls import path, include
# --- این دو خط را اضافه کنید ---
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('analysis/story-likes/', include('story_analyzer.urls')),
    path('analysis/comments/', include('comments_analyzer.urls')),
    path('analysis/strategy/', include('strategy_analyzer.urls')),
    path('', include('core.urls')),
    path('analysis/content/', include('content_analyzer.urls')),
    path('analysis/inspiration/', include('inspiration_analyzer.urls')),
    path('analysis/ghosts/', include('ghost_analyzer.urls')),
    path('analysis/security/', include('security_analyzer.urls')),
    path('analysis/insights/', include('insights_analyzer.urls')),
    path('analysis/connections/', include('connections_analyzer.urls')),
    path('analysis/liked-posts/', include('liked_posts_analyzer.urls')),
    path('analysis/posts/', include('posts_analyzer.urls')),
    path('analysis/my-unfollows/', include('my_unfollows_analyzer.urls')),
    path('analysis/privacy/', include('privacy_analyzer.urls')),
    path('analysis/liked-comments/', include('liked_comments_analyzer.urls')),
    path('analysis/reels-comments/', include('reels_analyzer.urls')),
    path('analysis/shopping/', include('shopping_analyzer.urls')),
    path('analysis/link-history/', include('link_history_analyzer.urls')),
    path('analysis/watched-videos/', include('watched_videos_analyzer.urls')),
    path('analysis/time-spent/', include('time_analyzer.urls')),
    path('analysis/pending-requests/', include('pending_requests_analyzer.urls')),
    path('analysis/viewed-posts/', include('viewed_posts_analyzer.urls')),
    path('analysis/ad-strategy/', include('ad_strategy_analyzer.urls')),
    path('analysis/direct-messages/', include('dm_analyzer.urls')),
    path('analysis/off-platform/', include('off_platform_analyzer.urls')),
]
# --- این بخش جدید را به انتهای فایل اضافه کنید ---
# این کد به جنگو می‌گوید که در حالت توسعه (DEBUG=True)،
# فایل‌های آپلود شده در پوشه media را سرو کند.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)