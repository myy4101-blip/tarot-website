"""
daily/views.py —— 每日运势
"""
from datetime import date
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse, HttpResponseForbidden
from django.utils import timezone
from apps.tarot.models import TarotCard
from .models import DailyFortune
from .yi_ji_pool import random_yis, random_jis


@login_required
def today(request):
    """
    今日运势页面
    - GET: 渲染页面（已抽则展示，未抽则自动生成）
    """
    import random as rnd

    today = timezone.now().date()
    # get_or_create 的 defaults 参数必须包含所有 NOT NULL 字段
    card = TarotCard.objects.order_by('?').first()
    fortune, created = DailyFortune.objects.get_or_create(
        user=request.user,
        date=today,
        defaults={
            'card': card,
            'is_reversed': rnd.random() < 0.5,
            'yi_list': random_yis(3),
            'ji_list': random_jis(3),
        },
    )
    # 如果 defaults 里抽到了 None（极端情况），补一把
    if fortune.card_id is None:
        fortune.card = card or TarotCard.objects.first()
        fortune.save()

    ctx = {
        'fortune': fortune,
        'today': today,
    }
    return render(request, 'daily/today.html', ctx)


def today_guest(request):
    """游客访问今日运势 — 提示登录"""
    return render(request, 'daily/today_guest.html', {
        'today': timezone.now().date(),
    })
