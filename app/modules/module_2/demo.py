from datetime import date, datetime, timedelta
import os 
import sys

# aşağıdaki kod diğer proje dosyalrını nerede arayacağını söyler
if __package__ is None or __package__ == "":
    kok_dizin = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    if kok_dizin not in sys.path:
        sys.path.insert(0, kok_dizin)

from app.modules.module_2.base import OlcumHatası , SaglikOlcumu 
from app.modules.module_2.implementations import (
    AdimOlcumu,
    DetayliNabizOlcumu,
    NabizOlcumu,
    OlcumServisi,
    UykuOlcumu,
)

# modulüm için demo senaryosu çalıştırıyor
def olcum_demonu_calistir():
    SaglikOlcumu.sayaclari_sifirla()
    servis = OlcumServisi()
    print(" MODÜL 2: ÖLÇÜM YÖNETİM MODÜLÜ DEMOSU")

    cihaz_id = "SIM-CHZ-01"
    temel_gun = datetime(2026,11,20,9,0)
    olcumler = [
        AdimOlcumu(
            olcum_id = SaglikOlcumu.yeni_id_uret("ADM"),
            cihaz_id = cihaz_id,
            deger = 8600,
            kayit_zamani = temel_gun,
            adim_hedefi= 10000,
            tempo = 110,
        ),
        AdimOlcumu.metinden("ADM-0099;SIM-CHZ-01;11200;2026-11-21T18:30:00;10000"),
        AdimOlcumu(
            olcum_id = SaglikOlcumu.yeni_id_uret("ADM"),
            cihaz_id =cihaz_id,
            deger = 9400,
            kayit_zamani= temel_gun + timedelta(days=2),
            adim_hedefi = 10000,
            tempo = 114,
        ),
        NabizOlcumu(
            olcum_id = SaglikOlcumu.yeni_id_uret("NBZ"),
            cihaz_id = cihaz_id,
            deger = 72,
            kayit_zamani= temel_gun + timedelta(hours=2),
            dinlenme_nabzi = 64,
            aktivite_turu = "dinlenme",
            guven_skoru= 0.96,
        ),
        NabizOlcumu(
            olcum_id = SaglikOlcumu.yeni_id_uret("NBZ"),
            cihaz_id = cihaz_id,
            deger= 245,
            kayit_zamani= temel_gun + timedelta(hours=3),
            dinlenme_nabzi = 64,
            aktivite_turu = "kosu",
            guven_skoru = 0.90,
        ),
        UykuOlcumu(
            olcum_id = SaglikOlcumu.yeni_id_uret("UYK"),
            cihaz_id = cihaz_id,
            deger = 450,
            kayit_zamani = temel_gun + timedelta(hours=13),
            uyku_evresi= "derin",
            uyanma_sayisi= 1,
            verimlilik = 91.0,
        ),
        DetayliNabizOlcumu(
            olcum_id= SaglikOlcumu.yeni_id_uret("DNB"),
            cihaz_id = cihaz_id,
            deger = 118,
            kayit_zamani= temel_gun + timedelta(hours=4),
            dinlenme_nabzi = 64,
            aktivite_turu = "dinlenme",
            guven_skoru = 0.92,
        ),
    
    ]

    print("ÇOK BİÇİMLİLİK 1: Toplu Kayıt ve Alan Doğrulama: ")
    rapor = servis.toplu_kaydet_ve_dogrula(olcumler)
    print(f"doğrulanan kayıt sayısı: {len(rapor['dogrulananlar'])}")
    for red in rapor["reddedilenler"]:
        print(f"reddedilen {red['olcum_id']}: {red['gerekce']}")

    print("ÇOKLU KALITIM (mixin) ve MRO SIRASI:")
    mro_metni = " > ".join(s.__name__ for s in DetayliNabizOlcumu.__mro__)
    print(f" DetayliNabizOlcumu MRO: {mro_metni}")

    print("ÇOK BİÇİMLİLİK 2: Günlük Sağlık Özeti :")
    gunluk = servis.gunluk_ozet(cihaz_id , date(2026, 11, 20))
    print(f" Tarih: {gunluk['tarih']}  Doğrulanan: {gunluk['dogrulanan_sayisi']} Skor: {gunluk['genel_skor']}")
    for satir in gunluk["satirlar"]:
        print(f"  {satir}")

    print("ÇOK BİÇİMLİLİK 3: Olağan Dışı Ölçümler : ")
    olagan_disi = servis.olagan_disi_olcumler(cihaz_id)
    for kayit in olagan_disi:
        print(f"Olağan Dışı {kayit['olcum_id']}: {kayit['deger']} {kayit['birim']} ({kayit['sinif']})")

    print(" Haftalık Adım Ortalaması ve Arşivleme")
    haftalik = servis.haftalik_ortalama(cihaz_id, "adim", date(2026,11,22))
    print(f"Pencere: {haftalik['baslangic']} - {haftalik['bitis']}  Ortalama: {haftalik['ortalama']} adım")
    arsivlenenler = servis.eski_olcumleri_arsivle(datetime(2026,11,21,0,0))
    print(f" arşivlenen eski kayıt sayısı: {len(arsivlenenler)}")

    print("HATA YÖNETİMİ KONTROLLERİ")
    yakalanan_hatalar = []
    try:
        SaglikOlcumu("OLC-0", cihaz_id, 10, temel_gun)
    except TypeError:
        yakalanan_hatalar.append("soyut sınıf doğrudan oluşturulamaz")
        print("beklenen hata: SaglikOlcumu doğrudan oluşturulamaz")

    try:
        AdimOlcumu("ADM-HAT1", cihaz_id, -100, temel_gun)
    except OlcumHatası as hata:
        yakalanan_hatalar.append(str(hata))
        print( f" beklenen negatif hatası: {hata}")

    try: 
        servis.tarih_araligi_listele(datetime(2026,11,25,0,0) , datetime(2026,11,20,0,0))
    except OlcumHatası as hata:
        yakalanan_hatalar.append(str(hata))
        print(f" beklenen tarih hatası: {hata}")



    print(f"Depodaki toplam ölçüm uzunluk: {len(servis.depo)}  Durum Dağılımı:{servis.durum_dagilimi(cihaz_id)}")
    return {
        "dogrulanan_sayisi" : len(rapor["dogrulananlar"]),
        "reddedilen_sayisi": len(rapor["reddedilenler"]),
        "olagan_disi_sayisi": len(olagan_disi),
        "yakalanan_hatalar": yakalanan_hatalar,
        "haftalik_adim": haftalik["ortalama"],

    }

if __name__== "__main__":
    olcum_demonu_calistir()