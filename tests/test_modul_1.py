import unittest
from app.modules.module_1 import AkilliBileklik, AkilliSaat, AkilliYuzuk, CihazDeposu, CihazDogrulamaHatasi, CihazKayitHatasi, CihazServisi, DurumGecisHatasi, GiyilebilirCihaz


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


#cihaz servisi sinifinin tum is kurallarini ve cok bicimlilik raporlarini test eder
class TestCihazServisi(unittest.TestCase):
    #her test oncesi sayaclari sifirlar ve yeni servis olusturur
    def setUp(self):
        GiyilebilirCihaz.sayaclari_sifirla()
        self.servis = CihazServisi()

    #servisin varsayilan ve harici depo ile calistigini dogrular
    def test_varsayilan_ve_harici_depo(self):
        self.assertIsInstance(self.servis.depo, CihazDeposu)
        ozel_depo = CihazDeposu()
        harici_servis = CihazServisi(ozel_depo)
        self.assertIs(harici_servis.depo, ozel_depo)
        self.assertEqual(len(harici_servis.tum_cihazlar()), 0)

    #hazir cihaz ekleme getirme silme ve hata durumlarini test eder
    def test_cihaz_ekle_getir_sil(self):
        saat = AkilliSaat("SAT-0100", "Yigit", "Watch X", 75)
        eklenen = self.servis.cihaz_ekle(saat)
        self.assertIs(eklenen, saat)
        self.assertIs(self.servis.cihaz_getir("SAT-0100"), saat)
        self.assertEqual(len(self.servis.tum_cihazlar()), 1)
        with self.assertRaises(CihazKayitHatasi):
            self.servis.cihaz_ekle(saat)
        silinen = self.servis.cihaz_sil("SAT-0100")
        self.assertIs(silinen, saat)
        self.assertEqual(len(self.servis.tum_cihazlar()), 0)
        with self.assertRaises(CihazKayitHatasi):
            self.servis.cihaz_getir("SAT-0100")
        with self.assertRaises(CihazKayitHatasi):
            self.servis.cihaz_sil("SAT-0100")

    #uc farkli cihaz turunun servis uzerinden otomatik ve ozel id ile eklenmesini test eder
    def test_tur_bazli_cihaz_ekleme_ve_id_uretimi(self):
        saat = self.servis.saat_ekle("Yigit Topuksak", "Watch Pro", 90, "OLED", True)
        bileklik = self.servis.bileklik_ekle("Hayrulnisa Kandemir", "FitBand", 70, 10)
        yuzuk = self.servis.yuzuk_ekle("Berkay Ahiska", "SmartRing", 80, 11, False)
        ozel = self.servis.saat_ekle("Omer Cesmeci", "Sport", 50, "LCD", False, cihaz_id="OZEL-01")
        self.assertEqual(saat.cihaz_id, "SAT-0001")
        self.assertEqual(bileklik.cihaz_id, "BLK-0002")
        self.assertEqual(yuzuk.cihaz_id, "YZK-0003")
        self.assertEqual(ozel.cihaz_id, "OZEL-01")
        self.assertEqual(saat.ekran_turu, "OLED")
        self.assertEqual(bileklik.su_dayanimi_atm, 10)
        self.assertEqual(yuzuk.yuzuk_olcusu, 11)
        self.assertFalse(yuzuk.uyku_takibi)
        with self.assertRaises(CihazDogrulamaHatasi):
            self.servis.saat_ekle("Yigit", "Watch", 150)
        with self.assertRaises(CihazDogrulamaHatasi):
            self.servis.bileklik_ekle("Yigit", "Band", 50, 25)
        with self.assertRaises(CihazDogrulamaHatasi):
            self.servis.yuzuk_ekle("Yigit", "Ring", 50, 20)

    #eslestirme islemini ve pili bitik cihazin eslestirilememesini test eder
    def test_eslestirme_kurallari(self):
        saat = self.servis.saat_ekle("Yigit", "Watch", 60)
        sonuc = self.servis.eslestir(saat.cihaz_id)
        self.assertEqual(sonuc.durum, "eslesmis")
        bitik = self.servis.bileklik_ekle("Yusuf", "Band", 0)
        with self.assertRaises(DurumGecisHatasi):
            self.servis.eslestir(bitik.cihaz_id)
        with self.assertRaises(CihazKayitHatasi):
            self.servis.eslestir("YOK-0001")

    #senkronizasyon sirasinda pil tuketimi ve sifirlaninca cevrimdisi gecisini test eder
    def test_senkronizasyon_kurallari(self):
        saat = self.servis.saat_ekle("Yigit", "Watch", 10)
        with self.assertRaises(DurumGecisHatasi):
            self.servis.senkronize_et(saat.cihaz_id)
        self.servis.eslestir(saat.cihaz_id)
        self.servis.senkronize_et(saat.cihaz_id, pil_tuketimi=4)
        self.assertEqual(saat.pil_seviyesi, 6)
        self.assertEqual(saat.durum, "eslesmis")
        self.servis.senkronize_et(saat.cihaz_id, pil_tuketimi=10)
        self.assertEqual(saat.pil_seviyesi, 0)
        self.assertEqual(saat.durum, "cevrimdisi")
        with self.assertRaises(DurumGecisHatasi):
            self.servis.senkronize_et(saat.cihaz_id)

    #cevrimdisi yapma ve kullanimdan kaldirma senaryolarini test eder
    def test_cevrimdisi_ve_kullanimdan_kaldir(self):
        yuzuk = self.servis.yuzuk_ekle("Berkay", "Ring", 55)
        self.servis.eslestir(yuzuk.cihaz_id)
        self.servis.cevrimdisi_yap(yuzuk.cihaz_id)
        self.assertEqual(yuzuk.durum, "cevrimdisi")
        self.servis.kullanimdan_kaldir(yuzuk.cihaz_id, "batarya arizasi")
        self.assertEqual(yuzuk.durum, "kullanim_disi")
        self.assertEqual(yuzuk.kaldirma_nedeni, "batarya arizasi")
        with self.assertRaises(DurumGecisHatasi):
            self.servis.eslestir(yuzuk.cihaz_id)
        with self.assertRaises(CihazDogrulamaHatasi):
            saat = self.servis.saat_ekle("Yigit", "Watch", 40)
            self.servis.kullanimdan_kaldir(saat.cihaz_id, 123)

    #servis uzerinden sarj etme ve pil tuketme kontrollerini test eder
    def test_sarj_et_ve_pil_tuket(self):
        saat = self.servis.saat_ekle("Yigit", "Watch", 85)
        self.servis.eslestir(saat.cihaz_id)
        yeni_pil = self.servis.sarj_et(saat.cihaz_id, 25)
        self.assertEqual(yeni_pil, 100)
        kalan = self.servis.pil_tuket(saat.cihaz_id, 40)
        self.assertEqual(kalan, 60)
        self.assertEqual(saat.durum, "eslesmis")
        sifir = self.servis.pil_tuket(saat.cihaz_id, 80)
        self.assertEqual(sifir, 0)
        self.assertEqual(saat.durum, "cevrimdisi")
        with self.assertRaises(CihazDogrulamaHatasi):
            self.servis.sarj_et(saat.cihaz_id, 0)
        with self.assertRaises(CihazDogrulamaHatasi):
            self.servis.pil_tuket(saat.cihaz_id, -3)
        self.servis.kullanimdan_kaldir(saat.cihaz_id, "eski model")
        with self.assertRaises(DurumGecisHatasi):
            self.servis.sarj_et(saat.cihaz_id, 20)
        with self.assertRaises(DurumGecisHatasi):
            self.servis.pil_tuket(saat.cihaz_id, 5)

    #sahip degistirme ve kullanim disi cihazda degisiklik engelini test eder
    def test_sahip_degistir(self):
        bileklik = self.servis.bileklik_ekle("Berkay Ahiska", "FitBand", 70)
        guncel = self.servis.sahip_degistir(bileklik.cihaz_id, "Omer Cesmeci")
        self.assertEqual(guncel.sahip_adi, "Omer Cesmeci")
        with self.assertRaises(CihazDogrulamaHatasi):
            self.servis.sahip_degistir(bileklik.cihaz_id, "A")
        self.servis.kullanimdan_kaldir(bileklik.cihaz_id, "kayboldu")
        with self.assertRaises(DurumGecisHatasi):
            self.servis.sahip_degistir(bileklik.cihaz_id, "Yusuf Demir")

    #modul 2 entegrasyonu icin olcum kabul kontrolunu tum durumlarda test eder
    def test_olcum_kabul_eder_mi(self):
        self.assertFalse(self.servis.olcum_kabul_eder_mi("YOK-9999"))
        saat = self.servis.saat_ekle("Yigit", "Watch", 30)
        self.assertFalse(self.servis.olcum_kabul_eder_mi(saat.cihaz_id))
        self.servis.eslestir(saat.cihaz_id)
        self.assertTrue(self.servis.olcum_kabul_eder_mi(saat.cihaz_id))
        self.servis.pil_tuket(saat.cihaz_id, 30)
        self.assertFalse(self.servis.olcum_kabul_eder_mi(saat.cihaz_id))
        self.servis.sarj_et(saat.cihaz_id, 50)
        self.servis.eslestir(saat.cihaz_id)
        self.assertTrue(self.servis.olcum_kabul_eder_mi(saat.cihaz_id))
        self.servis.kullanimdan_kaldir(saat.cihaz_id, "bozuldu")
        self.assertFalse(self.servis.olcum_kabul_eder_mi(saat.cihaz_id))

    #dusuk pil uyarilarinin esik ve kullanim disi kuralina gore uretildigini test eder
    def test_dusuk_pil_uyarilari(self):
        s1 = self.servis.saat_ekle("Yigit", "Watch 1", 15)
        s2 = self.servis.bileklik_ekle("Hayrulnisa", "Band 1", 80)
        s3 = self.servis.yuzuk_ekle("Berkay", "Ring 1", 10)
        self.servis.kullanimdan_kaldir(s3.cihaz_id, "arizali")
        uyarilar = self.servis.dusuk_pil_uyarilari(20)
        self.assertEqual(len(uyarilar), 1)
        self.assertIn(s1.cihaz_id, uyarilar[0])
        self.assertIn("Yigit", uyarilar[0])
        self.assertIn("%15", uyarilar[0])
        genis_uyarilar = self.servis.dusuk_pil_uyarilari(85)
        self.assertEqual(len(genis_uyarilar), 2)
        self.assertTrue(any(s2.cihaz_id in m for m in genis_uyarilar))

    #sahip tur ve durum bazli servis filtreleme metotlarini test eder
    def test_servis_filtreleme_metotlari(self):
        s1 = self.servis.saat_ekle("Yigit Topuksak", "Watch 1", 90)
        s2 = self.servis.saat_ekle("Yigit Topuksak", "Watch 2", 40)
        b1 = self.servis.bileklik_ekle("Hayrulnisa", "Band 1", 60)
        y1 = self.servis.yuzuk_ekle("Berkay", "Ring 1", 70)
        self.servis.eslestir(s1.cihaz_id)
        self.servis.eslestir(b1.cihaz_id)
        self.servis.kullanimdan_kaldir(y1.cihaz_id, "kirik")
        self.assertEqual(len(self.servis.sahip_cihazlari("yigit topuksak")), 2)
        self.assertEqual(len(self.servis.tur_cihazlari("akilli_saat")), 2)
        self.assertEqual(len(self.servis.tur_cihazlari("akilli_bileklik")), 1)
        self.assertEqual(len(self.servis.tur_cihazlari("akilli_yuzuk")), 1)
        self.assertEqual(len(self.servis.durum_cihazlari("eslesmis")), 2)
        self.assertEqual(len(self.servis.durum_cihazlari("cevrimdisi")), 1)
        self.assertEqual(len(self.servis.durum_cihazlari("kullanim_disi")), 1)
        self.assertEqual(s2.durum, "cevrimdisi")

    #tum cihaz turlerinde cok bicimli kalan pil suresi raporunu test eder
    def test_tum_pil_sureleri_raporu(self):
        s1 = self.servis.saat_ekle("Yigit", "Watch GPS", 50, "AMOLED", True)
        s2 = self.servis.saat_ekle("Yigit", "Watch Eco", 50, "LCD", False)
        b1 = self.servis.bileklik_ekle("Hayrulnisa", "Band", 50, 5)
        y1 = self.servis.yuzuk_ekle("Berkay", "Ring Uyku", 50, 9, True)
        y2 = self.servis.yuzuk_ekle("Omer", "Ring Sade", 50, 10, False)
        self.servis.kullanimdan_kaldir(y2.cihaz_id, "iptal")
        rapor = self.servis.tum_pil_sureleri_raporu()
        self.assertEqual(rapor[s1.cihaz_id], 12.0)
        self.assertEqual(rapor[s2.cihaz_id], 20.0)
        self.assertEqual(rapor[b1.cihaz_id], 90.0)
        self.assertEqual(rapor[y1.cihaz_id], 60.0)
        self.assertEqual(rapor[y2.cihaz_id], 0.0)

    #en uzun pil sureli cihaz secimini bos ve dolu depoda test eder
    def test_en_uzun_pilli_cihaz(self):
        self.assertIsNone(self.servis.en_uzun_pilli_cihaz())
        saat = self.servis.saat_ekle("Yigit", "Watch", 100, "AMOLED", True)
        bileklik = self.servis.bileklik_ekle("Hayrulnisa", "Band", 100, 5)
        yuzuk = self.servis.yuzuk_ekle("Berkay", "Ring", 100, 9, False)
        self.assertIs(self.servis.en_uzun_pilli_cihaz(), bileklik)
        self.servis.pil_tuket(bileklik.cihaz_id, 50)
        self.assertIs(self.servis.en_uzun_pilli_cihaz(), yuzuk)
        self.servis.kullanimdan_kaldir(yuzuk.cihaz_id, "eski")
        self.assertIs(self.servis.en_uzun_pilli_cihaz(), bileklik)
        self.assertEqual(saat.kalan_pil_saati(), 24.0)

    #cok bicimli cihaz ozet listesinin dogru formatta uretildigini test eder
    def test_cihaz_ozet_listesi(self):
        saat = self.servis.saat_ekle("Yigit", "Watch", 50, "AMOLED", True)
        bileklik = self.servis.bileklik_ekle("Hayrulnisa", "Band", 50, 5)
        ozetler = self.servis.cihaz_ozet_listesi()
        self.assertEqual(len(ozetler), 2)
        self.assertTrue(any(saat.cihaz_id in o and "12.0 saat" in o for o in ozetler))
        self.assertTrue(any(bileklik.cihaz_id in o and "90.0 saat" in o for o in ozetler))

    #genel ozet sozlugunun bos ve dolu sistemde dogru hesaplandigini test eder
    def test_genel_ozet_bos_ve_dolu(self):
        bos = self.servis.genel_ozet()
        self.assertEqual(bos["toplam_cihaz"], 0)
        self.assertEqual(bos["aktif_cihaz"], 0)
        self.assertEqual(bos["ortalama_pil"], 0.0)
        self.assertEqual(bos["tur_dagilimi"], {})
        self.assertEqual(bos["durum_dagilimi"], {})
        s1 = self.servis.saat_ekle("Yigit", "Watch", 80)
        b1 = self.servis.bileklik_ekle("Hayrulnisa", "Band", 60)
        y1 = self.servis.yuzuk_ekle("Berkay", "Ring", 40)
        self.servis.eslestir(s1.cihaz_id)
        self.servis.eslestir(b1.cihaz_id)
        self.servis.kullanimdan_kaldir(y1.cihaz_id, "eski")
        dolu = self.servis.genel_ozet()
        self.assertEqual(dolu["toplam_cihaz"], 3)
        self.assertEqual(dolu["aktif_cihaz"], 2)
        self.assertEqual(dolu["ortalama_pil"], 60.0)
        self.assertEqual(dolu["tur_dagilimi"]["akilli_saat"], 1)
        self.assertEqual(dolu["tur_dagilimi"]["akilli_bileklik"], 1)
        self.assertEqual(dolu["tur_dagilimi"]["akilli_yuzuk"], 1)
        self.assertEqual(dolu["durum_dagilimi"]["eslesmis"], 2)
        self.assertEqual(dolu["durum_dagilimi"]["kullanim_disi"], 1)

    #uc cihazla uctan uca yasam dongusu senaryosunu dogrular
    def test_uctan_uca_servis_akisi(self):
        saat = self.servis.saat_ekle("Yigit", "Watch Ultra", 50, "AMOLED", True)
        bileklik = self.servis.bileklik_ekle("Hayrulnisa", "Band Pro", 25, 5)
        yuzuk = self.servis.yuzuk_ekle("Berkay", "Ring One", 90, 10, True)
        self.servis.eslestir(saat.cihaz_id)
        self.servis.eslestir(bileklik.cihaz_id)
        self.servis.eslestir(yuzuk.cihaz_id)
        self.servis.senkronize_et(saat.cihaz_id, pil_tuketimi=10)
        self.servis.pil_tuket(bileklik.cihaz_id, 10)
        self.servis.sarj_et(yuzuk.cihaz_id, 10)
        self.servis.sahip_degistir(yuzuk.cihaz_id, "Omer Cesmeci")
        self.assertEqual(saat.pil_seviyesi, 40)
        self.assertEqual(bileklik.pil_seviyesi, 15)
        self.assertEqual(yuzuk.pil_seviyesi, 100)
        self.assertEqual(yuzuk.sahip_adi, "Omer Cesmeci")
        self.assertTrue(self.servis.olcum_kabul_eder_mi(saat.cihaz_id))
        self.assertEqual(len(self.servis.dusuk_pil_uyarilari(20)), 1)
        ozet = self.servis.genel_ozet()
        self.assertEqual(ozet["toplam_cihaz"], 3)
        self.assertEqual(ozet["aktif_cihaz"], 3)


#sinir durumlari ayni duruma gecis depo hata kontrolleri ve coklu islem gecmisini test eder
class TestSinirDurumlari(unittest.TestCase):
    #her test oncesi sayaclari sifirlar ve yeni servis olusturur
    def setUp(self):
        GiyilebilirCihaz.sayaclari_sifirla()
        self.servis = CihazServisi()

    #ayni duruma tekrar gecis yapildiginda gecmisin gereksiz buyumedigini test eder
    def test_ayni_duruma_gecis_ve_gecmis_korumasi(self):
        saat = self.servis.saat_ekle("Yigit", "Watch", 70)
        self.servis.eslestir(saat.cihaz_id)
        onceki_uzunluk = len(saat.islem_gecmisi)
        saat.durum_degistir("eslesmis")
        self.assertEqual(len(saat.islem_gecmisi), onceki_uzunluk)
        self.assertIsInstance(saat.islem_gecmisi, tuple)
        with self.assertRaises(AttributeError):
            saat.islem_gecmisi.append("disaridan")

    #pil dusuk esigi icin gecersiz deger girildiginde dogrulama hatasini test eder
    def test_pil_dusuk_esik_dogrulamasi(self):
        bileklik = self.servis.bileklik_ekle("Hayrulnisa", "Band", 20, 5)
        self.assertTrue(bileklik.pil_dusuk_mu())
        self.assertTrue(bileklik.pil_dusuk_mu(20))
        self.assertFalse(bileklik.pil_dusuk_mu(19))
        for hatali in (-1, 101, True, "20"):
            with self.assertRaises(CihazDogrulamaHatasi):
                bileklik.pil_dusuk_mu(hatali)

    #depo guncelleme metodunun cihaz olmayan nesneleri reddettigini test eder
    def test_depo_gecersiz_guncelleme_ve_bos_filtreler(self):
        depo = CihazDeposu()
        with self.assertRaises(CihazDogrulamaHatasi):
            depo.guncelle("gecersiz_nesne")
        self.assertEqual(depo.hepsini_listele(), [])
        self.assertEqual(depo.sahibe_gore_listele("Kimse"), [])
        self.assertEqual(depo.duruma_gore_listele("eslesmis"), [])
        self.assertEqual(depo.ture_gore_listele("akilli_saat"), [])
        self.assertEqual(depo.dusuk_pilli_cihazlar(), [])
        self.assertEqual(depo.aktif_cihazlar(), [])

    #uc farkli alt sinifin ortak listede cok bicimli metot cagrilarini test eder
    def test_cok_bicimli_liste_dongusu(self):
        cihazlar = [
            self.servis.saat_ekle("Yigit", "Watch", 100, "AMOLED", True),
            self.servis.bileklik_ekle("Hayrulnisa", "Band", 100, 5),
            self.servis.yuzuk_ekle("Berkay", "Ring", 100, 9, True),
        ]
        turler = []
        sureler = []
        for cihaz in cihazlar:
            turler.append(cihaz.cihaz_turu)
            sureler.append(cihaz.kalan_pil_saati())
        self.assertEqual(turler, ["akilli_saat", "akilli_bileklik", "akilli_yuzuk"])
        self.assertEqual(sureler, [24.0, 180.0, 120.0])

    #bos neden ile kullanimdan kaldirma ve sifir pil tuketimi sinirini test eder
    def test_bos_neden_ve_sifir_pil_tuketimi(self):
        yuzuk = self.servis.yuzuk_ekle("Omer", "Ring", 50, 8, False)
        self.servis.eslestir(yuzuk.cihaz_id)
        kalan = self.servis.pil_tuket(yuzuk.cihaz_id, 0)
        self.assertEqual(kalan, 50)
        self.assertEqual(yuzuk.durum, "eslesmis")
        self.servis.kullanimdan_kaldir(yuzuk.cihaz_id)
        self.assertEqual(yuzuk.durum, "kullanim_disi")
        self.assertEqual(yuzuk.kaldirma_nedeni, "")
        self.assertEqual(yuzuk.kalan_pil_saati(), 0.0)

if __name__ == "__main__":
    unittest.main()