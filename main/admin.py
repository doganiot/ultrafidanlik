from django.contrib import admin
from .models import Parsel, FidanTuru, Stok, Isci, Is, IsTuru, HavaDurumu, KocakariTakvimi

# Parsel admin
@admin.register(Parsel)
class ParselAdmin(admin.ModelAdmin):
    list_display = ['parsel_no', 'alan', 'durum', 'konum']
    list_filter = ['durum']
    search_fields = ['parsel_no', 'konum']
    ordering = ['parsel_no']

# Fidan Türü admin
@admin.register(FidanTuru)
class FidanTuruAdmin(admin.ModelAdmin):
    list_display = ['isim', 'uretim_tipi', 'yas']
    list_filter = ['uretim_tipi', 'yas']
    search_fields = ['isim']

# Stok admin
@admin.register(Stok)
class StokAdmin(admin.ModelAdmin):
    list_display = ['parsel', 'fidan_turu', 'adet', 'boy_aralik', 'ekim_tarihi']
    list_filter = ['fidan_turu', 'parsel', 'ekim_tarihi']
    search_fields = ['parsel__parsel_no', 'fidan_turu__isim']
    ordering = ['parsel', 'fidan_turu']

# İşçi admin
@admin.register(Isci)
class IsciAdmin(admin.ModelAdmin):
    list_display = ['ad_soyad', 'uzmanlik', 'telefon', 'aktif']
    list_filter = ['uzmanlik', 'aktif']
    search_fields = ['ad_soyad', 'telefon']

    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == 'uzmanlik':
            # Uzmanlık alanının choices'larını manuel olarak belirle
            kwargs['choices'] = (
                ('beden_isci', 'Beden İşçi'),
                ('ustalik', 'Ustalık'),
                ('makine_operatoru', 'Makine Operatörü'),
                ('yonetici', 'Yönetici'),
                ('gecici_kadrolu', 'Geçici Kadrolu İşçi'),
            )
        return super().formfield_for_choice_field(db_field, request, **kwargs)

# İş türü admin
@admin.register(IsTuru)
class IsTuruAdmin(admin.ModelAdmin):
    list_display = ['isim', 'kategori', 'tahmini_sure', 'aktif']
    list_filter = ['kategori', 'aktif']
    search_fields = ['isim', 'aciklama']
    ordering = ['kategori', 'isim']

# İş admin
@admin.register(Is)
class IsAdmin(admin.ModelAdmin):
    list_display = ['baslik', 'is_turu', 'isci', 'durum', 'baslama_tarihi', 'bitis_tarihi']
    list_filter = ['durum', 'isci', 'parsel', 'is_turu']
    search_fields = ['baslik', 'isci__ad_soyad']
    ordering = ['-olusturulma_tarihi']
    readonly_fields = ['sure_asimi']

    def sure_asimi(self, obj):
        if obj.sure_asimi():
            return "⚠️ Süre Aşıldı!"
        return "✓ Normal"
    sure_asimi.short_description = "Süre Durumu"

# Hava Durumu admin
@admin.register(HavaDurumu)
class HavaDurumuAdmin(admin.ModelAdmin):
    list_display = ['tarih', 'sicaklik_max', 'sicaklik_min', 'hava_durumu', 'yagis_miktari']
    list_filter = ['tarih']
    search_fields = ['hava_durumu']

# Kocakarı Takvimi admin
@admin.register(KocakariTakvimi)
class KocakariTakvimiAdmin(admin.ModelAdmin):
    list_display = ['donem', 'baslangic_tarih', 'bitis_tarih', 'onem_derecesi']
    list_filter = ['onem_derecesi', 'donem']
    search_fields = ['donem', 'aciklama']
