from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import datetime

# Parsel modeli - Fidanlığın parselleri
class Parsel(models.Model):
    DURUM_CHOICES = [
        ('bos', 'Boş'),
        ('dolu', 'Dolu'),
        ('hazirlaniyor', 'Hazırlanıyor'),
        ('bakim', 'Bakım'),
    ]

    parsel_no = models.IntegerField(unique=True, verbose_name="Parsel Numarası")
    alan = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Alan (m²)")
    konum = models.CharField(max_length=200, blank=True, verbose_name="Konum Açıklaması")
    durum = models.CharField(max_length=20, choices=DURUM_CHOICES, default='bos', verbose_name="Durum")
    notlar = models.TextField(blank=True, verbose_name="Notlar")
    olusturulma_tarihi = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Parsel"
        verbose_name_plural = "Parseller"
        ordering = ['parsel_no']

    def __str__(self):
        return f"Parsel {self.parsel_no} ({self.alan} m²)"

# Fidan türü modeli
class FidanTuru(models.Model):
    URETIM_TIPI_CHOICES = [
        ('ciklak_kok', 'Çıplak Kök'),
        ('saksi', 'Saksı'),
        ('tuplu', 'Tüplü'),
        ('repikaj', 'Repikaj'),
    ]

    YAS_CHOICES = [
        ('1+0', '1+0'),
        ('1+1', '1+1'),
        ('2+0', '2+0'),
        ('1+3', '1+3'),
        ('ust_yas', 'Üst Yaş'),
    ]

    isim = models.CharField(max_length=100, verbose_name="Fidan Türü")
    uretim_tipi = models.CharField(max_length=20, choices=URETIM_TIPI_CHOICES, verbose_name="Üretim Tipi")
    yas = models.CharField(max_length=20, choices=YAS_CHOICES, verbose_name="Yaş")
    aciklama = models.TextField(blank=True, verbose_name="Açıklama")

    class Meta:
        verbose_name = "Fidan Türü"
        verbose_name_plural = "Fidan Türleri"
        unique_together = ['isim', 'uretim_tipi', 'yas']
        ordering = ['isim']

    def __str__(self):
        return f"{self.isim} ({self.yas})"

# Stok modeli - Parsel bazlı fidan stokları
class Stok(models.Model):
    parsel = models.ForeignKey(Parsel, on_delete=models.CASCADE, verbose_name="Parsel")
    fidan_turu = models.ForeignKey(FidanTuru, on_delete=models.CASCADE, verbose_name="Fidan Türü")
    adet = models.IntegerField(default=0, verbose_name="Adet")
    boy_aralik = models.CharField(max_length=50, blank=True, verbose_name="Boy Aralığı (cm)")
    hacim = models.CharField(max_length=50, blank=True, verbose_name="Hacim")
    ekim_tarihi = models.DateField(null=True, blank=True, verbose_name="Ekim Tarihi")
    hasat_tarihi = models.DateField(null=True, blank=True, verbose_name="Hasat Tarihi")
    guncellenme_tarihi = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Stok"
        verbose_name_plural = "Stoklar"
        unique_together = ['parsel', 'fidan_turu']
        ordering = ['parsel', 'fidan_turu']

    def __str__(self):
        return f"{self.parsel} - {self.fidan_turu} ({self.adet} adet)"

# İş türü modeli - Fidanlıktaki iş türleri
class IsTuru(models.Model):
    KATEGORI_CHOICES = [
        ('bahce_bakimi', 'Bahçe Bakımı'),
        ('sulama', 'Sulama'),
        ('gubreleme', 'Gübreleme'),
        ('ilaclama', 'İlaçlama'),
        ('hasat', 'Hasat'),
        ('ekim', 'Ekim'),
        ('budama', 'Budama'),
        ('makine_bakimi', 'Makine Bakımı'),
        ('temizlik', 'Temizlik'),
        ('yonetim', 'Yönetim'),
        ('diger', 'Diğer'),
    ]

    isim = models.CharField(max_length=100, unique=True, verbose_name="İş Türü Adı")
    kategori = models.CharField(max_length=20, choices=KATEGORI_CHOICES, default='diger', verbose_name="Kategori")
    aciklama = models.TextField(blank=True, verbose_name="Açıklama")
    tahmini_sure = models.IntegerField(default=60, help_text="Dakika cinsinden varsayılan süre", verbose_name="Varsayılan Süre (dk)")
    aktif = models.BooleanField(default=True, verbose_name="Aktif")
    olusturulma_tarihi = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "İş Türü"
        verbose_name_plural = "İş Türleri"
        ordering = ['kategori', 'isim']

    def __str__(self):
        return f"{self.isim} ({self.get_kategori_display()})"

# İşçi modeli
class Isci(models.Model):
    UZMANLIK_CHOICES = [
        ('beden_isci', 'Beden İşçi'),
        ('ustalik', 'Ustalık'),
        ('makine_operatoru', 'Makine Operatörü'),
        ('yonetici', 'Yönetici'),
        ('gecici_kadrolu', 'Geçici Kadrolu İşçi'),
    ]

    ad_soyad = models.CharField(max_length=100, verbose_name="Ad Soyad")
    uzmanlik = models.CharField(max_length=20, choices=UZMANLIK_CHOICES, verbose_name="Uzmanlık")
    telefon = models.CharField(max_length=20, blank=True, verbose_name="Telefon")
    aktif = models.BooleanField(default=True, verbose_name="Aktif")
    ise_baslama_tarihi = models.DateField(default=timezone.now, verbose_name="İşe Başlama Tarihi")

    class Meta:
        verbose_name = "İşçi"
        verbose_name_plural = "İşçiler"
        ordering = ['ad_soyad']

    def __str__(self):
        return self.ad_soyad

# İş modeli - Günlük iş takibi
class Is(models.Model):
    DURUM_CHOICES = [
        ('planlanmis', 'Planlanmış'),
        ('devam_ediyor', 'Devam Ediyor'),
        ('tamamlandi', 'Tamamlandı'),
        ('iptal_edildi', 'İptal Edildi'),
    ]

    baslik = models.CharField(max_length=200, verbose_name="İş Başlığı")
    aciklama = models.TextField(verbose_name="İş Açıklaması")
    is_turu = models.ForeignKey(IsTuru, on_delete=models.CASCADE, verbose_name="İş Türü")
    isci = models.ForeignKey(Isci, on_delete=models.CASCADE, verbose_name="İşçi")
    parsel = models.ForeignKey(Parsel, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="İlgili Parsel")
    durum = models.CharField(max_length=20, choices=DURUM_CHOICES, default='planlanmis', verbose_name="Durum")
    tahmini_sure = models.IntegerField(help_text="Dakika cinsinden", verbose_name="Tahmini Süre (dk)")
    is_tarihi = models.DateField(default=timezone.now, verbose_name="İş Tarihi")
    baslama_tarihi = models.DateTimeField(null=True, blank=True, verbose_name="Başlama Tarihi")
    bitis_tarihi = models.DateTimeField(null=True, blank=True, verbose_name="Bitiş Tarihi")
    olusturulma_tarihi = models.DateTimeField(auto_now_add=True)
    guncellenme_tarihi = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "İş"
        verbose_name_plural = "İşler"
        ordering = ['-olusturulma_tarihi']

    def __str__(self):
        return f"{self.baslik} - {self.isci.ad_soyad}"

    def sure_asimi(self):
        """İşin süresi aşıp aşmadığını kontrol eder"""
        if self.baslama_tarihi and not self.bitis_tarihi and self.durum == 'devam_ediyor':
            gecen_sure = (timezone.now() - self.baslama_tarihi).total_seconds() / 60
            return gecen_sure > self.tahmini_sure
        return False

# Hava durumu modeli
class HavaDurumu(models.Model):
    tarih = models.DateField(verbose_name="Tarih")
    sicaklik_max = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, verbose_name="Max Sıcaklık (°C)")
    sicaklik_min = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, verbose_name="Min Sıcaklık (°C)")
    nem = models.IntegerField(null=True, blank=True, verbose_name="Nem (%)")
    ruzgar_hizi = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, verbose_name="Rüzgar Hızı (km/s)")
    hava_durumu = models.CharField(max_length=100, blank=True, verbose_name="Hava Durumu")
    yagis_miktari = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, verbose_name="Yağış Miktarı (mm)")
    guncellenme_tarihi = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Hava Durumu"
        verbose_name_plural = "Hava Durumu"
        ordering = ['-tarih']
        unique_together = ['tarih']

    def __str__(self):
        return f"{self.tarih} - {self.sicaklik_max}°C/{self.sicaklik_min}°C"

# Kocakarı takvimi modeli
class KocakariTakvimi(models.Model):
    DONEM_CHOICES = [
        ('zemheri', 'Zemheri'),
        ('bocuk', 'Bocuk'),
        ('tahta_atimi', 'Tahta Atımı'),
        ('cemre', 'Cemre'),
        ('kocakari_soguklari', 'Kocakarı Soğukları'),
        ('mart_dokuzu', 'Mart Dokuzu'),
        ('aprilin_besi', 'Aprilin Beşi'),
        ('hidrellez', 'Hıdrellez'),
        ('agustos_sicagi', 'Ağustos Sıcağı'),
        ('pastirma_yazi', 'Pastırma Yazı'),
    ]

    donem = models.CharField(max_length=50, choices=DONEM_CHOICES, verbose_name="Dönem")
    baslangic_tarih = models.DateField(verbose_name="Başlangıç Tarihi")
    bitis_tarih = models.DateField(verbose_name="Bitiş Tarihi")
    aciklama = models.TextField(verbose_name="Açıklama")
    onem_derecesi = models.IntegerField(default=1, choices=[(1, 'Düşük'), (2, 'Orta'), (3, 'Yüksek')], verbose_name="Önem Derecesi")

    class Meta:
        verbose_name = "Kocakarı Takvimi"
        verbose_name_plural = "Kocakarı Takvimi"
        ordering = ['baslangic_tarih']

    def __str__(self):
        return f"{self.donem} ({self.baslangic_tarih} - {self.bitis_tarih})"
