"""
readings/models.py —— 占卜记录
"""
from django.db import models
from django.conf import settings
from apps.tarot.models import TarotCard


class Reading(models.Model):
    """
    占卜记录表：一次占卜可以抽多张牌（每张一条）
    """
    THEME_CHOICES = [
        ('love', '感情'),
        ('study', '学业'),
        ('work', '工作'),
        ('self', '自我'),
        ('other', '其他'),
    ]

    SPREAD_CHOICES = [
        ('past-present-future', '三张牌(过去/现在/未来)'),
        ('single', '单张牌'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='readings',
        verbose_name='所属用户',
    )
    theme = models.CharField(max_length=15, choices=THEME_CHOICES, verbose_name='主题')
    spread = models.CharField(max_length=30, choices=SPREAD_CHOICES, verbose_name='阵型')
    question = models.TextField(blank=True, default='', verbose_name='用户问题')

    # 单张牌信息
    card = models.ForeignKey(TarotCard, on_delete=models.PROTECT, verbose_name='抽到的牌')
    position = models.CharField(max_length=15, blank=True, default='', verbose_name='牌位(过去/现在/未来/指引)')
    is_reversed = models.BooleanField(default=False, verbose_name='是否逆位')

    # 解读
    interpretation = models.TextField(verbose_name='单张牌解读文本')

    # 同一占卜的批次 ID（用于关联多张牌到同一次占卜）
    batch_id = models.CharField(max_length=36, db_index=True, verbose_name='占卜批次UUID')
    final_text = models.TextField(blank=True, default='', verbose_name='综合解读(同批次共享)')

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'reading'
        verbose_name = '占卜记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at'], name='idx_reading_user_time'),
            models.Index(fields=['batch_id'], name='idx_reading_batch'),
        ]

    def __str__(self):
        ori = '逆位' if self.is_reversed else '正位'
        return f'[{self.created_at:%Y-%m-%d}] {self.user_id} - {self.card.name_cn}({ori})'
