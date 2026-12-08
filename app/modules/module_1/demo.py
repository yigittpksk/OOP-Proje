from .base import CihazDogrulamaHatasi, CihazKayitHatasi, DurumGecisHatasi, GiyilebilirCihaz
from .implementations import AkilliBileklik, AkilliSaat, AkilliYuzuk, CihazServisi


#ekrana bolum basligi yazdirir(guzel gorunsun diye duzenli)
def baslik_yazdir(metin):
    print("\n" + "-" * 50)
    print(metin)
    print("-" * 50)


#uc farkli cihaz turunu servis uzerinden olusturup listeler
def cihaz_olusturma_senaryosu(servis):
    baslik_yazdir("1.CIHAZ OLUSTURMA VE LISTELEME")
    saat = servis.saat_ekle("Yigit Topuksak", "Watch Pro 5",85,"AMOLED",True)
    bileklik = servis.bileklik_ekle("Hayrulnisa Kandemir", "FitBand 7", 60, 5)
    yuzuk = servis.yuzuk_ekle("Berkay Ahiska", "SmartRing 2", 45, 10, True)
    saat2 = servis.saat_ekle("Yigit Topuksak", "Sport Watch", 18, "LCD", False)

    for ozet in servis.cihaz_ozet_listesi():
        print("-", ozet)

    print("bileklik yuzmeye uygun mu:", bileklik.yuzmeye_uygun_mu())
    return saat, bileklik, yuzuk, saat2


#cihazlarin eslestirme senkronizasyon sarj ve pil tuketimi adimlarini gosterir
def yasam_dongusu_senaryosu(servis, saat, bileklik, yuzuk, saat2):
    baslik_yazdir("2. ESLESTIRME SENKRONIZASYON VE PIL YONETIMI")
    servis.eslestir(saat.cihaz_id)
    servis.eslestir(bileklik.cihaz_id)
    servis.eslestir(yuzuk.cihaz_id)

    print("saat durumu:", saat.durum)
    print("saat olcum kabul eder mi:", servis.olcum_kabul_eder_mi(saat.cihaz_id))
    print("saat2 olcum kabul eder mi:", servis.olcum_kabul_eder_mi(saat2.cihaz_id))

    servis.senkronize_et(saat.cihaz_id, pil_tuketimi=5)
    print("senkronizasyon sonrasi saat pili:", saat.pil_seviyesi)

    servis.pil_tuket(bileklik.cihaz_id, 45)
    print("pil tuketimi sonrasi bileklik pili:", bileklik.pil_seviyesi)

    servis.sarj_et(yuzuk.cihaz_id, 30)
    print("sarj sonrasi yuzuk pili:", yuzuk.pil_seviyesi)

    servis.sahip_degistir(yuzuk.cihaz_id, "Omer Cesmeci")
    print("yuzuk yeni sahibi:", yuzuk.sahip_adi)

    servis.cevrimdisi_yap(bileklik.cihaz_id)
    print("bileklik yeni durumu:", bileklik.durum)


#cok bicimlilik ile farkli cihaz turlerinin pil surelerini karsilastirir
def cok_bicimlilik_ve_rapor_senaryosu(servis):
    baslik_yazdir("3. COK BICIMLILIK VE RAPORLAMA")
    pil_raporu = servis.tum_pil_sureleri_raporu()
    for cihaz_id, saat_suresi in pil_raporu.items():
        cihaz = servis.cihaz_getir(cihaz_id)
        print(f"- {cihaz_id} ({cihaz.cihaz_turu}): tahmini {saat_suresi} saat")

    en_uzun = servis.en_uzun_pilli_cihaz()
    if en_uzun is not None:
        print("en uzun pil sureli cihaz:", en_uzun.cihaz_id, "-", en_uzun.kalan_pil_saati(), "saat")

    print("\ndusuk pil uyarilari:")
    for uyari in servis.dusuk_pil_uyarilari(20):
        print("-", uyari)

    print("\nYigit Topuksak cihazlari:")
    for cihaz in servis.sahip_cihazlari("Yigit Topuksak"):
        print("-", cihaz)

    print("\nGenel ozet:")
    ozet = servis.genel_ozet()
    for anahtar, deger in ozet.items():
        print(f"- {anahtar}: {deger}")


#statik metotlar ve kullanimdan kaldirma islemlerini gosterir
def yardimci_metot_ve_kaldirma_senaryosu(servis, saat2):
    baslik_yazdir("4. STATIK METOTLAR VE KULLANIMDAN KALDIRMA")
    print("pil 75 gecerli mi:", GiyilebilirCihaz.pil_gecerli_mi(75))
    print("pil 150 gecerli mi:", GiyilebilirCihaz.pil_gecerli_mi(150))
    print("durum eslesmis gecerli mi:", GiyilebilirCihaz.durum_gecerli_mi("eslesmis"))
    print("durum kapali gecerli mi:", GiyilebilirCihaz.durum_gecerli_mi("kapali"))
    print("ornek yeni id:", GiyilebilirCihaz.yeni_id_uret("TST"))

    servis.kullanimdan_kaldir(saat2.cihaz_id, "ekran arizasi")
    print("kaldirilan cihaz durumu:", saat2.durum)
    print("kaldirma nedeni:", saat2.kaldirma_nedeni)
    print("islem gecmisi kayit sayisi:", len(saat2.islem_gecmisi))


#beklenen dogrulama kayit ve durum gecis hatalarini yakalayarak gosterir
def hata_yonetimi_senaryosu(servis, saat, saat2):
    baslik_yazdir("5. HATA YONETIMI SENARYOLARI")

    try:
        GiyilebilirCihaz("CHZ-9999", "Yusuf Demir", "Model X", 50)
    except TypeError as hata:
        print("soyut sinif hatasi yakalandi:", hata)

    try:
        AkilliSaat("HAT-0001", "Yusuf Demir", "Saat X", 140)
    except CihazDogrulamaHatasi as hata:
        print("pil dogrulama hatasi yakalandi:", hata)

    try:
        AkilliSaat("HAT-0002", "Yusuf Demir", "Saat X", 80, ekran_turu="PLAZMA")
    except CihazDogrulamaHatasi as hata:
        print("ekran dogrulama hatasi yakalandi:", hata)

    try:
        AkilliBileklik("HAT-0003", "Yusuf Demir", "Band X", 80, su_dayanimi_atm=50)
    except CihazDogrulamaHatasi as hata:
        print("su dayanimi hatasi yakalandi:", hata)

    try:
        AkilliYuzuk("HAT-0004", "Yusuf Demir", "Ring X", 80, yuzuk_olcusu=25)
    except CihazDogrulamaHatasi as hata:
        print("yuzuk olcusu hatasi yakalandi:", hata)

    try:
        servis.cihaz_ekle(saat)
    except CihazKayitHatasi as hata:
        print("tekrarli kayit hatasi yakalandi:", hata)

    try:
        servis.cihaz_getir("YOK-9999")
    except CihazKayitHatasi as hata:
        print("bulunamadi hatasi yakalandi:", hata)

    try:
        servis.eslestir(saat2.cihaz_id)
    except DurumGecisHatasi as hata:
        print("durum gecis hatasi yakalandi:", hata)


#modul 1 icin tum demo senaryolarini sirayla calistirir
def demo_calistir():
    GiyilebilirCihaz.sayaclari_sifirla()
    servis = CihazServisi()
    saat, bileklik, yuzuk, saat2 = cihaz_olusturma_senaryosu(servis)
    yasam_dongusu_senaryosu(servis, saat, bileklik, yuzuk, saat2)
    cok_bicimlilik_ve_rapor_senaryosu(servis)
    yardimci_metot_ve_kaldirma_senaryosu(servis, saat2)
    hata_yonetimi_senaryosu(servis, saat, saat2)
    baslik_yazdir("MODUL 1 DEMO BASARIYLA TAMAMLANDI")


if __name__ == "__main__":
    demo_calistir()