"""
daily/models.py —— 每日运势
"""
from django.db import models
from django.conf import settings
from apps.tarot.models import TarotCard


class DailyFortune(models.Model):
    """
    每日运势：每个用户每天最多一条（唯一约束）
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='daily_fortunes',
        verbose_name='所属用户',
    )
    date = models.DateField(verbose_name='日期')

    card = models.ForeignKey(TarotCard, on_delete=models.PROTECT, verbose_name='抽到的牌')
    is_reversed = models.BooleanField(default=False, verbose_name='是否逆位')

    # 宜/忌（每次独立随机，不与单张牌的牌义绑定）
    yi_list = models.JSONField(default=list, verbose_name='宜列表(3条)')
    ji_list = models.JSONField(default=list, verbose_name='忌列表(3条)')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'daily_fortune'
        verbose_name = '每日运势'
        verbose_name_plural = verbose_name
        ordering = ['-date']
        constraints = [
            models.UniqueConstraint(fields=['user', 'date'], name='uk_daily_fortune_user_date'),
        ]
        indexes = [
            models.Index(fields=['user', 'date'], name='idx_daily_user_date'),
        ]

    def __str__(self):
        ori = '逆位' if self.is_reversed else '正位'
        return f'[{self.date}] {self.user_id} - {self.card.name_cn}({ori})'
