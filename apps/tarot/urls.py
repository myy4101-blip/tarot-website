"""
tarot/urls.py
"""
from django.urls import path
from django.views.generic import RedirectView
from .views import CardListView, CardDetailView

app_name = 'tarot'

urlpatterns = [
    path('', RedirectView.as_view(url='/cards/library/', permanent=False), name='index'),
    path('library/', CardListView.as_view(), name='card_list'),
    path('card/<int:number>/', CardDetailView.as_view(), name='card_detail'),
]
