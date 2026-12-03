"""
tarot/views.py —— 首页、牌库列表、牌详情
"""
from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView, TemplateView
from django.db.models import Q
from .models import TarotCard


class IndexView(TemplateView):
    """首页 — 直接重定向到占卜（保持 URL 简洁）"""
    template_name = 'tarot/index.html'


class CardListView(ListView):
    """牌库列表 — 支持按大类/花色筛选 + 关键词搜索"""
    model = TarotCard
    template_name = 'tarot/card_list.html'
    context_object_name = 'cards'
    paginate_by = 30

    def get_queryset(self):
        qs = TarotCard.objects.all()

        # 筛选参数
        category = self.request.GET.get('category', 'all')
        suit = self.request.GET.get('suit', '')
        q = self.request.GET.get('q', '').strip()

        if category == 'major':
            qs = qs.filter(category='major')
        elif category == 'minor':
            qs = qs.filter(category='minor')
        elif suit:
            qs = qs.filter(suit=suit)

        if q:
            qs = qs.filter(
                Q(name_cn__icontains=q)
                | Q(name_en__icontains=q)
                | Q(keywords__icontains=q)
            )

        return qs.order_by('number')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['category'] = self.request.GET.get('category', 'all')
        ctx['suit'] = self.request.GET.get('suit', '')
        ctx['q'] = self.request.GET.get('q', '')
        ctx['category_choices'] = [
            ('all', '全部'),
            ('major', '大阿卡纳'),
            ('minor', '小阿卡纳'),
        ]
        ctx['suit_choices'] = [
            ('', '全部花色'),
            ('wands', '权杖'),
            ('cups', '圣杯'),
            ('swords', '宝剑'),
            ('pentacles', '星币'),
        ]
        return ctx


class CardDetailView(DetailView):
    """单张牌详情"""
    model = TarotCard
    template_name = 'tarot/card_detail.html'
    context_object_name = 'card'

    def get_object(self, queryset=None):
        return get_object_or_404(TarotCard, number=self.kwargs['number'])
