"""
tarot/admin.py
"""
from django.contrib import admin
from .models import TarotCard


@admin.register(TarotCard)
class TarotCardAdmin(admin.ModelAdmin):
    list_display = ('number', 'card_id', 'name_cn', 'name_en', 'category', 'suit')
    list_filter = ('category', 'suit', 'element')
    search_fields = ('name_cn', 'name_en', 'keywords')
    ordering = ('number',)
    list_per_page = 20
