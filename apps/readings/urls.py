"""
readings/urls.py —— 页面路由
"""
from django.urls import path
from . import views

app_name = 'readings'

urlpatterns = [
    path('divine/', views.DivinationView.as_view(), name='divine'),
    path('', views.MyReadingListView.as_view(), name='my_list'),
    path('<int:pk>/', views.MyReadingDetailView.as_view(), name='detail'),
    path('<int:pk>/delete/', views.MyReadingDeleteView.as_view(), name='delete'),
]
