from datetime import datetime
from app.modules.module_1 import CihazServisi, GiyilebilirCihaz
from app.modules.module_2.base import EslesmemisCihazHatasi
from app.modules.module_2.implementations import AdimOlcumu, NabizOlcumu, OlcumServisi, UykuOlcumu


#modul 1 ve modul 2 yi birlikte calistiran ana akis
def main():
    GiyilebilirCihaz.sayaclari_sifirla()
    cihaz_servisi = CihazServisi()

    print("--- 1. Cihaz ekleme ve eslestirme ---")
    saat = cihaz_servisi.saat_ekle("Yigit Topuksak", "Watch Pro 5", 85, "AMOLED", True)
    bileklik = cihaz_servisi.bileklik_ekle("Hayrulnisa Kandemir", "FitBand 7", 18, 5)
    yuzuk = cihaz_servisi.yuzuk_ekle("Berkay Ahiska", "SmartRing 2", 70, 10, True)

    cihaz_servisi.eslestir(saat.cihaz_id)
    cihaz_servisi.eslestir(bileklik.cihaz_id)

    for ozet in cihaz_servisi.cihaz_ozet_listesi():
        print(ozet)

    eslesmisler = []
    for cihaz in cihaz_servisi.tum_cihazlar():
        if cihaz_servisi.olcum_kabul_eder_mi(cihaz.cihaz_id):
            eslesmisler.append(cihaz.cihaz_id)

    print("olcum kabul eden cihazlar:", eslesmisler)

    print("\n--- 2. Eslesmis cihazdan olcum alma ---")
    olcum_servisi = OlcumServisi(eslesmis_cihazlar=eslesmisler)
    tarih = datetime(2026, 12, 11, 10, 30)

    adim = AdimOlcumu("ADM-0001", saat.cihaz_id, 9200, tarih, adim_hedefi=10000)
    nabiz = NabizOlcumu("NBZ-0002", saat.cihaz_id, 76, datetime(2026, 12, 11, 11, 0), dinlenme_nabzi=62)
    uyku = UykuOlcumu("UYK-0003", saat.cihaz_id, 460, datetime(2026, 12, 11, 22, 30), uyku_evresi="derin")

    sonuc = olcum_servisi.toplu_kaydet_ve_dogrula([adim, nabiz, uyku])
    print("dogrulanan olcumler:", sonuc["dogrulananlar"])

    gunluk = olcum_servisi.gunluk_ozet(saat.cihaz_id, tarih.date())
    print("gunluk ozet:", gunluk["tarih"], "| dogrulanan:", gunluk["dogrulanan_sayisi"], "| skor:", gunluk["genel_skor"])

    print("\n--- 3. Eslesmemis cihazdan olcum denemesi ---")
    try:
        hatali = AdimOlcumu("ADM-0004", yuzuk.cihaz_id, 5000, tarih)
        olcum_servisi.olcum_kaydet(hatali)
    except EslesmemisCihazHatasi as hata:
        print("olcum reddedildi:", hata)

    print("\n--- 4. Senkronizasyon ve ozet ---")
    cihaz_servisi.senkronize_et(saat.cihaz_id, pil_tuketimi=5)
    print("senkronizasyon sonrasi saat pili:", saat.pil_seviyesi)

    for uyari in cihaz_servisi.dusuk_pil_uyarilari(20):
        print(uyari)

    print("cihaz ozeti:", cihaz_servisi.genel_ozet())
    print("olcum dagilimi:", olcum_servisi.durum_dagilimi(saat.cihaz_id))


if __name__ == "__main__":
    main()
