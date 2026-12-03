"""
daily/admin.py
"""
from django.contrib import admin
from .models import DailyFortune


@admin.register(DailyFortune)
class DailyFortuneAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'card', 'is_reversed', 'created_at')
    list_filter = ('date', 'is_reversed')
    search_fields = ('user__username',)
    ordering = ('-date',)
    raw_id_fields = ('user', 'card')
