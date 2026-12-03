"""
config/urls.py —— 主路由汇总
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView


urlpatterns = [
    # 管理后台
    path('admin/', admin.site.urls),

    # 根路径 → 重定向到占卜
    path('', RedirectView.as_view(url='/readings/divine/', permanent=False), name='home'),

    # 账号
    path('accounts/', include('apps.accounts.urls')),

    # 牌库
    path('cards/', include('apps.tarot.urls')),

    # 占卜与记录
    path('readings/', include('apps.readings.urls')),

    # 每日运势
    path('daily/', include('apps.daily.urls')),

    # AJAX API
    path('api/', include('apps.readings.api_urls')),
]

# 开发期静态/媒体文件
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
