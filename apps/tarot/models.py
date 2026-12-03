"""
tarot/models.py —— 塔罗牌库
"""
from django.db import models


class TarotCard(models.Model):
    """
    塔罗牌表（78 张韦特塔罗）
    """
    CATEGORY_CHOICES = [
        ('major', '大阿卡纳'),
        ('minor', '小阿卡纳'),
    ]

    SUIT_CHOICES = [
        ('', '大阿卡纳无花色'),
        ('wands', '权杖 Wands'),
        ('cups', '圣杯 Cups'),
        ('swords', '宝剑 Swords'),
        ('pentacles', '星币 Pentacles'),
    ]

    ELEMENT_CHOICES = [
        ('', '无'),
        ('火', '火 Fire'),
        ('水', '水 Water'),
        ('风', '风 Air'),
        ('土', '土 Earth'),
    ]

    # ---------- 核心标识 ----------
    number = models.IntegerField(unique=True, verbose_name='编号(唯一)')  # 0-77
    card_id = models.CharField(max_length=10, unique=True, verbose_name='原始ID')  # 如 m0, wA, cQn
    rank = models.CharField(max_length=8, verbose_name='罗马数字/等级')  # 0, I, A, Kn...

    # ---------- 分类 ----------
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, verbose_name='大类')
    suit = models.CharField(max_length=12, choices=SUIT_CHOICES, blank=True, default='', verbose_name='花色')
    suit_cn = models.CharField(max_length=10, blank=True, default='', verbose_name='花色中文名')
    element = models.CharField(max_length=4, choices=ELEMENT_CHOICES, blank=True, default='', verbose_name='元素')

    # ---------- 名称 ----------
    name_cn = models.CharField(max_length=30, verbose_name='中文名')
    name_en = models.CharField(max_length=50, verbose_name='英文名')

    # ---------- 牌义 ----------
    upright_meaning = models.TextField(verbose_name='正位含义')
    reversed_meaning = models.TextField(verbose_name='逆位含义')
    keywords = models.JSONField(verbose_name='关键词列表')  # ["新的开始", "冒险", ...]

    # ---------- 宜/忌 ----------
    yi = models.CharField(max_length=100, blank=True, default='', verbose_name='宜')
    ji = models.CharField(max_length=100, blank=True, default='', verbose_name='忌')

    # ---------- 图片 ----------
    image_path = models.CharField(max_length=200, blank=True, default='', verbose_name='图片路径')  # 预留

    # ---------- 时间戳 ----------
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'tarot_card'
        verbose_name = '塔罗牌'
        verbose_name_plural = verbose_name
        ordering = ['number']
        indexes = [
            models.Index(fields=['number'], name='uk_tarot_card_number'),
            models.Index(fields=['category'], name='idx_tarot_category'),
            models.Index(fields=['suit'], name='idx_tarot_suit'),
        ]

    def __str__(self):
        return f'{self.number:02d}-{self.name_cn}'
