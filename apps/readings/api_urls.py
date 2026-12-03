"""
readings/api_urls.py —— AJAX API 路由（前缀 /api/）
"""
from django.urls import path
from . import views

app_name = 'readings_api'

urlpatterns = [
    path('readings/draw/', views.api_draw, name='draw'),
]
