from abc import ABC, abstractmethod
#tum hatalarin temel sinifi
class CihazHatasi(Exception):
    pass


#pil seviyesi,kullanici adi veya cihaz alanlari hataliysa firlatilir
class CihazDogrulamaHatasi(CihazHatasi, ValueError):
    pass


# uyguh olmayanb bir durum denendiginde firlatilir
class DurumGecisHatasi(CihazHatasi):
    pass


#aranan cihaz bulunamadiginda ya da ayni kimlik tekrarlarsa firlatilir
class CihazKayitHatasi(CihazHatasi):
    pass


# cihazlarin ortak soyut temel sinifi
class GiyilebilirCihaz(ABC):
    GECERLI_DURUMLAR = ("eslesmis", "senkronize_ediliyor", "cevrimdisi", "kullanim_disi")
    IZINLI_GECISLER = {
        "cevrimdisi": ("eslesmis", "kullanim_disi"),
        "eslesmis": ("senkronize_ediliyor", "cevrimdisi", "kullanim_disi"),
        "senkronize_ediliyor": ("eslesmis", "cevrimdisi", "kullanim_disi"),
        "kullanim_disi": (),
    }
    MIN_PIL = 0
    MAX_PIL = 100
    olusturulan_sayisi = 0
    VARSAYILAN_DUSUK_PIL_ESIGI = 20
    _id_sayaci = 0

    # cihazin temel alanlarini dogrulayan fonksiyon
    def __init__(self, cihaz_id, sahip_adi, model, pil_seviyesi, durum="cevrimdisi"):
        if not isinstance(cihaz_id, str) or len(cihaz_id.strip()) < 3:
            raise CihazDogrulamaHatasi("Cihaz kimliği en az 3 karakter olmalıdır.")
        if durum not in self.GECERLI_DURUMLAR:
            raise DurumGecisHatasi(f"Geçersiz başlangıç durumu: {durum}")
        self._cihaz_id = cihaz_id.strip()
        self._durum = durum
        self._kaldirma_nedeni = ""
        self._islem_gecmisi = []
        self.sahip_adi = sahip_adi
        self.model = model
        self.pil_seviyesi = pil_seviyesi
        GiyilebilirCihaz.olusturulan_sayisi += 1

    #cihaz kimligi salt okunur
    @property
    def cihaz_id(self):
        return self._cihaz_id

    #cihaz sahibinin adini dondurur
    @property
    def sahip_adi(self):
        return self._sahip_adi

    #sahip adini en az 2 karakter olacak sekilde dogrular
    @sahip_adi.setter
    def sahip_adi(self, yeni_ad):
        if not isinstance(yeni_ad, str) or len(yeni_ad.strip()) < 2:
            raise CihazDogrulamaHatasi("Sahip adı en az 2 karakter olmalıdır.")
        self._sahip_adi = yeni_ad.strip()

    #cihaz modelini dondurur
    @property
    def model(self):
        return self._model

    #model adini en az 2 karakter olacak sekilde dogrular
    @model.setter
    def model(self, yeni_model):
        if not isinstance(yeni_model, str) or len(yeni_model.strip()) < 2:
            raise CihazDogrulamaHatasi("Model adı en az 2 karakter olmalıdır.")
        self._model = yeni_model.strip()

    #guncek pil yuzdesini dondurur
    @property
    def pil_seviyesi(self):
        return self._pil_seviyesi

    #pil seviyesini 0-100 araliginda tam sayi olarak dogrular
    @pil_seviyesi.setter
    def pil_seviyesi(self, yeni_seviye):
        if type(yeni_seviye) is not int or not (self.MIN_PIL <= yeni_seviye <= self.MAX_PIL):
            raise CihazDogrulamaHatasi("Pil seviyesi 0 ile 100 arasında tam sayı olmalıdır.")
        self._pil_seviyesi = yeni_seviye

    #cihazin guncel durumunu dondurur
    @property
    def durum(self):
        return self._durum

    #alt sinifin cihaz turu adini donduren metot
    @property
    @abstractmethod
    def cihaz_turu(self):
        pass

    #alt sinifa gore tahmini kalan pil suresini saaat cin sinden hesaplar
    @abstractmethod
    def kalan_pil_saati(self):
        pass

    #izinli gecis tablosuna gore durum guncellemesi yapar
    @durum.setter
    def durum(self,yeni_durum):
        self.durum_degistir(yeni_durum)

    #kullanimdan kaldirilma nedenini salt okunur dondurur
    @property
    def kaldirma_nedeni(self):
        return self._kaldirma_nedeni

    #islem gecmisini disaridan bozulmawsin diye tuple dondurur
    @property
    def islem_gecmisi(self):
        return tuple(self._islem_gecmisi)

    #cihazin aktif ve olcum alabilecek durumda olup olmadigini kontrol eder
    def aktif_mi(self):
        return self._durum in ("eslesmis", "senkronize_ediliyor") and self._pil_seviyesi > 0

    #pil seviyesinin esik altinda olup olmadigini kontrol eder
    def pil_dusuk_mu(self, esik=VARSAYILAN_DUSUK_PIL_ESIGI):
        if not self.pil_gecerli_mi(esik):
            raise CihazDogrulamaHatasi("Pil esigi 0 ile 100 arasinda tam sayi olmalidir.")
        return self._pil_seviyesi <= esik

    #izinli gecis tablosuna gore cihaz durumunu degistirir
    def durum_degistir(self, yeni_durum):
        if not self.durum_gecerli_mi(yeni_durum):
            raise DurumGecisHatasi(f"Gecersiz cihaz durumu: {yeni_durum}")
        if yeni_durum == self._durum:
            return
        izinli = self.IZINLI_GECISLER.get(self._durum, ())
        if yeni_durum not in izinli:
            raise DurumGecisHatasi(f"'{self._durum}' durumundan '{yeni_durum}' durumuna gecilemez.")
        eski = self._durum
        self._durum = yeni_durum
        self._islem_gecmisi.append(f"Durum degisti: {eski} -> {yeni_durum}")

    #cihazi sarj eder ve 100 sinirini asmaz
    def sarj_et(self, miktar):
        if type(miktar) is not int or miktar <= 0:
            raise CihazDogrulamaHatasi("Sarj miktari pozitif tam sayi olmalidir.")
        if self._durum == "kullanim_disi":
            raise DurumGecisHatasi("Kullanim disi cihaz sarj edilemez.")
        self._pil_seviyesi = min(self.MAX_PIL, self._pil_seviyesi + miktar)
        self._islem_gecmisi.append(f"Cihaz sarj edildi (yeni pil: %{self._pil_seviyesi})")
        return self._pil_seviyesi

    #pil dusurur ve pil 0 olursa cihazi cevrimdisi yapar
    def pil_tuket(self, miktar):
        if type(miktar) is not int or miktar < 0:
            raise CihazDogrulamaHatasi("Tuketilen pil miktari negatif olmayan tam sayi olmalidir.")
        if self._durum == "kullanim_disi":
            raise DurumGecisHatasi("Kullanim disi cihaz pil tuketemez.")
        self._pil_seviyesi = max(self.MIN_PIL, self._pil_seviyesi - miktar)
        if self._pil_seviyesi == 0 and self._durum in ("eslesmis", "senkronize_ediliyor"):
            self._durum = "cevrimdisi"
            self._islem_gecmisi.append("Pil bittigi icin cihaz otomatik cevrimdisi oldu")
        return self._pil_seviyesi

    #cihazi kalici olarak kullanim disi birakir
    def kullanimdan_kaldir(self, neden=""):
        if not isinstance(neden, str):
            raise CihazDogrulamaHatasi("Kaldirma nedeni metin olmalidir.")
        self.durum_degistir("kullanim_disi")
        self._kaldirma_nedeni = neden.strip()
        self._islem_gecmisi.append(f"Kullanimdan kaldirildi: {self._kaldirma_nedeni or 'Belirtilmedi'}")

    #sirali ve benzersiz cihaz id uretir
    @classmethod
    def yeni_id_uret(cls, on_ek="CHZ"):
        if not isinstance(on_ek, str) or not on_ek.strip().isalnum():
            raise CihazDogrulamaHatasi("On ek yalnizca harf ve rakamlardan olusmalidir.")
        GiyilebilirCihaz._id_sayaci += 1
        return f"{on_ek.strip().upper()}-{GiyilebilirCihaz._id_sayaci:04d}"

    #sayaclari testler icin sifirlar
    @classmethod
    def sayaclari_sifirla(cls):
        GiyilebilirCihaz._id_sayaci = 0
        GiyilebilirCihaz.olusturulan_sayisi = 0

    #pil degerinin 0-100 arasi tam sayi oldugunu kontrol eder
    @staticmethod
    def pil_gecerli_mi(seviye):
        return type(seviye) is int and GiyilebilirCihaz.MIN_PIL <= seviye <= GiyilebilirCihaz.MAX_PIL

    #durum metninin gecerli olup olmadigini kontrol eder
    @staticmethod
    def durum_gecerli_mi(durum):
        return isinstance(durum, str) and durum in GiyilebilirCihaz.GECERLI_DURUMLAR

    #kullanici dostu kisa cihaz ozeti dondurur
    def __str__(self):
        return f"[{self.cihaz_turu.upper()}] {self._cihaz_id} | {self._sahip_adi} | Pil: %{self._pil_seviyesi} | {self._durum}"