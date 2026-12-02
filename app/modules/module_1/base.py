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

    # cihazin temel alanlarini dogrulayan fonksiyon
    def __init__(self, cihaz_id, sahip_adi, model, pil_seviyesi, durum="cevrimdisi"):
        if not isinstance(cihaz_id, str) or len(cihaz_id.strip()) < 3:
            raise CihazDogrulamaHatasi("Cihaz kimliği en az 3 karakter olmalıdır.")
        if durum not in self.GECERLI_DURUMLAR:
            raise DurumGecisHatasi(f"Geçersiz başlangıç durumu: {durum}")
        self._cihaz_id = cihaz_id.strip()
        self._durum = durum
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