from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum, Count
from datetime import datetime, timedelta
import requests
import json
from .models import (
    Parsel, FidanTuru, Stok, Isci, Is, IsTuru,
    HavaDurumu, KocakariTakvimi
)

def ana_sayfa(request):
    """Ana sayfa - Fidanlık genel durumu"""
    # Genel istatistikler
    toplam_parsel = Parsel.objects.count()
    dolu_parsel = Parsel.objects.filter(durum='dolu').count()
    toplam_fidan = Stok.objects.aggregate(toplam=Sum('adet'))['toplam'] or 0

    # Bugünkü hava durumu
    bugun = timezone.now().date()
    hava_durumu = HavaDurumu.objects.filter(tarih=bugun).first()

    # Aktif işler
    aktif_isler = Is.objects.filter(durum__in=['planlanmis', 'devam_ediyor']).order_by('-olusturulma_tarihi')[:5]

    # Süresi aşan işler
    sure_asimi_isler = [is_obj for is_obj in aktif_isler if is_obj.sure_asimi()]

    # Kocakarı takvimi - bugünkü dönem
    bugunku_takvim = KocakariTakvimi.objects.filter(
        baslangic_tarih__lte=bugun,
        bitis_tarih__gte=bugun
    ).first()

    from datetime import datetime

    # Tarih bilgilerini context'e ekle
    now = datetime.now()

    # Türkçe gün ve ay isimlerini elle tanımla
    gun_isimleri = {
        0: 'Pazartesi',
        1: 'Salı',
        2: 'Çarşamba',
        3: 'Perşembe',
        4: 'Cuma',
        5: 'Cumartesi',
        6: 'Pazar'
    }

    ay_isimleri = {
        1: 'Ocak',
        2: 'Şubat',
        3: 'Mart',
        4: 'Nisan',
        5: 'Mayıs',
        6: 'Haziran',
        7: 'Temmuz',
        8: 'Ağustos',
        9: 'Eylül',
        10: 'Ekim',
        11: 'Kasım',
        12: 'Aralık'
    }

    gun_adi = gun_isimleri[now.weekday()]
    ay_adi = ay_isimleri[now.month]
    gun = now.strftime('%d')
    yil = now.strftime('%Y')
    saat = now.strftime('%H:%M')

    # Mevsim belirleme
    ay = now.month
    if 3 <= ay <= 5:
        mevsim = "İlkbahar"
        mevsim_icon = "fas fa-sun text-warning"
    elif 6 <= ay <= 8:
        mevsim = "Yaz"
        mevsim_icon = "fas fa-sun text-danger"
    elif 9 <= ay <= 11:
        mevsim = "Sonbahar"
        mevsim_icon = "fas fa-leaf text-success"
    else:
        mevsim = "Kış"
        mevsim_icon = "fas fa-snowflake text-info"

    # Haftalık hava durumu verilerini hazırla
    haftalik_hava_durumu = []
    for i in range(7):
        tarih = bugun + timedelta(days=i)
        hava_verisi = HavaDurumu.objects.filter(tarih=tarih).first()
        if hava_verisi:
            haftalik_hava_durumu.append(hava_verisi)
        else:
            # Veri yoksa varsayılan değerler
            haftalik_hava_durumu.append({
                'tarih': tarih,
                'sicaklik_max': None,
                'sicaklik_min': None,
                'hava_durumu': 'Veri yok',
                'nem': None,
                'ruzgar_hizi': None,
            })

    context = {
        'toplam_parsel': toplam_parsel,
        'dolu_parsel': dolu_parsel,
        'bos_parsel': toplam_parsel - dolu_parsel,
        'toplam_fidan': toplam_fidan,
        'hava_durumu': hava_durumu,
        'haftalik_hava_durumu': haftalik_hava_durumu,
        'aktif_isler': aktif_isler,
        'sure_asimi_isler': sure_asimi_isler,
        'bugunku_takvim': bugunku_takvim,
        'parseller': Parsel.objects.all().order_by('parsel_no'),
        # Tarih bilgileri
        'gun_adi': gun_adi,
        'ay_adi': ay_adi,
        'gun': gun,
        'yil': yil,
        'saat': saat,
        'mevsim': mevsim,
        'mevsim_icon': mevsim_icon,
    }

    return render(request, 'main/ana_sayfa.html', context)

def parsel_detay(request, parsel_id):
    """Parsel detay sayfası"""
    parsel = get_object_or_404(Parsel, pk=parsel_id)
    stoklar = Stok.objects.filter(parsel=parsel).select_related('fidan_turu')
    ilgili_isler = Is.objects.filter(parsel=parsel).order_by('-olusturulma_tarihi')[:10]

    context = {
        'parsel': parsel,
        'stoklar': stoklar,
        'ilgili_isler': ilgili_isler,
        'toplam_fidan': sum(stok.adet for stok in stoklar),
    }

    return render(request, 'main/parsel_detay.html', context)

def uretim(request):
    """Üretim sayfası - Tüm parselleri ve stok bilgilerini gösterir"""
    # Tüm parselleri al
    parseller = Parsel.objects.all().order_by('parsel_no')

    # Her parsel için stok bilgilerini hazırla
    parsel_bilgileri = []
    for parsel in parseller:
        # Parselin stoklarını al
        stoklar = Stok.objects.filter(parsel=parsel).select_related('fidan_turu')

        # Toplam fidan sayısı
        toplam_fidan = sum(stok.adet for stok in stoklar)

        # Parsel bilgilerini hazırla
        parsel_bilgi = {
            'parsel': parsel,
            'stoklar': stoklar,
            'toplam_fidan': toplam_fidan,
            'stok_sayisi': stoklar.count(),
        }
        parsel_bilgileri.append(parsel_bilgi)

    context = {
        'parsel_bilgileri': parsel_bilgileri,
        'toplam_parsel': len(parsel_bilgileri),
        'toplam_dolu_parsel': len([p for p in parsel_bilgileri if p['toplam_fidan'] > 0]),
        'genel_toplam_fidan': sum(p['toplam_fidan'] for p in parsel_bilgileri),
    }

    return render(request, 'main/uretim.html', context)

def parsel_duzenle(request, parsel_id):
    """Parsel düzenleme"""
    parsel = get_object_or_404(Parsel, pk=parsel_id)

    if request.method == 'POST':
        parsel.durum = request.POST.get('durum')
        parsel.konum = request.POST.get('konum')
        parsel.notlar = request.POST.get('notlar')
        parsel.save()

        messages.success(request, f'Parsel {parsel.parsel_no} başarıyla güncellendi.')
        return redirect('main:parsel_detay', parsel_id=parsel.id)

    return render(request, 'main/parsel_duzenle.html', {'parsel': parsel})

def stok_listesi(request):
    """Stok listesi"""
    stoklar = Stok.objects.select_related('parsel', 'fidan_turu').order_by('parsel__parsel_no')
    fidan_turleri = FidanTuru.objects.all()

    # Filtreleme
    fidan_turu_id = request.GET.get('fidan_turu')
    if fidan_turu_id:
        stoklar = stoklar.filter(fidan_turu_id=fidan_turu_id)

    context = {
        'stoklar': stoklar,
        'fidan_turleri': fidan_turleri,
        'secili_fidan_turu': fidan_turu_id,
    }

    return render(request, 'main/stok_listesi.html', context)

def stok_ekle(request):
    """Yeni stok ekleme"""
    if request.method == 'POST':
        parsel_id = request.POST.get('parsel')
        fidan_turu_id = request.POST.get('fidan_turu')
        adet = int(request.POST.get('adet', 0))

        parsel = get_object_or_404(Parsel, pk=parsel_id)
        fidan_turu = get_object_or_404(FidanTuru, pk=fidan_turu_id)

        # Mevcut stok kontrolü
        mevcut_stok = Stok.objects.filter(parsel=parsel, fidan_turu=fidan_turu).first()
        if mevcut_stok:
            mevcut_stok.adet += adet
            mevcut_stok.save()
            messages.success(request, 'Stok miktarı güncellendi.')
        else:
            # Ekim tarihi işleme
            ekim_tarihi = request.POST.get('ekim_tarihi')
            if ekim_tarihi:
                from datetime import datetime
                ekim_tarihi = datetime.strptime(ekim_tarihi, '%Y-%m-%d').date()
            else:
                ekim_tarihi = None

            Stok.objects.create(
                parsel=parsel,
                fidan_turu=fidan_turu,
                adet=adet,
                boy_aralik=request.POST.get('boy_aralik'),
                hacim=request.POST.get('hacim'),
                ekim_tarihi=ekim_tarihi,
            )
            messages.success(request, 'Yeni stok eklendi.')

        return redirect('main:stok_listesi')

    parseller = Parsel.objects.all()
    fidan_turleri = FidanTuru.objects.all()

    return render(request, 'main/stok_ekle.html', {
        'parseller': parseller,
        'fidan_turleri': fidan_turleri,
    })

def stok_duzenle(request, stok_id):
    """Stok düzenleme"""
    stok = get_object_or_404(Stok, pk=stok_id)

    if request.method == 'POST':
        stok.adet = int(request.POST.get('adet', 0))
        stok.boy_aralik = request.POST.get('boy_aralik')
        stok.hacim = request.POST.get('hacim')

        # Ekim tarihi işleme
        ekim_tarihi = request.POST.get('ekim_tarihi')
        if ekim_tarihi:
            from datetime import datetime
            stok.ekim_tarihi = datetime.strptime(ekim_tarihi, '%Y-%m-%d').date()
        else:
            stok.ekim_tarihi = None

        stok.save()

        messages.success(request, 'Stok başarıyla güncellendi.')
        return redirect('main:stok_listesi')

    return render(request, 'main/stok_duzenle.html', {'stok': stok})

def stok_sil(request, stok_id):
    """Stok silme işlemi (AJAX)"""
    if request.method == 'DELETE':
        try:
            stok = Stok.objects.get(pk=stok_id)
            stok_adi = str(stok)
            stok.delete()

            from django.http import JsonResponse
            return JsonResponse({
                'success': True,
                'message': f'"{stok_adi}" stoğu başarıyla silindi.'
            })

        except Stok.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Stok bulunamadı.'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Silme işlemi sırasında hata oluştu: {str(e)}'
            }, status=500)

    return JsonResponse({
        'success': False,
        'message': 'Geçersiz istek methodu.'
    }, status=405)

def isci_listesi(request):
    """İşçi listesi"""
    isciler = Isci.objects.all().order_by('ad_soyad')

    # Aktif işçi sayısı
    aktif_isci_sayisi = isciler.filter(aktif=True).count()

    context = {
        'isciler': isciler,
        'aktif_isci_sayisi': aktif_isci_sayisi,
        'toplam_isci': isciler.count(),
    }

    return render(request, 'main/isci_listesi.html', context)

def isci_detay(request, isci_id):
    """İşçi detay sayfası"""
    isci = get_object_or_404(Isci, pk=isci_id)

    # Önce tüm işleri al (istatistikler için)
    tum_isler = Is.objects.filter(isci=isci)

    # İstatistikler
    toplam_is = tum_isler.count()
    tamamlanan_is = tum_isler.filter(durum='tamamlandi').count()
    devam_eden_is = tum_isler.filter(durum='devam_ediyor').count()

    # Son 20 işi göster
    isler = tum_isler.order_by('-olusturulma_tarihi')[:20]

    context = {
        'isci': isci,
        'isler': isler,
        'toplam_is': toplam_is,
        'tamamlanan_is': tamamlanan_is,
        'devam_eden_is': devam_eden_is,
    }

    return render(request, 'main/isci_detay.html', context)

def is_listesi(request):
    """İş listesi"""
    isler = Is.objects.select_related('isci', 'parsel').order_by('-olusturulma_tarihi')

    # Filtreleme
    durum = request.GET.get('durum')
    if durum:
        isler = isler.filter(durum=durum)

    isci_id = request.GET.get('isci')
    if isci_id:
        isler = isler.filter(isci_id=isci_id)

    # Süre aşımı kontrolü
    for is_obj in isler:
        is_obj.sure_asimi_mi = is_obj.sure_asimi()

    context = {
        'isler': isler,
        'isciler': Isci.objects.filter(aktif=True),
        'secili_durum': durum,
        'secili_isci': isci_id,
    }

    return render(request, 'main/is_listesi.html', context)

def is_ekle(request):
    """Yeni iş ekleme"""
    if request.method == 'POST':
        baslik = request.POST.get('baslik')
        aciklama = request.POST.get('aciklama')
        is_turu_id = request.POST.get('is_turu')
        isci_id = request.POST.get('isci')
        parsel_id = request.POST.get('parsel')
        tahmini_sure = int(request.POST.get('tahmini_sure', 60))

        is_turu = get_object_or_404(IsTuru, pk=is_turu_id)
        isci = get_object_or_404(Isci, pk=isci_id)
        parsel = None
        if parsel_id:
            parsel = get_object_or_404(Parsel, pk=parsel_id)

        Is.objects.create(
            baslik=baslik,
            aciklama=aciklama,
            is_turu=is_turu,
            isci=isci,
            parsel=parsel,
            tahmini_sure=tahmini_sure,
        )

        messages.success(request, 'Yeni iş başarıyla eklendi.')
        return redirect('main:is_listesi')

    # GET isteği için context hazırla
    isciler = Isci.objects.filter(aktif=True)
    is_turleri = IsTuru.objects.filter(aktif=True).order_by('kategori', 'isim')
    parseller = Parsel.objects.all().order_by('parsel_no')

    context = {
        'isciler': isciler,
        'is_turleri': is_turleri,
        'parseller': parseller,
    }

    return render(request, 'main/is_ekle.html', context)

def is_durum_guncelle(request, is_id):
    """İş durumunu güncelleme"""
    is_obj = get_object_or_404(Is, pk=is_id)

    if request.method == 'POST':
        yeni_durum = request.POST.get('durum')

        if yeni_durum == 'devam_ediyor' and is_obj.durum != 'devam_ediyor':
            is_obj.baslama_tarihi = timezone.now()
        elif yeni_durum == 'tamamlandi' and not is_obj.bitis_tarihi:
            is_obj.bitis_tarihi = timezone.now()

        is_obj.durum = yeni_durum
        is_obj.save()

        messages.success(request, f'İş durumu "{is_obj.get_durum_display()}" olarak güncellendi.')
        return redirect('main:is_listesi')

    return render(request, 'main/is_durum_guncelle.html', {'is_obj': is_obj})

def is_yonetimi(request):
    """İş yönetimi - listeleme, ekleme ve silme"""
    # İş silme işlemi (POST isteği ile)
    if request.method == 'POST' and 'delete' in request.POST:
        is_id = request.POST.get('delete')
        try:
            is_obj = Is.objects.get(pk=is_id)
            is_baslik = is_obj.baslik
            is_obj.delete()
            messages.success(request, f'"{is_baslik}" işi başarıyla silindi.')
            return redirect('main:is_yonetimi')
        except Is.DoesNotExist:
            messages.error(request, 'İş bulunamadı.')
            return redirect('main:is_yonetimi')

    # Yeni iş ekleme işlemi (POST isteği ile)
    if request.method == 'POST' and 'is_turu' in request.POST:
        is_turu_id = request.POST.get('is_turu')
        isci_id = request.POST.get('isci')
        tahmini_sure_saat = float(request.POST.get('tahmini_sure', 1))
        is_tarihi = request.POST.get('is_tarihi')

        try:
            is_turu = get_object_or_404(IsTuru, pk=is_turu_id)
            isci = get_object_or_404(Isci, pk=isci_id)

            # Saat'i dakikaya çevir
            tahmini_sure_dakika = int(tahmini_sure_saat * 60)

            # Otomatik başlık ve açıklama oluştur
            baslik = f"{is_turu.isim} - {isci.ad_soyad}"
            aciklama = f"{is_turu.isim} işi - {is_turu.aciklama}"

            Is.objects.create(
                baslik=baslik,
                aciklama=aciklama,
                is_turu=is_turu,
                isci=isci,
                tahmini_sure=tahmini_sure_dakika,
                is_tarihi=is_tarihi,
            )

            messages.success(request, f'"{baslik}" işi başarıyla eklendi.')
            return redirect('main:is_yonetimi')

        except Exception as e:
            messages.error(request, f'İş eklenirken hata oluştu: {str(e)}')
            return redirect('main:is_yonetimi')

    # GET isteği - işleri listele ve form için gerekli verileri hazırla
    # Tarih filtresi
    tarih_filtre_str = request.GET.get('tarih')
    if tarih_filtre_str:
        from datetime import datetime
        try:
            tarih_filtre = datetime.strptime(tarih_filtre_str, '%Y-%m-%d').date()
            isler = Is.objects.select_related('isci', 'parsel', 'is_turu').filter(is_tarihi=tarih_filtre).order_by('-olusturulma_tarihi')
            secili_tarih = tarih_filtre
        except ValueError:
            # Geçersiz tarih formatı, bugünü kullan
            bugun = timezone.now().date()
            isler = Is.objects.select_related('isci', 'parsel', 'is_turu').filter(is_tarihi=bugun).order_by('-olusturulma_tarihi')
            secili_tarih = bugun
    else:
        # Varsayılan olarak bugünkü işleri göster
        bugun = timezone.now().date()
        isler = Is.objects.select_related('isci', 'parsel', 'is_turu').filter(is_tarihi=bugun).order_by('-olusturulma_tarihi')
        secili_tarih = bugun

    # Süre aşımı kontrolü
    for is_obj in isler:
        is_obj.sure_asimi_mi = is_obj.sure_asimi()

    # Form için gerekli veriler
    # Seçili tarih için iş almış olan işçileri hariç tut
    tarih_isleri = Is.objects.filter(is_tarihi=secili_tarih).values_list('isci_id', flat=True)
    isciler = Isci.objects.filter(aktif=True).exclude(id__in=tarih_isleri).order_by('ad_soyad')
    is_turleri = IsTuru.objects.filter(aktif=True).order_by('kategori', 'isim')
    parseller = Parsel.objects.all().order_by('parsel_no')

    context = {
        'isler': isler,
        'isciler': isciler,
        'is_turleri': is_turleri,
        'parseller': parseller,
        'secili_tarih': secili_tarih,
        'bugun': timezone.now().date(),
    }

    return render(request, 'main/is_yonetimi.html', context)

def hava_durumu(request):
    """Hava durumu sayfası"""
    # Son 7 günün hava durumu
    son_7_gun = timezone.now().date() - timedelta(days=7)
    hava_verileri = HavaDurumu.objects.filter(tarih__gte=son_7_gun).order_by('-tarih')

    context = {
        'hava_verileri': hava_verileri,
    }

    return render(request, 'main/hava_durumu.html', context)

def hava_durumu_guncelle(request):
    """Hava durumu API'sinden haftalık veri çekme"""
    try:
        api_key = "bd5e378503939ddaee76f12ad7a97608"
        city = "Trabzon"
        bugun = timezone.now().date()

        # Günlük hava durumu - OpenWeatherMap (Türkçe açıklamalar için)
        url_daily = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=tr"
        response = requests.get(url_daily, timeout=10)

        if response.status_code == 200:
            data = response.json()
            hava_durumu_tr = _cevir_hava_durumu(data['weather'][0]['description'])

            HavaDurumu.objects.update_or_create(
                tarih=bugun,
                defaults={
                    'sicaklik_max': round(data['main']['temp_max'], 1),
                    'sicaklik_min': round(data['main']['temp_min'], 1),
                    'nem': data['main'].get('humidity', 0),
                    'hava_durumu': hava_durumu_tr,
                    'ruzgar_hizi': round(data['wind'].get('speed', 0), 1) if 'wind' in data else 0,
                }
            )

        # 5 günlük forecast
        url_forecast = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={api_key}&units=metric&lang=tr"
        response_forecast = requests.get(url_forecast, timeout=10)

        if response_forecast.status_code == 200:
            forecast_data = response_forecast.json()
            if 'list' in forecast_data:
                daily_data = {}
                for item in forecast_data['list']:
                    tarih = timezone.datetime.fromtimestamp(item['dt']).date()
                    hava_durumu_tr = _cevir_hava_durumu(item['weather'][0]['description'])

                    if tarih not in daily_data:
                        daily_data[tarih] = {
                            'max_temp': item['main']['temp_max'],
                            'min_temp': item['main']['temp_min'],
                            'humidity': item['main']['humidity'],
                            'weather': hava_durumu_tr,
                            'wind_speed': item['wind'].get('speed', 0),
                            'count': 1
                        }
                    else:
                        daily_data[tarih]['max_temp'] = max(daily_data[tarih]['max_temp'], item['main']['temp_max'])
                        daily_data[tarih]['min_temp'] = min(daily_data[tarih]['min_temp'], item['main']['temp_min'])
                        daily_data[tarih]['humidity'] = (daily_data[tarih]['humidity'] + item['main']['humidity']) / 2
                        daily_data[tarih]['count'] += 1

                for tarih, data in daily_data.items():
                    if tarih != bugun:
                        HavaDurumu.objects.update_or_create(
                            tarih=tarih,
                            defaults={
                                'sicaklik_max': round(data['max_temp'], 1),
                                'sicaklik_min': round(data['min_temp'], 1),
                                'nem': round(data['humidity']),
                                'hava_durumu': data['weather'],
                                'ruzgar_hizi': round(data['wind_speed'], 1),
                            }
                        )

        messages.success(request, '✅ Hava durumu başarıyla güncellendi!')
        return redirect('ana_sayfa')
    except requests.exceptions.Timeout:
        messages.error(request, '⏱️ API bağlantı zaman aşımı. Lütfen tekrar deneyin.')
        return redirect('ana_sayfa')
    except requests.exceptions.ConnectionError:
        messages.error(request, '🌐 İnternet bağlantısı hatası. Bağlantınızı kontrol edin.')
        return redirect('ana_sayfa')
    except Exception as e:
        messages.error(request, f'❌ Hava durumu güncellenirken hata: {str(e)}')
        return redirect('ana_sayfa')

def _cevir_hava_durumu(ingilizce_aciklama):
        """Hava durumu açıklamalarını Türkçe'ye çevirir"""
        ceviri_sozlugu = {
            # Temiz hava
            'clear sky': 'Güneşli',
            'sunny': 'Güneşli',
            'clear': 'Açık',

            # Parçalı bulutlu
            'few clouds': 'Az Bulutlu',
            'scattered clouds': 'Parçalı Bulutlu',
            'broken clouds': 'Parçalı Bulutlu',
            'partly cloudy': 'Parçalı Bulutlu',

            # Çok bulutlu
            'overcast clouds': 'Çok Bulutlu',
            'cloudy': 'Bulutlu',

            # Yağmurlu
            'light rain': 'Hafif Yağmurlu',
            'moderate rain': 'Yağmurlu',
            'heavy rain': 'Şiddetli Yağmurlu',
            'rain': 'Yağmurlu',

            # Sağanak
            'light shower rain': 'Hafif Sağanak',
            'shower rain': 'Sağanak',
            'heavy shower rain': 'Şiddetli Sağanak',

            # Karlı
            'light snow': 'Hafif Karlı',
            'snow': 'Karlı',
            'moderate snow': 'Karlı',
            'heavy snow': 'Şiddetli Karlı',

            # Karışık yağış
            'sleet': 'Karla Karışık Yağmur',
            'rain and snow': 'Karla Karışık Yağmur',
            'freezing rain': 'Dondurucu Yağmur',

            # Fırtına
            'thunderstorm': 'Gökgürültülü Fırtına',
            'light thunderstorm': 'Hafif Gökgürültülü Fırtına',
            'heavy thunderstorm': 'Şiddetli Gökgürültülü Fırtına',

            # Sis
            'mist': 'Sisli',
            'fog': 'Sis',
            'haze': 'Puslu',

            # Diğer
            'drizzle': 'Çiseleyen',
            'smoke': 'Dumanlı',
            'dust': 'Tozlu',
            'sand': 'Kumlu',
            'ash': 'Kül',
            'squall': 'Bora',
            'tornado': 'Hortum',
        }

        # Açıklamayı küçük harfe çevirerek arayalım
        aciklama_lower = ingilizce_aciklama.lower().strip()

        # Sözlükte varsa çevirisini döndür
        if aciklama_lower in ceviri_sozlugu:
            return ceviri_sozlugu[aciklama_lower]

        # Sözlükte yoksa orijinal açıklamayı döndür (ilk harfleri büyük yap)
        return ingilizce_aciklama.title()

def hava_durumu_cevir(request):
    """Mevcut hava durumu verilerini Türkçe'ye çevirir"""
    from main.models import HavaDurumu

    hava_verileri = HavaDurumu.objects.all()
    cevrilen_sayi = 0

    for veri in hava_verileri:
        eski_aciklama = veri.hava_durumu
        yeni_aciklama = _cevir_hava_durumu(eski_aciklama)

        if eski_aciklama != yeni_aciklama:
            veri.hava_durumu = yeni_aciklama
            veri.save()
            cevrilen_sayi += 1

    messages.success(request, f'✅ {cevrilen_sayi} hava durumu açıklaması Türkçe\'ye çevrildi!')
    return redirect('ana_sayfa')

def takvim(request):
    """Kocakarı takvimi sayfası"""
    bugun = timezone.now().date()

    # Bu yılın takvim verileri
    yil = bugun.year
    takvim_verileri = KocakariTakvimi.objects.filter(
        baslangic_tarih__year=yil
    ).order_by('baslangic_tarih')

    # Bugünkü dönem
    bugunku_donem = takvim_verileri.filter(
        baslangic_tarih__lte=bugun,
        bitis_tarih__gte=bugun
    ).first()

    context = {
        'takvim_verileri': takvim_verileri,
        'bugunku_donem': bugunku_donem,
        'yil': yil,
    }

    return render(request, 'main/takvim.html', context)
