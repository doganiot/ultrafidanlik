from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    # Ana sayfa
    path('', views.ana_sayfa, name='ana_sayfa'),

    # Parsel işlemleri
    path('parsel/', views.uretim, name='uretim'),
    path('parsel/<int:parsel_id>/', views.parsel_detay, name='parsel_detay'),
    path('parsel/<int:parsel_id>/duzenle/', views.parsel_duzenle, name='parsel_duzenle'),

    # Stok işlemleri
    path('stok/', views.stok_listesi, name='stok_listesi'),
    path('stok/ekle/', views.stok_ekle, name='stok_ekle'),
    path('stok/<int:stok_id>/duzenle/', views.stok_duzenle, name='stok_duzenle'),
    path('stok/<int:stok_id>/sil/', views.stok_sil, name='stok_sil'),

    # İşçi işlemleri
    path('isci/', views.isci_listesi, name='isci_listesi'),
    path('isci/<int:isci_id>/', views.isci_detay, name='isci_detay'),

    # İş takibi
    path('isler/', views.is_listesi, name='is_listesi'),
    path('isler/ekle/', views.is_ekle, name='is_ekle'),
    path('isler/<int:is_id>/durum/', views.is_durum_guncelle, name='is_durum_guncelle'),
    path('isler/yonetim/', views.is_yonetimi, name='is_yonetimi'),

    # Hava durumu
    path('hava-durumu/', views.hava_durumu, name='hava_durumu'),

    # Kocakarı takvimi
    path('takvim/', views.takvim, name='takvim'),

    # API endpoints
    path('api/hava-durumu/guncelle/', views.hava_durumu_guncelle, name='hava_durumu_guncelle'),
    path('api/hava-durumu/cevir/', views.hava_durumu_cevir, name='hava_durumu_cevir'),
]
