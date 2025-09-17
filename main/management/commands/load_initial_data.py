from django.core.management.base import BaseCommand
from django.utils import timezone
from main.models import Parsel, FidanTuru, Isci, KocakariTakvimi, Stok, IsTuru
from datetime import date


class Command(BaseCommand):
    help = 'Ultra Fidanlık için temel verileri yükler'

    def handle(self, *args, **options):
        self.stdout.write('Temel veriler yükleniyor...')

        # Parselleri yükle
        self.load_parsels()

        # Fidan türlerini yükle
        self.load_fidan_turleri()

        # İşçileri yükle
        self.load_isciler()

        # Kocakarı takvimini yükle
        self.load_kocakari_takvimi()

        # İş türlerini yükle
        self.load_is_turleri()

        # Örnek stok verilerini yükle
        self.load_sample_stok()

        self.stdout.write(
            self.style.SUCCESS('Temel veriler başarıyla yüklendi!')
        )

    def load_parsels(self):
        """Parsel verilerini yükle"""
        parsels_data = [
            {'parsel_no': 1, 'alan': 4700, 'durum': 'bos', 'konum': 'Kuzey tarafı'},
            {'parsel_no': 2, 'alan': 3000, 'durum': 'bos', 'konum': 'Orta kısım'},
            {'parsel_no': 3, 'alan': 4200, 'durum': 'dolu', 'konum': 'Güney tarafı'},
            {'parsel_no': 4, 'alan': 2300, 'durum': 'bos', 'konum': 'Doğu tarafı'},
            {'parsel_no': 5, 'alan': 2400, 'durum': 'dolu', 'konum': 'Repikaj alanı'},
            {'parsel_no': 6, 'alan': 2400, 'durum': 'dolu', 'konum': 'Batı tarafı'},
            {'parsel_no': 7, 'alan': 2400, 'durum': 'dolu', 'konum': 'Kuzeybatı'},
            {'parsel_no': 8, 'alan': 4400, 'durum': 'dolu', 'konum': 'Merkez'},
            {'parsel_no': 9, 'alan': 5000, 'durum': 'dolu', 'konum': 'Saksı alanı'},
            {'parsel_no': 10, 'alan': 1200, 'durum': 'dolu', 'konum': 'Depo alanı'},
            {'parsel_no': 11, 'alan': 4800, 'durum': 'dolu', 'konum': 'Kuzeydoğu'},
            {'parsel_no': 12, 'alan': 3500, 'durum': 'dolu', 'konum': 'Güneydoğu'},
            {'parsel_no': 13, 'alan': 6000, 'durum': 'dolu', 'konum': 'Repikaj Göknar'},
            {'parsel_no': 14, 'alan': 6200, 'durum': 'dolu', 'konum': 'Repikaj Mavi Ladin'},
        ]

        for parsel_data in parsels_data:
            parsel, created = Parsel.objects.get_or_create(
                parsel_no=parsel_data['parsel_no'],
                defaults=parsel_data
            )
            if created:
                self.stdout.write(f'Parsel {parsel.parsel_no} oluşturuldu')

    def load_fidan_turleri(self):
        """Fidan türlerini yükle"""
        fidan_turleri_data = [
            # Çıplak Kök
            {'isim': 'Kayın', 'uretim_tipi': 'ciklak_kok', 'yas': '1+0', 'aciklama': 'Ormanlık alan fidanı'},
            {'isim': 'Kayın', 'uretim_tipi': 'ciklak_kok', 'yas': '2+0', 'aciklama': 'Ormanlık alan fidanı'},
            {'isim': 'Ihlamur', 'uretim_tipi': 'ciklak_kok', 'yas': '1+0', 'aciklama': 'Süs bitkisi'},
            {'isim': 'Ihlamur', 'uretim_tipi': 'ciklak_kok', 'yas': '2+0', 'aciklama': 'Süs bitkisi'},
            {'isim': 'Ceviz', 'uretim_tipi': 'ciklak_kok', 'yas': '2+0', 'aciklama': 'Meyve fidanı'},
            {'isim': 'Kestane', 'uretim_tipi': 'ciklak_kok', 'yas': '1+0', 'aciklama': 'Meyve fidanı'},
            {'isim': 'Fındık', 'uretim_tipi': 'ciklak_kok', 'yas': '1+0', 'aciklama': 'Meyve fidanı'},
            {'isim': 'Fındık', 'uretim_tipi': 'ciklak_kok', 'yas': '2+0', 'aciklama': 'Meyve fidanı'},

            # Saksı
            {'isim': 'Ligarba', 'uretim_tipi': 'saksi', 'yas': 'ust_yas', 'aciklama': 'Süs çalı'},
            {'isim': 'Orman Gülü Pembe', 'uretim_tipi': 'saksi', 'yas': 'ust_yas', 'aciklama': 'Süs çalı'},
            {'isim': 'Orman Gülü Sarı', 'uretim_tipi': 'saksi', 'yas': 'ust_yas', 'aciklama': 'Süs çalı'},

            # Repikaj
            {'isim': 'Mavi Ladin', 'uretim_tipi': 'repikaj', 'yas': '1+3', 'aciklama': 'Doğal mavi ladin'},
            {'isim': 'Aşılı Mavi Ladin', 'uretim_tipi': 'repikaj', 'yas': '1+3', 'aciklama': 'Aşılı mavi ladin'},
            {'isim': 'Göknar', 'uretim_tipi': 'repikaj', 'yas': 'ust_yas', 'aciklama': 'Göknar fidanı'},
            {'isim': 'Atlas Sediri', 'uretim_tipi': 'repikaj', 'yas': '1+3', 'aciklama': 'Atlas sediri'},

            # Tüplü
            {'isim': 'Karayemiş', 'uretim_tipi': 'tuplu', 'yas': '1+1', 'aciklama': 'Süs bitkisi'},
            {'isim': 'Ihlamur Tüplü', 'uretim_tipi': 'tuplu', 'yas': '1+1', 'aciklama': 'Tüplü ihlamur'},
            {'isim': 'Kestane Tüplü', 'uretim_tipi': 'tuplu', 'yas': '1+1', 'aciklama': 'Tüplü kestane'},
        ]

        for fidan_data in fidan_turleri_data:
            fidan_turu, created = FidanTuru.objects.get_or_create(
                isim=fidan_data['isim'],
                uretim_tipi=fidan_data['uretim_tipi'],
                yas=fidan_data['yas'],
                defaults={'aciklama': fidan_data['aciklama']}
            )
            if created:
                self.stdout.write(f'Fidan türü {fidan_turu.isim} oluşturuldu')

    def load_isciler(self):
        """İşçi verilerini yükle"""
        isciler_data = [
            {'ad_soyad': 'Fahrettin BALCI', 'uzmanlik': 'ustalik', 'telefon': '0532-XXX-XXXX'},
            {'ad_soyad': 'Kamal GEDİKLİ', 'uzmanlik': 'ustalik', 'telefon': '0533-XXX-XXXX'},
            {'ad_soyad': 'Esengül BALCI', 'uzmanlik': 'beden_isci', 'telefon': '0534-XXX-XXXX'},
            {'ad_soyad': 'Ayşe BALCI', 'uzmanlik': 'beden_isci', 'telefon': '0535-XXX-XXXX'},
            {'ad_soyad': 'Fatmagül BALCI', 'uzmanlik': 'beden_isci', 'telefon': '0536-XXX-XXXX'},
            {'ad_soyad': 'Sevcan UZUN', 'uzmanlik': 'beden_isci', 'telefon': '0537-XXX-XXXX'},
            {'ad_soyad': 'Hacıkız BALCI', 'uzmanlik': 'beden_isci', 'telefon': '0538-XXX-XXXX'},
            {'ad_soyad': 'Hanife AKÇAY', 'uzmanlik': 'beden_isci', 'telefon': '0539-XXX-XXXX'},
            {'ad_soyad': 'Ayşe AKÇAY', 'uzmanlik': 'beden_isci', 'telefon': '0540-XXX-XXXX'},
            {'ad_soyad': 'Elvan AKDEMİR', 'uzmanlik': 'yonetici', 'telefon': '0541-XXX-XXXX'},
            {'ad_soyad': 'Aygül GEDİKLİ', 'uzmanlik': 'beden_isci', 'telefon': '0542-XXX-XXXX'},
            {'ad_soyad': 'Mustafa BALCI', 'uzmanlik': 'beden_isci', 'telefon': '0543-XXX-XXXX'},
            {'ad_soyad': 'Yusuf AKDEMİR', 'uzmanlik': 'beden_isci', 'telefon': '0544-XXX-XXXX'},
            {'ad_soyad': 'Serkan BALCI', 'uzmanlik': 'beden_isci', 'telefon': '0545-XXX-XXXX'},
            {'ad_soyad': 'Nuri BALCI', 'uzmanlik': 'beden_isci', 'telefon': '0546-XXX-XXXX'},
            {'ad_soyad': 'Mustafa SARI', 'uzmanlik': 'makine_operatoru', 'telefon': '0547-XXX-XXXX'},
            {'ad_soyad': 'Ünal YAĞCI', 'uzmanlik': 'makine_operatoru', 'telefon': '0548-XXX-XXXX'},
            {'ad_soyad': 'Baran KELEŞOĞLU', 'uzmanlik': 'beden_isci', 'telefon': '0549-XXX-XXXX'},
            {'ad_soyad': 'Caner', 'uzmanlik': 'beden_isci', 'telefon': '0550-XXX-XXXX'},
            {'ad_soyad': 'Mehmet Yılmaz', 'uzmanlik': 'gecici_kadrolu', 'telefon': '0551-XXX-XXXX'},
        ]

        for isci_data in isciler_data:
            isci, created = Isci.objects.get_or_create(
                ad_soyad=isci_data['ad_soyad'],
                defaults={
                    'uzmanlik': isci_data['uzmanlik'],
                    'telefon': isci_data['telefon'],
                    'aktif': True
                }
            )
            if created:
                self.stdout.write(f'İşçi {isci.ad_soyad} oluşturuldu')

    def load_kocakari_takvimi(self):
        """Kocakarı takvimi verilerini yükle"""
        takvim_data = [
            # 2025 Yılı Kocakarı Takvimi
            {
                'donem': 'zemheri',
                'baslangic_tarih': date(2024, 12, 20),
                'bitis_tarih': date(2025, 1, 20),
                'aciklama': 'Şiddetli soğukların yaşandığı dönem. Aralık sonu ile Ocak ayı tamamı.',
                'onem_derecesi': 3
            },
            {
                'donem': 'bocuk',
                'baslangic_tarih': date(2025, 1, 8),
                'bitis_tarih': date(2025, 1, 8),
                'aciklama': 'Şiddetli soğuk günü. Zemheri dönemi içinde yer alır.',
                'onem_derecesi': 2
            },
            {
                'donem': 'tahta_atimi',
                'baslangic_tarih': date(2025, 1, 18),
                'bitis_tarih': date(2025, 1, 18),
                'aciklama': 'Soğuk günü. Nehre atılan tahta parçasının donması.',
                'onem_derecesi': 2
            },
            {
                'donem': 'cemre',
                'baslangic_tarih': date(2025, 2, 20),
                'bitis_tarih': date(2025, 3, 6),
                'aciklama': 'Hava, su ve toprağın ısınması dönemi.',
                'onem_derecesi': 2
            },
            {
                'donem': 'kocakari_soguklari',
                'baslangic_tarih': date(2025, 3, 7),
                'bitis_tarih': date(2025, 3, 17),
                'aciklama': 'Mart ayında yaşanan 7-8 günlük şiddetli soğuklar.',
                'onem_derecesi': 3
            },
            {
                'donem': 'mart_dokuzu',
                'baslangic_tarih': date(2025, 3, 18),
                'bitis_tarih': date(2025, 3, 26),
                'aciklama': 'Mart ayının ikinci yarısındaki soğuk havalar.',
                'onem_derecesi': 2
            },
            {
                'donem': 'aprilin_besi',
                'baslangic_tarih': date(2025, 4, 13),
                'bitis_tarih': date(2025, 4, 18),
                'aciklama': 'İsınma döneminde beklenmedik soğuklar.',
                'onem_derecesi': 2
            },
            {
                'donem': 'hidrellez',
                'baslangic_tarih': date(2025, 5, 6),
                'bitis_tarih': date(2025, 5, 6),
                'aciklama': 'Yaz günlerinin başlangıcı.',
                'onem_derecesi': 1
            },
            {
                'donem': 'agustos_sicagi',
                'baslangic_tarih': date(2025, 7, 15),
                'bitis_tarih': date(2025, 8, 15),
                'aciklama': 'Şiddetli sıcakların yaşandığı dönem.',
                'onem_derecesi': 3
            },
            {
                'donem': 'pastirma_yazi',
                'baslangic_tarih': date(2025, 11, 1),
                'bitis_tarih': date(2025, 11, 30),
                'aciklama': 'Soğuk döneme geçişte mevsimsiz sıcaklar.',
                'onem_derecesi': 2
            },
        ]

        for takvim_item in takvim_data:
            kocakari, created = KocakariTakvimi.objects.get_or_create(
                donem=takvim_item['donem'],
                baslangic_tarih=takvim_item['baslangic_tarih'],
                defaults=takvim_item
            )
            if created:
                self.stdout.write(f'Kocakarı dönemi {kocakari.donem} oluşturuldu')

    def load_is_turleri(self):
        """İş türlerini yükle - Kullanıcının belirlediği gerçek iş listesi"""
        is_turleri_data = [
            # Bahçe Bakımı
            {'isim': 'Ot alımı', 'kategori': 'bahce_bakimi', 'aciklama': 'Parsel ve sahaların otlarını temizleme', 'tahmini_sure': 90},
            {'isim': 'Saksı Ot alımı', 'kategori': 'bahce_bakimi', 'aciklama': 'Saksı alanlarının ot temizliği', 'tahmini_sure': 60},
            {'isim': 'Motorlu Tırpan', 'kategori': 'bahce_bakimi', 'aciklama': 'Motorlu tırpan ile ot biçme', 'tahmini_sure': 120},
            {'isim': 'Saha Temizliği', 'kategori': 'bahce_bakimi', 'aciklama': 'Genel saha temizliği ve düzenleme', 'tahmini_sure': 120},
            {'isim': 'Parsel Sürme', 'kategori': 'bahce_bakimi', 'aciklama': 'Parsel sürme ve toprak hazırlama', 'tahmini_sure': 180},
            {'isim': 'Budama', 'kategori': 'bahce_bakimi', 'aciklama': 'Fidanların budanması', 'tahmini_sure': 90},

            # Sulama
            {'isim': 'Sulama', 'kategori': 'sulama', 'aciklama': 'Parsel sulama işlemi', 'tahmini_sure': 60},
            {'isim': 'Sulama Hattı çekme', 'kategori': 'sulama', 'aciklama': 'Sulama hatlarının çekilmesi ve kurulması', 'tahmini_sure': 120},

            # Gübreleme
            {'isim': 'Gübre verme', 'kategori': 'gubreleme', 'aciklama': 'Gübre uygulama işlemi', 'tahmini_sure': 90},
            {'isim': 'Teris Serme', 'kategori': 'gubreleme', 'aciklama': 'Teris gübre serimi', 'tahmini_sure': 60},
            {'isim': 'Teris Toplama', 'kategori': 'gubreleme', 'aciklama': 'Kullanılmış teris toplama', 'tahmini_sure': 45},
            {'isim': 'Demir Serme', 'kategori': 'gubreleme', 'aciklama': 'Demir gübre serimi', 'tahmini_sure': 60},
            {'isim': 'Demir Toplama', 'kategori': 'gubreleme', 'aciklama': 'Kullanılmış demir toplama', 'tahmini_sure': 45},

            # İlaçlama
            {'isim': 'Mantar İlacı verme', 'kategori': 'ilaclama', 'aciklama': 'Mantar hastalıklarına karşı ilaçlama', 'tahmini_sure': 120},
            {'isim': 'Böcek ilacı verme', 'kategori': 'ilaclama', 'aciklama': 'Zaraflı böceklere karşı ilaçlama', 'tahmini_sure': 90},

            # Ekim
            {'isim': 'Tohum Ekimi', 'kategori': 'ekim', 'aciklama': 'Fidan tohumlarının ekilmesi', 'tahmini_sure': 120},
            {'isim': 'Fidan Sökümü', 'kategori': 'ekim', 'aciklama': 'Fidanların sökülmesi ve hazırlanması', 'tahmini_sure': 150},
            {'isim': 'Repikaj', 'kategori': 'ekim', 'aciklama': 'Repikaj fidan dikimi', 'tahmini_sure': 180},
            {'isim': 'Yastık yapmak', 'kategori': 'ekim', 'aciklama': 'Fidan yastıkları hazırlama', 'tahmini_sure': 60},

            # Temizlik
            {'isim': 'Bina Temizliği', 'kategori': 'temizlik', 'aciklama': 'Bina ve tesislerin temizliği', 'tahmini_sure': 90},
            {'isim': 'Toprak Eleme', 'kategori': 'temizlik', 'aciklama': 'Toprak eleme işlemi', 'tahmini_sure': 120},
            {'isim': 'Toprak çıkarma', 'kategori': 'temizlik', 'aciklama': 'Toprak çıkarma ve taşıma', 'tahmini_sure': 150},

            # Makine Bakımı
            {'isim': 'Atölye', 'kategori': 'makine_bakimi', 'aciklama': 'Makine ve ekipman bakımı', 'tahmini_sure': 180},
            {'isim': 'Odun hazırma', 'kategori': 'makine_bakimi', 'aciklama': 'Odun hazırlama ve işleme', 'tahmini_sure': 120},
            {'isim': 'Kök Kesimi', 'kategori': 'makine_bakimi', 'aciklama': 'Fidan köklerinin kesimi', 'tahmini_sure': 90},

            # Diğer
            {'isim': 'Yemek yapma', 'kategori': 'diger', 'aciklama': 'İşçi yemeklerinin hazırlanması', 'tahmini_sure': 60},
            {'isim': 'Dış Görev', 'kategori': 'diger', 'aciklama': 'Dış görev ve ziyaretler', 'tahmini_sure': 240},
        ]

        for is_turu_data in is_turleri_data:
            is_turu, created = IsTuru.objects.get_or_create(
                isim=is_turu_data['isim'],
                kategori=is_turu_data['kategori'],
                defaults={
                    'aciklama': is_turu_data['aciklama'],
                    'tahmini_sure': is_turu_data['tahmini_sure'],
                    'aktif': True
                }
            )
            if created:
                self.stdout.write(f'İş türü {is_turu.isim} oluşturuldu')

    def load_sample_stok(self):
        """Örnek stok verilerini yükle"""
        stok_data = [
            # Parsel 3 - Kestane
            {'parsel_no': 3, 'fidan_ismi': 'Kestane', 'uretim_tipi': 'ciklak_kok', 'yas': '1+0', 'adet': 4000, 'boy_aralik': '11-20'},
            # Parsel 5 - Repikaj
            {'parsel_no': 5, 'fidan_ismi': 'Mavi Ladin', 'uretim_tipi': 'repikaj', 'yas': '1+3', 'adet': 430, 'hacim': 'Sepet 22,1<'},
            # Parsel 6 - Fındık ve Kestane
            {'parsel_no': 6, 'fidan_ismi': 'Fındık', 'uretim_tipi': 'ciklak_kok', 'yas': '1+0', 'adet': 18000, 'boy_aralik': '0-10'},
            {'parsel_no': 6, 'fidan_ismi': 'Kestane', 'uretim_tipi': 'ciklak_kok', 'yas': '1+0', 'adet': 4000, 'boy_aralik': '11-20'},
            # Parsel 7 - Kayın
            {'parsel_no': 7, 'fidan_ismi': 'Kayın', 'uretim_tipi': 'ciklak_kok', 'yas': '2+0', 'adet': 550000, 'boy_aralik': '31-40'},
            # Parsel 8 - Kayın ve İhlamur
            {'parsel_no': 8, 'fidan_ismi': 'Kayın', 'uretim_tipi': 'ciklak_kok', 'yas': '2+0', 'adet': 550000, 'boy_aralik': '31-40'},
            {'parsel_no': 8, 'fidan_ismi': 'Ihlamur', 'uretim_tipi': 'ciklak_kok', 'yas': '1+0', 'adet': 5000, 'boy_aralik': '0-10'},
            # Parsel 9 - Saksı bitkileri
            {'parsel_no': 9, 'fidan_ismi': 'Ligarba', 'uretim_tipi': 'saksi', 'yas': 'ust_yas', 'adet': 8200, 'boy_aralik': '21-30', 'hacim': '11,1-22 LT'},
            {'parsel_no': 9, 'fidan_ismi': 'Orman Gülü Pembe', 'uretim_tipi': 'saksi', 'yas': 'ust_yas', 'adet': 5100, 'boy_aralik': '21-30', 'hacim': '11,1-22 LT'},
            {'parsel_no': 9, 'fidan_ismi': 'Orman Gülü Sarı', 'uretim_tipi': 'saksi', 'yas': 'ust_yas', 'adet': 5100, 'boy_aralik': '21-30', 'hacim': '11,1-22 LT'},
            # Parsel 10 - Tüplü bitkiler
            {'parsel_no': 10, 'fidan_ismi': 'Karayemiş', 'uretim_tipi': 'tuplu', 'yas': '1+1', 'adet': 650, 'boy_aralik': '0-10', 'hacim': '1,4 - 4 LT'},
            {'parsel_no': 10, 'fidan_ismi': 'Ihlamur Tüplü', 'uretim_tipi': 'tuplu', 'yas': '1+1', 'adet': 900, 'boy_aralik': '11-20', 'hacim': '1,4 - 4 LT'},
            {'parsel_no': 10, 'fidan_ismi': 'Kestane Tüplü', 'uretim_tipi': 'tuplu', 'yas': '1+1', 'adet': 300, 'boy_aralik': '21-30', 'hacim': '1,4 - 4 LT'},
            # Parsel 11 - Kayın ve İhlamur
            {'parsel_no': 11, 'fidan_ismi': 'Kayın', 'uretim_tipi': 'ciklak_kok', 'yas': '1+0', 'adet': 420000, 'boy_aralik': '11-20'},
            {'parsel_no': 11, 'fidan_ismi': 'Ihlamur', 'uretim_tipi': 'ciklak_kok', 'yas': '1+0', 'adet': 5000, 'boy_aralik': '0-10'},
            # Parsel 12 - İhlamur
            {'parsel_no': 12, 'fidan_ismi': 'Ihlamur', 'uretim_tipi': 'ciklak_kok', 'yas': '2+0', 'adet': 3000, 'boy_aralik': '11-20'},
            # Parsel 13 - Göknar
            {'parsel_no': 13, 'fidan_ismi': 'Göknar', 'uretim_tipi': 'repikaj', 'yas': 'ust_yas', 'adet': 1050, 'hacim': 'Sepet 22,1<'},
            # Parsel 14 - Repikaj bitkileri
            {'parsel_no': 14, 'fidan_ismi': 'Mavi Ladin', 'uretim_tipi': 'repikaj', 'yas': '1+3', 'adet': 430, 'hacim': 'Sepet 22,1<'},
            {'parsel_no': 14, 'fidan_ismi': 'Atlas Sediri', 'uretim_tipi': 'repikaj', 'yas': '1+3', 'adet': 440, 'hacim': 'Sepet 22,1<'},
        ]

        for stok_item in stok_data:
            try:
                parsel = Parsel.objects.get(parsel_no=stok_item['parsel_no'])
                fidan_turu = FidanTuru.objects.get(
                    isim=stok_item['fidan_ismi'],
                    uretim_tipi=stok_item['uretim_tipi'],
                    yas=stok_item['yas']
                )

                stok, created = Stok.objects.get_or_create(
                    parsel=parsel,
                    fidan_turu=fidan_turu,
                    defaults={
                        'adet': stok_item['adet'],
                        'boy_aralik': stok_item.get('boy_aralik', ''),
                        'hacim': stok_item.get('hacim', ''),
                    }
                )

                if created:
                    self.stdout.write(f'Stok kaydı oluşturuldu: {parsel} - {fidan_turu} ({stok.adet} adet)')

            except (Parsel.DoesNotExist, FidanTuru.DoesNotExist) as e:
                self.stdout.write(
                    self.style.WARNING(f'Stok kaydı oluşturulamadı: {stok_item} - {str(e)}')
                )
