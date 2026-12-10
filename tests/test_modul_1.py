import unittest
from app.modules.module_1 import AkilliBileklik, AkilliSaat, AkilliYuzuk, CihazDeposu, CihazDogrulamaHatasi,CihazKayitHatasi, DurumGecisHatasi, GiyilebilirCihaz


#temel soyut sinif ozelliklerini durum gecislerini ve pil islemlerini test eder
class TestGiyilebilirCihazTemel(unittest.TestCase):
    #her test oncesi cihaz sayaclarini sifirlar
    def setUp(self):
        GiyilebilirCihaz.sayaclari_sifirla()

    #soyut temel siniftan dogrudan nesne uretilmedigini dogrular
    def test_soyut_sinif_orneklenemez(self):
        with self.assertRaises(TypeError):
            GiyilebilirCihaz("CHZ-0001", "Yigit Topuksak", "Genel", 80)

    #gecerli alanlarla cihaz olusturma ve salt okunur id kontrolunu test eder
    def test_temel_alanlar_ve_sayac(self):
        saat = AkilliSaat("SAT-0001", " Yigit Topuksak ", " Watch Pro ", 85)
        self.assertEqual(saat.cihaz_id, "SAT-0001")
        self.assertEqual(saat.sahip_adi, "Yigit Topuksak")
        self.assertEqual(saat.model, "Watch Pro")
        self.assertEqual(saat.pil_seviyesi, 85)
        self.assertEqual(saat.durum, "cevrimdisi")
        self.assertEqual(GiyilebilirCihaz.olusturulan_sayisi, 1)
        with self.assertRaises(AttributeError):
            saat.cihaz_id = "YENI-01"

    #kisa id sahip adi ve model girislerinde dogrulama hatasini test eder
    def test_gecersiz_metin_alanlari(self):
        with self.assertRaises(CihazDogrulamaHatasi):
            AkilliSaat("AB", "Yigit", "Watch", 50)
        with self.assertRaises(CihazDogrulamaHatasi):
            AkilliSaat("SAT-0001", "A", "Watch", 50)
        with self.assertRaises(CihazDogrulamaHatasi):
            AkilliSaat("SAT-0001", "Yigit", "W", 50)
        with self.assertRaises(DurumGecisHatasi):
            AkilliSaat("SAT-0001", "Yigit", "Watch", 50, durum="kapali")

    #gecersiz pil degerlerinde dogrulama hatasini test eder
    def test_gecersiz_pil_seviyeleri(self):
        for gecersiz in (-1, 101, True, False, 55.5, "80"):
            with self.assertRaises(CihazDogrulamaHatasi):
                AkilliSaat("SAT-0001", "Yigit", "watch", gecersiz)

    #izinli ve yasakli durum gecislerini test eder
    def test_durum_gecisleri(self):
        saat = AkilliSaat("SAT-0001", "Yigit", "Watch", 70)
        self.assertFalse(saat.aktif_mi())
        saat.durum_degistir("eslesmis")
        self.assertEqual(saat.durum, "eslesmis")
        self.assertTrue(saat.aktif_mi())
        saat.durum = "senkronize_ediliyor"
        self.assertEqual(saat.durum, "senkronize_ediliyor")
        saat.durum_degistir("eslesmis")
        saat.durum_degistir("cevrimdisi")
        with self.assertRaises(DurumGecisHatasi):
            saat.durum_degistir("senkronize_ediliyor")
        with self.assertRaises(DurumGecisHatasi):
            saat.durum_degistir("bilinmeyen")

    #sarj etme isleminin 100 sinirini asmadigini ve hatali girisleri engelledigini test eder
    def test_sarj_etme_kurallari(self):
        saat = AkilliSaat("SAT-0001", "Yigit", "Watch", 80)
        yeni = saat.sarj_et(15)
        self.assertEqual(yeni, 95)
        yeni2 = saat.sarj_et(30)
        self.assertEqual(yeni2, 100)
        for hatali in (0, -10, True, "20"):
            with self.assertRaises(CihazDogrulamaHatasi):
                saat.sarj_et(hatali)

    #pil tuketimi ve pil sifirlaninca otomatik cevrimdisi olma durumunu test eder
    def test_pil_tuketimi_ve_otomatik_cevrimdisi(self):
        saat = AkilliSaat("SAT-0001", "Yigit", "Watch", 20, durum="eslesmis")
        self.assertTrue(saat.pil_dusuk_mu(20))
        self.assertFalse(saat.pil_dusuk_mu(10))
        saat.pil_tuket(25)
        self.assertEqual(saat.pil_seviyesi, 0)
        self.assertEqual(saat.durum, "cevrimdisi")
        self.assertFalse(saat.aktif_mi())
        with self.assertRaises(CihazDogrulamaHatasi):
            saat.pil_tuket(-5)

    #kullanimdan kaldirma ve sonrasindaki yasakli islemleri test eder
    def test_kullanimdan_kaldirma_ve_gecmis(self):
        saat = AkilliSaat("SAT-0001", "Yigit", "Watch", 60)
        saat.kullanimdan_kaldir("ekran kirildi")
        self.assertEqual(saat.durum, "kullanim_disi")
        self.assertEqual(saat.kaldirma_nedeni, "ekran kirildi")
        self.assertIsInstance(saat.islem_gecmisi, tuple)
        self.assertGreaterEqual(len(saat.islem_gecmisi), 2)
        with self.assertRaises(DurumGecisHatasi):
            saat.durum_degistir("eslesmis")
        with self.assertRaises(DurumGecisHatasi):
            saat.sarj_et(10)
        with self.assertRaises(DurumGecisHatasi):
            saat.pil_tuket(5)

    #sinif ve statik metotlarin dogru calistigini test eder
    def test_sinif_ve_statik_metotlar(self):
        self.assertEqual(GiyilebilirCihaz.yeni_id_uret("sat"), "SAT-0001")
        self.assertEqual(GiyilebilirCihaz.yeni_id_uret("BLK"), "BLK-0002")
        with self.assertRaises(CihazDogrulamaHatasi):
            GiyilebilirCihaz.yeni_id_uret("a-b")
        self.assertTrue(GiyilebilirCihaz.pil_gecerli_mi(0))
        self.assertTrue(GiyilebilirCihaz.pil_gecerli_mi(100))
        self.assertFalse(GiyilebilirCihaz.pil_gecerli_mi(True))
        self.assertFalse(GiyilebilirCihaz.pil_gecerli_mi(105))
        self.assertTrue(GiyilebilirCihaz.durum_gecerli_mi("eslesmis"))
        self.assertFalse(GiyilebilirCihaz.durum_gecerli_mi("bozuk"))

    #str ciktisinin temel cihaz bilgilerini icerdigini test eder
    def test_str_cikti_formati(self):
        saat = AkilliSaat("SAT-0009", "Yigit", "Watch", 65)
        metin = str(saat)
        self.assertIn("AKILLI_SAAT", metin)
        self.assertIn("SAT-0009", metin)
        self.assertIn("%65", metin)


#uc alt sinifin kendine ozgu ozelliklerini ve pil hesabi metodunu test eder
class TestAltSiniflar(unittest.TestCase):
    #akilli saat ekran turu gps ayari ve pil suresi hesabini test eder
    def test_akilli_saat_ozellikleri(self):
        saat = AkilliSaat("SAT-0001", "Yigit", "Watch Pro", 50, "oled", True)
        self.assertEqual(saat.cihaz_turu, "akilli_saat")
        self.assertEqual(saat.ekran_turu, "OLED")
        self.assertTrue(saat.gps_acik)
        self.assertEqual(saat.kalan_pil_saati(), 12.0)
        saat.gps_acik = False
        self.assertEqual(saat.kalan_pil_saati(), 20.0)
        saat.pil_seviyesi = 0
        self.assertEqual(saat.kalan_pil_saati(), 0.0)
        with self.assertRaises(CihazDogrulamaHatasi):
            saat.ekran_turu = "PLAZMA"
        with self.assertRaises(CihazDogrulamaHatasi):
            saat.gps_acik = "acik"

    #akilli bileklik su dayanimi yuzme uygunlugu ve pil suresini test eder
    def test_akilli_bileklik_ozellikleri(self):
        bileklik = AkilliBileklik("BLK-0001", "Hayrulnisa", "Band 7", 50, 5)
        self.assertEqual(bileklik.cihaz_turu, "akilli_bileklik")
        self.assertEqual(bileklik.su_dayanimi_atm, 5)
        self.assertTrue(bileklik.yuzmeye_uygun_mu())
        self.assertEqual(bileklik.kalan_pil_saati(), 90.0)
        bileklik.su_dayanimi_atm = 3
        self.assertFalse(bileklik.yuzmeye_uygun_mu())
        for hatali in (0, 21, True, "5"):
            with self.assertRaises(CihazDogrulamaHatasi):
                bileklik.su_dayanimi_atm = hatali

    #akilli yuzuk olcusu uyku takibi ve pil suresi hesabini test eder
    def test_akilli_yuzuk_ozellikleri(self):
        yuzuk = AkilliYuzuk("YZK-0001", "Berkay", "Ring 2", 50, 10, True)
        self.assertEqual(yuzuk.cihaz_turu, "akilli_yuzuk")
        self.assertEqual(yuzuk.yuzuk_olcusu, 10)
        self.assertTrue(yuzuk.uyku_takibi)
        self.assertEqual(yuzuk.kalan_pil_saati(), 60.0)
        yuzuk.uyku_takibi = False
        self.assertEqual(yuzuk.kalan_pil_saati(), 84.0)
        for hatali in (3, 16, True, "9"):
            with self.assertRaises(CihazDogrulamaHatasi):
                yuzuk.yuzuk_olcusu = hatali
        with self.assertRaises(CihazDogrulamaHatasi):
            yuzuk.uyku_takibi = 1


#cihaz deposu sinifinin ekleme arama guncelleme silme ve filtreleme metotlarini test eder
class TestCihazDeposu(unittest.TestCase):
    #her test oncesi bos depo ve ornek cihazlar hazirlar
    def setUp(self):
        self.depo = CihazDeposu()
        self.saat = AkilliSaat("SAT-0001", "Yigit", "Watch", 80, durum="eslesmis")
        self.bileklik = AkilliBileklik("BLK-0002", "Hayrulnisa", "Band", 15, durum="cevrimdisi")
        self.yuzuk = AkilliYuzuk("YZK-0003", "Yigit", "Ring", 60, durum="eslesmis")

    #ekleme getirme bulma ve tekrarli kayit kontrollerini test eder
    def test_ekle_getir_bul(self):
        self.depo.ekle(self.saat)
        self.assertEqual(self.depo.sayisi(), 1)
        self.assertTrue(self.depo.mevcut_mu("SAT-0001"))
        self.assertIs(self.depo.getir("SAT-0001"), self.saat)
        self.assertIs(self.depo.bul("SAT-0001"), self.saat)
        self.assertIsNone(self.depo.bul("YOK-9999"))
        with self.assertRaises(CihazKayitHatasi):
            self.depo.ekle(self.saat)
        with self.assertRaises(CihazDogrulamaHatasi):
            self.depo.ekle("cihaz_degil")
        with self.assertRaises(CihazKayitHatasi):
            self.depo.getir("YOK-9999")

    #guncelleme silme ve temizleme islemlerini test eder
    def test_guncelle_sil_temizle(self):
        self.depo.ekle(self.saat)
        self.saat.pil_seviyesi = 40
        self.depo.guncelle(self.saat)
        self.assertEqual(self.depo.getir("SAT-0001").pil_seviyesi, 40)
        silinen = self.depo.sil("SAT-0001")
        self.assertIs(silinen, self.saat)
        self.assertEqual(self.depo.sayisi(), 0)
        with self.assertRaises(CihazKayitHatasi):
            self.depo.sil("SAT-0001")
        with self.assertRaises(CihazKayitHatasi):
            self.depo.guncelle(self.bileklik)
        self.depo.ekle(self.bileklik)
        self.depo.temizle()
        self.assertEqual(self.depo.sayisi(), 0)

    #sahip durum tur dusuk pil ve aktif cihaz filtrelerini test eder
    def test_filtreleme_metotlari(self):
        self.depo.ekle(self.saat)
        self.depo.ekle(self.bileklik)
        self.depo.ekle(self.yuzuk)
        self.assertEqual(len(self.depo.hepsini_listele()), 3)
        self.assertEqual(len(self.depo.sahibe_gore_listele("yigit")), 2)
        self.assertEqual(len(self.depo.duruma_gore_listele("eslesmis")), 2)
        self.assertEqual(len(self.depo.ture_gore_listele("akilli_bileklik")), 1)
        self.assertEqual(len(self.depo.dusuk_pilli_cihazlar(20)), 1)
        self.assertEqual(len(self.depo.aktif_cihazlar()), 2)


if __name__ == "__main__":
    unittest.main()