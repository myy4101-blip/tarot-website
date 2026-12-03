"""
daily/urls.py
"""
from django.urls import path
from . import views

app_name = 'daily'

urlpatterns = [
    path('', views.today, name='today'),
    path('guest/', views.today_guest, name='today_guest'),
]
