"""
readings/views.py —— 占卜 + 我的记录
"""
import uuid
import random
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.generic import View, ListView, DetailView, TemplateView
from django.http import JsonResponse, HttpResponseForbidden
from django.db.models import Q
from django.urls import reverse
from django.utils.decorators import method_decorator
from .models import Reading
from apps.tarot.models import TarotCard
from .interpretation import (
    THEMES, interpret_single_card, synthesize_interpretation, build_result_text
)


# ---------- 阵型配置 ----------
SPREADS = [
    {'key': 'past-present-future', 'label': '三张牌', 'sub': '过去 · 现在 · 未来',
     'count': 3, 'positions': ['past', 'present', 'future']},
    {'key': 'single', 'label': '单张牌', 'sub': '问事指引',
     'count': 1, 'positions': ['single']},
]

POSITION_LABELS = {
    'past': '过去', 'present': '现在', 'future': '未来', 'single': '指引'
}


# ============================================================
# 占卜页面（前端 SPA 式，抽牌走 AJAX API）
# ============================================================
@method_decorator(login_required, name='dispatch')
class DivinationView(TemplateView):
    """占卜页面 — 需要登录"""
    template_name = 'readings/divination.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['themes'] = THEMES
        ctx['spreads'] = SPREADS
        return ctx


# ============================================================
# 我的记录 —— 列表 + 分页 + 动态筛选
# ============================================================
@method_decorator(login_required, name='dispatch')
class MyReadingListView(ListView):
    model = Reading
    template_name = 'readings/my_readings.html'
    context_object_name = 'readings'
    paginate_by = 8

    def get_queryset(self):
        """只查当前用户自己的记录"""
        qs = Reading.objects.filter(user=self.request.user)

        # 主题筛选
        theme = self.request.GET.get('theme', '')
        if theme:
            qs = qs.filter(theme=theme)

        # 时间范围筛选
        date_from = self.request.GET.get('date_from', '')
        date_to = self.request.GET.get('date_to', '')
        if date_from:
            qs = qs.filter(created_at__date__gte=date_from)
        if date_to:
            qs = qs.filter(created_at__date__lte=date_to)

        # 关键词搜索（问题文本）
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(question__icontains=q)
                | Q(interpretation__icontains=q)
            )

        return qs.order_by('-created_at').distinct()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['themes'] = THEMES
        ctx['theme'] = self.request.GET.get('theme', '')
        ctx['date_from'] = self.request.GET.get('date_from', '')
        ctx['date_to'] = self.request.GET.get('date_to', '')
        ctx['q'] = self.request.GET.get('q', '')
        # 统计：总记录数、主题分布
        ctx['total_count'] = Reading.objects.filter(user=self.request.user).count()
        return ctx


@method_decorator(login_required, name='dispatch')
class MyReadingDetailView(View):
    """
    记录详情
    - 越权保护：只有记录的所有者能看
    """

    def get(self, request, pk):
        reading = get_object_or_404(Reading, pk=pk)
        if reading.user_id != request.user.id:
            return HttpResponseForbidden('无权查看此记录')
        # 取同批次所有牌
        batch_readings = Reading.objects.filter(batch_id=reading.batch_id).order_by('id')
        # 如果单张牌批次（单张牌阵），就一张；三张牌阵就三张
        final_text = reading.final_text or ''
        ctx = {
            'reading': reading,
            'batch_readings': batch_readings,
            'final_text': final_text,
        }
        return render(request, 'readings/reading_detail.html', ctx)


@method_decorator(login_required, name='dispatch')
class MyReadingDeleteView(View):
    """删除记录 — 支持单张删除或整个批次删除"""

    def post(self, request, pk):
        reading = get_object_or_404(Reading, pk=pk)
        if reading.user_id != request.user.id:
            return HttpResponseForbidden('无权删除此记录')

        batch = request.POST.get('batch', 'false') == 'true'
        if batch:
            # 删除整个批次（一次占卜的所有牌）
            deleted, _ = Reading.objects.filter(
                batch_id=reading.batch_id, user=request.user
            ).delete()
        else:
            reading.delete()
            deleted = 1

        return JsonResponse({'ok': True, 'deleted': deleted,
                             'url': reverse('readings:my_list')})


# ============================================================
# AJAX API 视图
# ============================================================
@login_required
def api_draw(request):
    """
    POST /api/readings/draw —— 抽牌 + 解读 + 写库
    请求 JSON:
        { "theme": "love", "spread": "past-present-future",
          "question": "...", "upright_only": false }
    返回 JSON:
        { "ok": true, "cards": [...], "readings": [...],
          "final_text": "...", "batch_id": "..." }
    """
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': '只支持 POST'}, status=405)

    import json as _json
    try:
        data = _json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'ok': False, 'error': 'JSON 解析失败'}, status=400)

    theme = data.get('theme', 'self')
    spread_key = data.get('spread', 'past-present-future')
    question = (data.get('question') or '').strip()[:500]
    upright_only = bool(data.get('upright_only', False))

    # 校验
    spread_cfg = next((s for s in SPREADS if s['key'] == spread_key), None)
    if not spread_cfg:
        return JsonResponse({'ok': False, 'error': '未知的阵型'}, status=400)
    theme_cfg = next((t for t in THEMES if t['key'] == theme), None)
    if not theme_cfg:
        theme = 'self'

    # 抽牌
    count = spread_cfg['count']
    all_cards = list(TarotCard.objects.all())
    if len(all_cards) < count:
        return JsonResponse({'ok': False, 'error': '牌库数据不足'}, status=500)
    drawn = random.sample(all_cards, count)

    # 正逆位
    card_infos = []
    for card in drawn:
        is_rev = False if upright_only else (random.random() < 0.5)
        card_infos.append({'card': card, 'is_reversed': is_rev})

    # 单张牌解读
    positions = spread_cfg['positions']
    card_readings = []
    for i, info in enumerate(card_infos):
        card_for_interp = {
            'name_cn': info['card'].name_cn,
            'keywords': info['card'].keywords,
            'upright_meaning': info['card'].upright_meaning,
            'reversed_meaning': info['card'].reversed_meaning,
            'is_reversed': info['is_reversed'],
        }
        text = interpret_single_card(card_for_interp, positions[i], theme)
        card_readings.append({
            'pos': positions[i],
            'pos_label': POSITION_LABELS.get(positions[i], positions[i]),
            'text': text,
        })

    # 综合解读
    if count == 3:
        cards_for_synth = [
            {
                'name_cn': info['card'].name_cn,
                'keywords': info['card'].keywords,
                'yi': info['card'].yi,
                'ji': info['card'].ji,
                'is_reversed': info['is_reversed'],
            }
            for info in card_infos
        ]
        final = synthesize_interpretation(cards_for_synth, positions, theme)
        final_text = final['text']
    else:
        final_text = ''

    # 写库：生成 batch_id，每张牌一条记录
    batch_id = str(uuid.uuid4())
    user = request.user
    readings_to_create = []
    for i, info in enumerate(card_infos):
        readings_to_create.append(Reading(
            user=user,
            theme=theme,
            spread=spread_key,
            question=question,
            card=info['card'],
            position=positions[i],
            is_reversed=info['is_reversed'],
            interpretation=card_readings[i]['text'],
            batch_id=batch_id,
            final_text=final_text,
        ))
    Reading.objects.bulk_create(readings_to_create)

    # 返回（JSON 里不能带 Django model object，转成 dict）
    cards_out = []
    for i, info in enumerate(card_infos):
        c = info['card']
        cards_out.append({
            'name_cn': c.name_cn,
            'name_en': c.name_en,
            'number': c.number,
            'category': c.category,
            'suit_cn': c.suit_cn,
            'element': c.element,
            'rank': c.rank,
            'keywords': c.keywords,
            'upright': c.upright_meaning,
            'reversed': c.reversed_meaning,
            'yi': c.yi,
            'ji': c.ji,
            'is_reversed': info['is_reversed'],
            'position': positions[i],
            'position_label': POSITION_LABELS.get(positions[i], positions[i]),
        })

    return JsonResponse({
        'ok': True,
        'cards': cards_out,
        'card_readings': card_readings,
        'final_text': final_text,
        'final_style': final.get('style_name', '') if count == 3 else '',
        'batch_id': batch_id,
        'theme_label': theme_cfg['label'],
        'spread_label': spread_cfg['label'],
    })
