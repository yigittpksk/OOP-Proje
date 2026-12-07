from .base import CihazDogrulamaHatasi, CihazKayitHatasi, DurumGecisHatasi, GiyilebilirCihaz
from .repository import CihazDeposu

#akilli saat cihazlarini temsil eden alt sinif
class AkilliSaat(GiyilebilirCihaz):
    DESTEKLENEN_EKRANLAR = ("AMOLED","OLED","LCD")

    #ortak alanlari ust sinifa kurdurup ekran turu ve gps bilgisini ekler
    def __init__(self, cihaz_id, sahip_adi, model, pil_seviyesi, ekran_turu="AMOLED", gps_acik=True, durum="cevrimdisi"):
        super().__init__(cihaz_id, sahip_adi, model, pil_seviyesi, durum)
        self.ekran_turu = ekran_turu
        self.gps_acik = gps_acik

    #ekran turunu dondurur.
    @property
    def ekran_turu(self):
        return self._ekran_turu

    #ekran turunun gecerli olup olmadigfini kontrol eder
    @ekran_turu.setter
    def ekran_turu(self,yeni_ekran):
        if not isinstance(yeni_ekran,str) or yeni_ekran.strip().upper() not in self.DESTEKLENEN_EKRANLAR:
            raise CihazDogrulamaHatasi("ekran turu AMOLED, OLED veya LCD olmalidir.")
        self._ekran_turu = yeni_ekran.strip().upper()

    #gps durumunu dondurur
    @property
    def gps_acik(self):
        return self._gps_acik

    #gps degerinin true ya da false olup olmadigini kontrol eder
    @gps_acik.setter
    def gps_acik(self,yeni_deger):
        if not isinstance(yeni_deger,bool):
            raise CihazDogrulamaHatasi("gps_acik degeri True veya False olmalidir.")
        self._gps_acik = yeni_deger

    #cihaz turunu akilli_saat olarak dondurur
    @property
    def cihaz_turu(self):
        return "akilli_saat"

    #gps durumuna gore tahmini kalan pil suresini saat olarak hesaplar
    def kalan_pil_saati(self):
        if self.pil_seviyesi == 0 or self.durum == "kullanim_disi":
            return 0.0
        if self._gps_acik:
            temel_saat = 24.0
        else:
            temel_saat = 40.0
        return round((self.pil_seviyesi / 100.0)* temel_saat, 1)

    #akilli bileklik cihazlarini temsil eden alt sinif
class AkilliBileklik(GiyilebilirCihaz):
    #ortak alanlari ust sinifa kurdurup su gecirmezlik bilgisi ekler
    def __init__(self, cihaz_id, sahip_adi, model, pil_seviyesi,su_dayanimi_atm=5,durum="cevrimdisi"):
        super().__init__(cihaz_id, sahip_adi, model, pil_seviyesi, durum)
        self.su_dayanimi_atm = su_dayanimi_atm

    #su gecirmezlik derecesini atm turunden dondurur
    @property
    def su_dayanimi_atm(self):
        return self._su_dayanimi_atm

    #su gecirmezlik degerinin 1-20 arasi ve tam sayi olmasini kontrol eder
    @su_dayanimi_atm.setter
    def su_dayanimi_atm(self,yeni_atm):
        if isinstance(yeni_atm,bool) or not isinstance(yeni_atm,int) or not (1<= yeni_atm <=20):
            raise CihazDogrulamaHatasi("su dayanimi 1 ile 20 atm arasi tam sayi olmalidir.")
        self._su_dayanimi_atm = yeni_atm

    #cihaz turunu akilli_bileklik olarak dondurur
    @property
    def cihaz_turu(self):
        return "akilli_bileklik"

    #bileklkik icin tahmini kalan pil suresini saat olarak hesaplar
    def kalan_pil_saati(self):
        if self.pil_seviyesi == 0 or self.durum == "kullanim_disi":
            return 0.0
        return round((self.pil_seviyesi / 100.0) * 180.0 ,1)

    #bilekligin yuzmeye uygun olup olmadigini dondurur
    def yuzmeye_uygun_mu(self):
        return self._su_dayanimi_atm >=5

#akilli yuzuk cihazlarini temsil eden alt sinif
class AkilliYuzuk(GiyilebilirCihaz):
    #ortak alanlari ust sinifa yuzuk olcusu ve uyku takibini ekler ekler
    def __init__(self, cihaz_id, sahip_adi, model, pil_seviyesi, yuzuk_olcusu =9, uyku_takibi=True, durum="cevrimdisi"):
        super().__init__(cihaz_id, sahip_adi, model, pil_seviyesi, durum)
        self.yuzuk_olcusu = yuzuk_olcusu
        self.uyku_takibi = uyku_takibi

    #yuzuk olcusunu dondurur
    @property
    def yuzuk_olcusu(self):
        return self._yuzuk_olcusu

    #yuzuk olcusunun 4  ile 15 arasi tam sayi olmasini kontrol eder
    @yuzuk_olcusu.setter
    def yuzuk_olcusu(self,yeni_olcu):
        if isinstance(yeni_olcu,bool) or not isinstance(yeni_olcu,int) or not 4<= yeni_olcu <=15:
            raise CihazDogrulamaHatasi("Yuzuk olcusu 4 ile 15 arasi tam sayi olmalidir")
        self._yuzuk_olcusu = yeni_olcu

    #uyku takibinin acik olup olmadigini dondurur
    @property
    def uyku_takibi(self):
        return self._uyku_takibi

    #uyku takibinin true ya da false olmasini kontrol eder
    @uyku_takibi.setter
    def uyku_takibi(self,acik_mi):
        if not isinstance(acik_mi,bool):
            raise CihazDogrulamaHatasi("uyku_takibi degeri True ya da False olmalidir.")
        self._uyku_takibi = acik_mi

    #cihaz turunu akilli_yuzuk olarak dondurur
    @property
    def cihaz_turu(self):
        return "akilli_yuzuk"

    #uyku takibinin acik olup olmamasina gore yuzugun tahmini kalan pil suresini hesaplar
    def kalan_pil_saati(self):
        if self.pil_seviyesi == 0 or self.durum == "kullanim_disi":
            return 0.0
        if self._uyku_takibi:
            temel_saat = 120.0
        else:
            temel_saat = 168.0
        return round((self.pil_seviyesi / 100.0)* temel_saat, 1)
    
#cihaz ekleme eslestirme pil yonetimi ve raporlama islemlerini yuruten servis sinifi
class CihazServisi:
    #depo nesnesiyle servisi baslatir verilmezse yeni depo olusturur
    def __init__(self, depo=None):
        if depo is None:
            self._depo = CihazDeposu()
        else:
            self._depo = depo

    #servisin kullandigi depo nesnesini dondurur
    @property
    def depo(self):
        return self._depo

    #hazir bir cihaz nesnesini dogrulayip depoya kaydeder
    def cihaz_ekle(self, cihaz):
        return self._depo.ekle(cihaz)

    #yeni bir akilli saat olusturup depoya ekler
    def saat_ekle(self, sahip_adi, model, pil_seviyesi=100, ekran_turu="AMOLED", gps_acik=True, cihaz_id=None):
        if cihaz_id is None:
            cihaz_id = GiyilebilirCihaz.yeni_id_uret("SAT")
        saat = AkilliSaat(cihaz_id, sahip_adi, model, pil_seviyesi, ekran_turu, gps_acik)
        return self._depo.ekle(saat)

    #yeni bir akilli bileklik olusturup depoya ekler
    def bileklik_ekle(self, sahip_adi, model, pil_seviyesi=100, su_dayanimi_atm=5, cihaz_id=None):
        if cihaz_id is None:
            cihaz_id = GiyilebilirCihaz.yeni_id_uret("BLK")
        bileklik = AkilliBileklik(cihaz_id, sahip_adi, model, pil_seviyesi, su_dayanimi_atm)
        return self._depo.ekle(bileklik)

    #yeni bir akilli yuzuk olusturup depoya ekler
    def yuzuk_ekle(self, sahip_adi, model, pil_seviyesi=100, yuzuk_olcusu=9, uyku_takibi=True, cihaz_id=None):
        if cihaz_id is None:
            cihaz_id = GiyilebilirCihaz.yeni_id_uret("YZK")
        yuzuk = AkilliYuzuk(cihaz_id, sahip_adi, model, pil_seviyesi, yuzuk_olcusu, uyku_takibi)
        return self._depo.ekle(yuzuk)

    #kimligi verilen cihazi depodan getirir
    def cihaz_getir(self, cihaz_id):
        return self._depo.getir(cihaz_id)

    #kimligi verilen cihazi depodan siler
    def cihaz_sil(self, cihaz_id):
        return self._depo.sil(cihaz_id)

    #depodaki tum cihazlari liste olarak dondurur
    def tum_cihazlar(self):
        return self._depo.hepsini_listele()

    #cihazin pilini kontrol edip durumunu eslesmis yapar
    def eslestir(self, cihaz_id):
        cihaz = self._depo.getir(cihaz_id)
        if cihaz.pil_seviyesi == 0:
            raise DurumGecisHatasi("pili bitik cihaz eslestirilemez")
        cihaz.durum_degistir("eslesmis")
        self._depo.guncelle(cihaz)
        return cihaz

    #eslesmis cihazi senkronize eder ve belirlenen miktarda pil tuketir
    def senkronize_et(self, cihaz_id, pil_tuketimi=2):
        cihaz = self._depo.getir(cihaz_id)
        if cihaz.durum != "eslesmis":
            raise DurumGecisHatasi("yalnizca eslesmis cihaz senkronize edilebilir")
        if cihaz.pil_seviyesi == 0:
            raise DurumGecisHatasi("pili bitik cihaz senkronize edilemez")
        cihaz.durum_degistir("senkronize_ediliyor")
        cihaz.pil_tuket(pil_tuketimi)
        if cihaz.pil_seviyesi > 0:
            cihaz.durum_degistir("eslesmis")
        self._depo.guncelle(cihaz)
        return cihaz

    #cihazi cevrimdisi durumuna alir
    def cevrimdisi_yap(self, cihaz_id):
        cihaz = self._depo.getir(cihaz_id)
        cihaz.durum_degistir("cevrimdisi")
        self._depo.guncelle(cihaz)
        return cihaz

    #cihazi nedeni ile birlikte kullanim disi birakir
    def kullanimdan_kaldir(self, cihaz_id, neden=""):
        cihaz = self._depo.getir(cihaz_id)
        cihaz.kullanimdan_kaldir(neden)
        self._depo.guncelle(cihaz)
        return cihaz

    #kimligi verilen cihazi belirtilen yuzde kadar sarj eder
    def sarj_et(self, cihaz_id, miktar):
        cihaz = self._depo.getir(cihaz_id)
        yeni_pil = cihaz.sarj_et(miktar)
        self._depo.guncelle(cihaz)
        return yeni_pil

    #kimligi verilen cihazin pilini belirtilen miktar kadar dusurur
    def pil_tuket(self, cihaz_id, miktar):
        cihaz = self._depo.getir(cihaz_id)
        yeni_pil = cihaz.pil_tuket(miktar)
        self._depo.guncelle(cihaz)
        return yeni_pil

    #cihazin sahibini yeni kullanici adiyla gunceller
    def sahip_degistir(self, cihaz_id, yeni_sahip):
        cihaz = self._depo.getir(cihaz_id)
        if cihaz.durum == "kullanim_disi":
            raise DurumGecisHatasi("kullanim disi cihazin sahibi degistirilemez")
        cihaz.sahip_adi = yeni_sahip
        self._depo.guncelle(cihaz)
        return cihaz

    #modul 2 entegrasyonu icin cihazin olcum kabul edip etmedigini dondurur
    def olcum_kabul_eder_mi(self, cihaz_id):
        cihaz = self._depo.bul(cihaz_id)
        if cihaz is None:
            return False
        return cihaz.aktif_mi()

    #pil seviyesi esik altindaki cihazlar icin uyari mesajlari olusturur
    def dusuk_pil_uyarilari(self, esik=20):
        uyarilar = []
        dusukler = self._depo.dusuk_pilli_cihazlar(esik)
        for cihaz in dusukler:
            if cihaz.durum != "kullanim_disi":
                mesaj = f"UYARI: {cihaz.cihaz_id} ({cihaz.sahip_adi}) pili dusuk: %{cihaz.pil_seviyesi}"
                uyarilar.append(mesaj)
        return uyarilar

    #belirli bir kullaniciya ait cihazlari dondurur
    def sahip_cihazlari(self, sahip_adi):
        return self._depo.sahibe_gore_listele(sahip_adi)

    #belirli bir turdeki cihazlari dondurur
    def tur_cihazlari(self, cihaz_turu):
        return self._depo.ture_gore_listele(cihaz_turu)

    #belirli bir durumdaki cihazlari dondurur
    def durum_cihazlari(self, durum):
        return self._depo.duruma_gore_listele(durum)

    #tum cihazlar icin cok bicimli olarak tahmini pil surelerini hesaplar
    def tum_pil_sureleri_raporu(self):
        rapor = {}
        for cihaz in self._depo.hepsini_listele():
            rapor[cihaz.cihaz_id] = cihaz.kalan_pil_saati()
        return rapor

    #depodaki cihazlar arasindan tahmini pil suresi en uzun olani bulur
    def en_uzun_pilli_cihaz(self):
        cihazlar = self._depo.hepsini_listele()
        if not cihazlar:
            return None
        en_iyi = cihazlar[0]
        for cihaz in cihazlar[1:]:
            if cihaz.kalan_pil_saati() > en_iyi.kalan_pil_saati():
                en_iyi = cihaz
        return en_iyi

    #tum cihazlarin metin ozetlerini cok bicimli olarak listeler
    def cihaz_ozet_listesi(self):
        ozetler = []
        for cihaz in self._depo.hepsini_listele():
            satir = f"{cihaz} | Kalan: {cihaz.kalan_pil_saati()} saat"
            ozetler.append(satir)
        return ozetler

    #sistemdeki cihaz sayilarini durum ve ture gore ozet sozluk olarak dondurur
    def genel_ozet(self):
        cihazlar = self._depo.hepsini_listele()
        tur_dagilimi = {}
        durum_dagilimi = {}
        toplam_pil = 0
        for cihaz in cihazlar:
            toplam_pil += cihaz.pil_seviyesi
            if cihaz.cihaz_turu in tur_dagilimi:
                tur_dagilimi[cihaz.cihaz_turu] += 1
            else:
                tur_dagilimi[cihaz.cihaz_turu] = 1
            if cihaz.durum in durum_dagilimi:
                durum_dagilimi[cihaz.durum] += 1
            else:
                durum_dagilimi[cihaz.durum] = 1
        if len(cihazlar) > 0:
            ortalama_pil = round(toplam_pil / len(cihazlar), 1)
        else:
            ortalama_pil = 0.0
        return {
            "toplam_cihaz": len(cihazlar),
            "aktif_cihaz": len(self._depo.aktif_cihazlar()),
            "ortalama_pil": ortalama_pil,
            "tur_dagilimi": tur_dagilimi,
            "durum_dagilimi": durum_dagilimi,
        }