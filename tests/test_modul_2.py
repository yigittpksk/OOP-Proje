from datetime import date , datetime
import os 
import sys 
import unittest

if __package__ is None or __package__ == "":
    kok_dizin = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if kok_dizin not in sys.path:
        sys.path.insert(0 , kok_dizin)

from app.modules.module_2.base import( EslesmemisCihazHatasi , OlcumDogrulamaHatasi, OlcumDurumHatasi,OlcumHatası,OlcumKayitHatasi,SaglikOlcumu)

from app.modules.module_2.implementations import (AdimOlcumu,DetayliNabizOlcumu,NabizOlcumu,OlcumServisi,UykuOlcumu)
from app.modules.module_2.repository import OlcumDeposu

# modül 2 için test sınıfı
class TestOlcumModulu(unittest.TestCase):
    # her test öncesi sayaçları sıfırlar ve nesneleri hazırlar
    def setUp(self):
        SaglikOlcumu.sayaclari_sifirla()
        self.depo = OlcumDeposu()
        self.servis = OlcumServisi(depo = self.depo)
        self.cihaz_id = "CHZ-01"
        self.zaman = datetime(2026,11,20,9,0)
     
     #adım, nabız ve uyku ölçümü oluşturmayı test eder
    def test_olcum_olusturma(self):
        adim = AdimOlcumu("ADM-0001", self.cihaz_id, 8500, self.zaman , adim_hedefi=10000, tempo= 110)
        nabiz = NabizOlcumu("NBZ-0001", self.cihaz_id, 72 , self.zaman, dinlenme_nabzi=64)
        uyku = UykuOlcumu("UYK-0001", self.cihaz_id, 450, self.zaman, uyku_evresi="derin")

        self.assertEqual(adim.olcum_turu, "adim")
        self.assertEqual(adim.birim, "adım")
        self.assertEqual(adim.deger , 8500.0)
        self.assertEqual(adim.hedef_yuzdesi(), 85.0)
        self.assertGreater(adim.mesafe_km(), 0.0)
        self.assertGreater(adim.kalori_tahmini(), 0.0)

        self.assertEqual(nabiz.olcum_turu, "nabiz")
        self.assertEqual(nabiz.birim, "atım/dk")
        self.assertEqual(nabiz.dinlenme_nabzi, 64)

        self.assertEqual(uyku.olcum_turu, "uyku")
        self.assertEqual(uyku.birim , "dk")
        self.assertEqual(uyku.uyku_evresi, "derin")
        self.assertEqual(SaglikOlcumu.olusturulan_sayisi , 3)

     # metinden ve sözlükten adım ölçümü üretmeyi test eder
    def test_adim_metinden_ve_sozlukten(self):
        adim = AdimOlcumu.metinden("ADM-0010;CHZ-01;9000;2026-11-20T10:30:00;10000")

        self.assertEqual(adim.olcum_id, "ADM-0010")
        self.assertEqual(adim.deger, 9000.0)
        self.assertEqual(adim.adim_hedefi, 10000)

        veri = adim.sozluge_cevir()
        kopya = AdimOlcumu.sozlukten(veri)
        self.assertEqual(kopya.olcum_id, "ADM-0010")
        self.assertEqual(kopya.adim_hedefi, 10000)

 # otomatik id üretimini ve yardımcı metotları test eder
    def test_sayac_ve_yardimci_metotlar(self):
        id1 = SaglikOlcumu.yeni_id_uret("ADM")
        id2 = SaglikOlcumu.yeni_id_uret("NBZ")
        self.assertTrue(id1.startswith("ADM"))
        self.assertTrue(id2.startswith("NBZ"))
        self.assertEqual(SaglikOlcumu.sure_metni(135), "2 saat 15dk")
        self.assertTrue(SaglikOlcumu.aralikta_mi(50, 10, 100))
        SaglikOlcumu.sayaclari_sifirla()
        self.assertEqual(SaglikOlcumu.olusturulan_sayisi, 0)

     # hatalı değerlerde uygun istisnaların fırlatıldığını test eder
    def test_gecersiz_degerler(self):
        with self.assertRaises(TypeError):
            SaglikOlcumu("OLC-0001", self.cihaz_id, 50 , self.zaman)
        with self.assertRaises(OlcumDogrulamaHatasi):
            AdimOlcumu("ADM-0002", self.cihaz_id, -100, self.zaman)
        with self.assertRaises(OlcumDogrulamaHatasi):
            AdimOlcumu("ADM-0003", self.cihaz_id,True , self.zaman)
        with self.assertRaises(OlcumDogrulamaHatasi):
            AdimOlcumu("AB", self.cihaz_id, 1000, self.zaman)
        with self.assertRaises(OlcumDogrulamaHatasi):
            AdimOlcumu("ADM-0004", self.cihaz_id, 1000, 12345)
        with self.assertRaises(OlcumDogrulamaHatasi):
            AdimOlcumu("ADM-0005", self.cihaz_id, 1000, self.zaman, adim_hedefi= -5)
        with self.assertRaises(OlcumDogrulamaHatasi):
            AdimOlcumu("ADM-0006", self.cihaz_id,1000, self.zaman, tempo=400)
        with self.assertRaises(OlcumDogrulamaHatasi):
            NabizOlcumu("NBZ-0002", self.cihaz_id, 75, self.zaman, dinlenme_nabzi= 200)
        with self.assertRaises(OlcumDogrulamaHatasi):
            NabizOlcumu("NBZ-0003", self.cihaz_id, 75, self.zaman,aktivite_turu= "ucus")
        with self.assertRaises(OlcumDogrulamaHatasi):
            NabizOlcumu("NBZ-0004", self.cihaz_id, 75, self.zaman, guven_skoru=1.5)
        with self.assertRaises(OlcumDogrulamaHatasi):
            UykuOlcumu("UYK-0002", self.cihaz_id, 300, self.zaman, uyku_evresi="bilinmeyen")
        with self.assertRaises(OlcumDogrulamaHatasi):
            UykuOlcumu("UYK-0003", self.cihaz_id,  300, self.zaman , verimlilik=150)

    # geçerli ve yasaklı durum geçişlerini test eder
    def test_durum_gecisleri(self):
        olcum = AdimOlcumu("ADM-0020", self.cihaz_id, 6000, self.zaman)
        self.assertEqual(olcum.durum, "ham")
        with self.assertRaises(OlcumDurumHatasi):
            olcum.arsivle()

        olcum.dogrula()
        self.assertTrue(olcum.dogrulanmis_mi())

        olcum.arsivle()
        self.assertTrue(olcum.arsivlenmis_mi())
        with self.assertRaises(OlcumDurumHatasi):
            olcum.dogrula()

        olcum2 = NabizOlcumu("NBZ-0020", self.cihaz_id, 70, self.zaman)
        with self.assertRaises(OlcumDogrulamaHatasi):
            olcum2.reddet("  ")
        olcum2.reddet("sensor hatasi")
        self.assertEqual(olcum2.durum,"reddedilmis")
        self.assertEqual(olcum2.red_gerekcesi, "sensor hatasi")

     # alt sınıfların kural ve değerlendirme sonuçlarını test ediyor
    def test_alt_sinif_degerlendirme_ve_kurallar(self):
        adim = AdimOlcumu("ADM-0030", self.cihaz_id, 12000, self.zaman, adim_hedefi= 10000)
        nabiz = NabizOlcumu("NBZ-0030", self.cihaz_id, 125, self.zaman,aktivite_turu= "dinlenme")
        uyku = UykuOlcumu("UYK-0030", self.cihaz_id , 150, self.zaman, uyanma_sayisi=2 , verimlilik=90.0)

        self.assertTrue(adim.kurallara_uygun_mu()[0])
        self.assertEqual(adim.degerlendir()["sinif"], "cok_aktif")

        self.assertTrue(nabiz.kurallara_uygun_mu()[0])
        self.assertTrue(nabiz.degerlendir()["olagan_disi"])

        self.assertTrue(uyku.kurallara_uygun_mu()[0])
        self.assertEqual(uyku.degerlendir()["skor"], 80.0)
        self.assertTrue(uyku.degerlendir()["olagan_disi"])

    # çok biçimli doğrulamayı ve mixin kuralını test eder !!
    def test_servisi_dogrulama_ve_mixin(self):
        o1 = NabizOlcumu("NBZ-0040", self.cihaz_id, 75, self.zaman, guven_skoru=0.65)
        o2 = NabizOlcumu("NBZ-0041", self.cihaz_id,250, self.zaman, guven_skoru= 0.95)
        o3 = DetayliNabizOlcumu("DNB-0040", self.cihaz_id ,75, self.zaman, guven_skoru= 0.65)
        o4 = DetayliNabizOlcumu("DNB-0041", self.cihaz_id, 80, self.zaman, guven_skoru=0.90)

        rapor = self.servis.toplu_kaydet_ve_dogrula([o1,o2,o3,o4])
        self.assertEqual(len(rapor["dogrulananlar"]), 2)
        self.assertEqual(len(rapor["reddedilenler"]), 2)

    # eşlenmeyenden geşen ölçümleri reddeder
    def test_eslesmis_cihaz_kontrolu(self):
        ozel_servis = OlcumServisi(eslesmis_cihazlar=["CHZ-01"])
        gecerli = AdimOlcumu("ADM-0050", "CHZ-01", 5000, self.zaman)
        gecersiz = AdimOlcumu("ADM-0051", "CHZ-99", 5000, self.zaman)

        ozel_servis.olcum_kaydet(gecerli)
        self.assertEqual(len(ozel_servis.depo) , 1)
        with self.assertRaises(EslesmemisCihazHatasi):
            ozel_servis.olcum_kaydet(gecersiz)
     # ortalama hesabını ve günlük özeti  test eder
    def test_ortalama_ve_gunluk_ozet(self):
        self.assertEqual(OlcumServisi.ortalama_hesapla([10,20,30]), 20.0)
        with self.assertRaises(OlcumDogrulamaHatasi):
            OlcumServisi.ortalama_hesapla([])

        o1 = AdimOlcumu("ADM-0060", self.cihaz_id,6000, datetime(2026,11,10,10,0))
        o2 = AdimOlcumu("ADM-0061", self.cihaz_id, 8000, datetime(2026,11,20,10,0))
        o3 = AdimOlcumu("ADM-0062", self.cihaz_id, 10000, datetime(2026,11,21,10,0))
        o4 = NabizOlcumu("NBZ-0060", self.cihaz_id , 120, datetime(2026,11,20,12,0) , aktivite_turu= "dinlenme")
        self.servis.toplu_kaydet_ve_dogrula([o1,o2,o3,o4])

        haftalik = self.servis.haftalik_ortalama(self.cihaz_id, "adim", date(2026,11,21))
        self.assertEqual(haftalik["ortalama"], 9000.0)

        ozet = self.servis.gunluk_ozet(self.cihaz_id, date(2026,11,20))
        self.assertEqual(ozet["dogrulanan_sayisi"], 2)

        uyarilar = self.servis.olagan_disi_olcumler(self.cihaz_id)
        self.assertEqual(len(uyarilar) , 1)
    
    # eski kayıtların arşiv durumlarını test eder
    def test_arsivleme_ve_durum_dagilimi(self):
        o1 = AdimOlcumu("ADM-0070", self.cihaz_id, 7000, datetime(2026,11,18,9,0))
        o2 = AdimOlcumu("ADM-0071", self.cihaz_id, 8000, datetime(2026,11,22,9,0))
        self.servis.toplu_kaydet_ve_dogrula([o1, o2])

        arsivlenen = self.servis.eski_olcumleri_arsivle(datetime(2026,11,20,0,0))
        self.assertEqual(len(arsivlenen), 1)

        self.servis.olcum_arsivle("ADM-0071")
        dagilim = self.servis.durum_dagilimi(self.cihaz_id)
        self.assertEqual(dagilim["arsivlenmis"], 2)
    
    #  depolamaları test eder
    def test_repository_islemleri(self):
        o1 = AdimOlcumu("ADM-0080", "CHZ-01", 7000, datetime(2026,11,18,9,0))
        o2 = NabizOlcumu("NBZ-0080", "CHZ-02", 74, datetime(2026,11,20,14,0))
        self.depo.ekle(o1)
        self.depo.ekle(o2)

        self.assertEqual(len(self.depo), 2)
        self.assertEqual(self.depo.kimlikle_bul("ADM-0080"), o1)
        with self.assertRaises(OlcumKayitHatasi):
            self.depo.ekle(o1)


        o1.dogrula()
        self.depo.guncelle(o1)
        self.assertEqual(len(self.depo.duruma_gore_filtrele("dogrulanmis")) , 1)
        self.assertEqual(len(self.depo.cihaza_gore_filtrele("CHZ-01")), 1)

        aralik  = self.servis.tarih_araligi_listele(datetime(2026,11,19,0,0), datetime(2026,11,21,0,0))
        self.assertEqual(len(aralik), 1)
        with self.assertRaises(OlcumHatası):
            self.depo.tarih_araligina_gore_filtrele(datetime(2026,11,25,0,0), datetime(2026,11,20,0,0))


        silinen = self.depo.sil("NBZ-0080")
        self.assertEqual(silinen, o2)
        self.assertIsNone(self.depo.kimlikle_bul("NBZ-0080"))
        with self.assertRaises(OlcumKayitHatasi):
            self.depo.sil("YOK-0001")

        # zaman sırası ve tanıt metni
    def test_tanit_ve_zaman_siralamasi(self):
        erken = AdimOlcumu("ADM-0090", self.cihaz_id, 4000, datetime(2026, 11, 20, 8, 0))
        gec = NabizOlcumu("NBZ-0090", self.cihaz_id, 76, datetime(2026, 11, 20, 10, 0))

        self.assertTrue(erken < gec)
        self.assertIn("ADM-0090", str(erken))
        self.assertIn("adım", erken.tanit())
        self.assertIn("atım/dk", gec.tanit())
        self.assertEqual(erken.kayit_gunu(), date(2026, 11, 20))

        sirali = [gec, erken]
        sirali.sort()
        self.assertEqual(sirali[0], erken)
        self.assertEqual(sirali[1], gec)

    # not metni  ve basit aralık kontrolü 
    def test_not_metni_ve_aralik_kontrolu(self):
        adim = AdimOlcumu("ADM-0095", self.cihaz_id, 5000, self.zaman)
        adim.not_metni = "  sabah yuruyusu  "
        self.assertEqual(adim.not_metni, "sabah yuruyusu")

        with self.assertRaises(OlcumDogrulamaHatasi):
            adim.not_metni = 123

        self.assertTrue(SaglikOlcumu.aralikta_mi(50, 10, 100))
        self.assertFalse(SaglikOlcumu.aralikta_mi(150, 10, 100))
        self.assertTrue(SaglikOlcumu.durum_gecerli_mi("ham"))
        self.assertFalse(SaglikOlcumu.durum_gecerli_mi("yanlis_durum"))

    # modul 2 demosunun çalıştığını test eder 
    def test_demo_senaryosu_calisma(self):
        from app.modules.module_2.demo import olcum_demonu_calistir
        sonuc = olcum_demonu_calistir()
        self.assertEqual(sonuc["dogrulanan_sayisi"], 6)
        self.assertEqual(sonuc["reddedilen_sayisi"], 1)
        self.assertEqual(sonuc["olagan_disi_sayisi"], 1)
        self.assertEqual(len(sonuc["yakalanan_hatalar"]), 3)
        self.assertEqual(sonuc["haftalik_adim"], 9733.33)   

# test doyası çalışınca tüm testleri başlatır 
if __name__== "__main__":
    unittest.main()