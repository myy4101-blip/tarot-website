"""
readings/admin.py
"""
from django.contrib import admin
from .models import Reading


@admin.register(Reading)
class ReadingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'theme', 'card', 'is_reversed', 'created_at')
    list_filter = ('theme', 'spread', 'is_reversed', 'created_at')
    search_fields = ('user__username', 'question', 'interpretation')
    ordering = ('-created_at',)
    raw_id_fields = ('user', 'card')
