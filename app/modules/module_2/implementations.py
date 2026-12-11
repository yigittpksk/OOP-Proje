from datetime import datetime 
from app.modules.module_2.base import (EslesmemisCihazHatasi, OlcumDogrulamaHatasi,
    OlcumKayitHatasi, SaglikOlcumu,)
from app.modules.module_2.repository import OlcumDeposu

# noktalı virgülle ayırıp temel alanları döndürüyoruz
def _metin_parcala(satir, deger_adi):
    if not SaglikOlcumu.metin_gecerli_mi(satir):
        raise OlcumDogrulamaHatasi("ölçüm metni boş olamaz")

    ham_parcalar = satir.split(";")
    parcalar = []
    for parca in ham_parcalar:
        parcalar.append(parca.strip())
    #id,cihaz_id,deger,zaman
    if len(parcalar) <4 :
        raise OlcumDogrulamaHatasi("metin id, cihaz_id , deger, zaman şeklinde olmalı")
    try:
        deger= float(parcalar[2])
    except ValueError:
        raise OlcumDogrulamaHatasi(f"{deger_adi} sayısal bir değer olmalı")

    ek_bilgi = ""
    if len(parcalar) >= 5 and parcalar[4] != "":
        ek_bilgi = parcalar[4]

    return parcalar[0], parcalar[1] , deger , parcalar[3] , ek_bilgi
# günlük adım ölçümü alt sınıfı
class AdimOlcumu(SaglikOlcumu):
    AZAMI_ADIM = 150000
    MIN_ADIM_CM = 30.0
    MAX_ADIM_CM = 130.0
    MAX_TEMPO = 260
  
    def __init__(self, olcum_id ,cihaz_id , deger , kayit_zamani,adim_hedefi=10000,adim_uzunlugu_cm=72.0,tempo=105,durum="ham",not_metni=""):
        super().__init__(olcum_id,cihaz_id,deger,kayit_zamani,durum=durum, not_metni=not_metni)
        self.adim_hedefi = adim_hedefi 
        self.adim_uzunlugu_cm = adim_uzunlugu_cm
        self.tempo =  tempo
     
     # ölçüm türünü adim olarak döndürür
    @property
    def olcum_turu(self):
        return "adim"
     
     # ölçüm birimini adım olarak döndürür
    @property
    def birim(self):
        return "adım"
     # günlük adım hedefini döndürür
    @property
    def adim_hedefi(self):
        return self._adim_hedefi 
    @adim_hedefi.setter 
    def adim_hedefi(self, yeni_hedef):
        if type(yeni_hedef) is not int or yeni_hedef <= 0:
            raise OlcumDogrulamaHatasi("adım hedefi pozitif tam sayı olmalıdır")
        self._adim_hedefi = yeni_hedef

      # adım uzunluğunu cm olarak döndürür
    @property
    def adim_uzunlugu_cm(self):
        return self._adim_uzunlugu_cm
    @adim_uzunlugu_cm.setter
    def adim_uzunlugu_cm(self , yeni_uzunluk):
        sayisal = self.sayi_dogrula(yeni_uzunluk)
        if not self.aralikta_mi(sayisal, self.MIN_ADIM_CM , self.MAX_ADIM_CM):
            raise OlcumDogrulamaHatasi("adım uzunluğu 30-130 arasında olamlı")
        self._adim_uzunlugu_cm = sayisal

    # dakikadaki adım temposunu döndürür
    @property
    def tempo(self):
        return self._tempo
    @tempo.setter
    def tempo(self , yeni_tempo):
        if type(yeni_tempo) is not int or yeni_tempo <0 or yeni_tempo > self.MAX_TEMPO:
            raise OlcumDogrulamaHatasi("adım temposu 0-260 arasında olmalı")
        self._tempo = yeni_tempo
    # sınır kontrolü yapar
    def kurallara_uygun_mu(self):
        if self.deger > self.AZAMI_ADIM:
            return False , "adım sayısı azami sınırı aşıyor "
        if self.deger > 0 and self._tempo == 0 :
            return False , "tempo değeri 0 olamaz "
        if not self.deger.is_integer():
            return False, "adım sayısı tam sayı olmalıdır"
        return True , "adım ölçümü kurallara uygun"
    # adım ölçümü için düzeyi ve skoru üretir
    def degerlendir(self):
        yuzde = self.hedef_yuzdesi()

        if yuzde >= 100.0:
            duzey = "cok_aktif"
        elif yuzde >= 70.0:
            duzey = "aktif"
        elif yuzde >= 35.0:
            duzey = "orta_aktif"
        else:
            duzey = "hareketsiz"

        skor = min(100.0, yuzde)
        skor = round(skor,2)
        olagan_disi= self.deger < 500 or self.deger > 50000

        return {
            "olcum_id": self.olcum_id,
            "olcum_turu": self.olcum_turu,
            "skor": skor ,
            "sinif": duzey,
            "hedef_yuzdesi": yuzde,
            "mesafe_km":  self.mesafe_km(),
            "kalori_kcal": self.kalori_tahmini(),
            "olagan_disi": olagan_disi,

        }
    
     #adım sayısından tahmini mesafeyi km olarak hesaplar
    def mesafe_km(self):
        toplam_cm = self.deger * self._adim_uzunlugu_cm 
        kilometre = toplam_cm / 100000.0
        return round(kilometre,2)
       # adım ve tempoya göre tahmini kaloriyi hesaplar
    def kalori_tahmini(self):
        carpan = 1.0 + (self._tempo / 250.0) * 0.25
        kalori = self.deger * 0.04 * carpan 
        return round(kalori,1)

    # günlük hedefine ulaşma yüzdesini hesaplar
    def hedef_yuzdesi(self):
        oran = (self.deger / self._adim_hedefi) * 100.0
        return round(oran,2)
    
    # adım ölçümlerini  sözlüğe çevirir
    def sozluge_cevir(self):
        veri = super().sozluge_cevir()

        veri["adim_hedefi"] = self._adim_hedefi
        veri["adim_uzunlugu_cm"] = self._adim_uzunlugu_cm
        veri["tempo"] = self._tempo
        return veri 
     
     #  metinden adimölcumu nesnesi üretir
    @classmethod 
    def metinden(cls,satir):
        olcum_id , cihaz_id , deger , zaman , ek = _metin_parcala(satir,"adım değeri")
        if ek != "":
            try :
                hedef = int(ek)
            except ValueError:
                raise OlcumDogrulamaHatasi("adım hedefi tam sayı olmalı")
        else:
            hedef = 10000
        return cls(olcum_id , cihaz_id , deger , zaman , adim_hedefi= hedef)

     # sözlükten adımölçümü nesnesi oluşturur
    @classmethod
    def sozlukten(cls,veri):
        olcum = cls(
            veri["olcum_id"],
            veri["cihaz_id"],
            veri["deger"],
            veri["kayit_zamani"],
            adim_hedefi= veri.get("adim_hedefi", 10000 ),
            adim_uzunlugu_cm = veri.get("adim_uzunlugu_cm", 72.0),
            tempo = veri.get("tempo",105),
            durum = veri.get("durum","ham"),
            not_metni= veri.get("not_metni", "")
        )
        olcum._gecmis_durumu_yukle(veri)
        return olcum

# kalp atım hızı ölçümlerinin alt sınıfı
class NabizOlcumu(SaglikOlcumu):
    MIN_NABIZ = 30.0
    MAX_NABIZ = 220.0
    MIN_GUVEN = 0.50
    AKTIVITE_TURLERI = ("dinlenme", "yuruyus", "kosu", "toparlanma", "uyku")

    def __init__(self, olcum_id, cihaz_id, deger, kayit_zamani, dinlenme_nabzi=65, aktivite_turu="dinlenme", guven_skoru=0.95, durum="ham", not_metni=""):
        super().__init__(olcum_id, cihaz_id, deger, kayit_zamani, durum=durum, not_metni=not_metni)
        self.dinlenme_nabzi = dinlenme_nabzi
        self.aktivite_turu = aktivite_turu
        self.guven_skoru = guven_skoru

      # ölçüm türünü nabiz olarak döndürür
    @property
    def olcum_turu(self):
        return "nabiz"

    # ölçüm birimini atım/dk olarak döndürür
    @property
    def birim(self):
        return "atım/dk"

    # dinlenme nabzını döndürür
    @property
    def dinlenme_nabzi(self):
        return self._dinlenme_nabzi
    @dinlenme_nabzi.setter
    def dinlenme_nabzi(self, deger):
        if type(deger) is not int or deger < 35 or deger > 120:
            raise OlcumDogrulamaHatasi("dinlenme nabzı 35-120 arasında  olmalı")
        self._dinlenme_nabzi = deger

     # aktivite türünü döndürür
    @property
    def aktivite_turu(self):
        return self._aktivite_turu
    @aktivite_turu.setter
    def aktivite_turu(self, yeni_tur):
        if not self.metin_gecerli_mi(yeni_tur):
            raise OlcumDogrulamaHatasi("aktivite türü boş olamaz")
        temiz_tur = yeni_tur.strip().lower()
        if temiz_tur not in self.AKTIVITE_TURLERI:
            raise OlcumDogrulamaHatasi("geçersiz aktivite türü")
        self._aktivite_turu = temiz_tur

   # sensörün güven skorunu döndürür 
    @property
    def guven_skoru(self):
        return self._guven_skoru
    @guven_skoru.setter
    def guven_skoru(self, yeni_skor):
        sayisal = self.sayi_dogrula(yeni_skor)
        if not self.aralikta_mi(sayisal, 0.0, 1.0):
            raise OlcumDogrulamaHatasi("güven skoru 0.0 - 1.0 arasında olamlı")
        self._guven_skoru = sayisal

      # nabız değerini ve sensör güvenini kontrol eder
    def kurallara_uygun_mu(self):
        if not self.aralikta_mi(self.deger, self.MIN_NABIZ, self.MAX_NABIZ):
            return False, "Nabız değeri aralığın dışında "
        if self._guven_skoru < self.MIN_GUVEN:
            return False, "sensörün güvenlik skoru yetersiz"
        return True, "nabız ölçümü kurallara uygun"

    def degerlendir(self):
        if self.deger < 60:
            bolge ="dusuk_dinlenme"
        elif self.deger< 100:
            bolge = "dinlenme"
        elif self.deger <140:
            bolge ="orta"
        else:
            bolge = "yuksek"

        fark= abs(self.deger - self._dinlenme_nabzi)
        skor =100.0 - (fark * 0.5)
        if skor < 0.0:
            skor= 0.0
        skor = round(skor, 2)

        olagan_disi= False
        if self._aktivite_turu == "dinlenme" and self.deger > 110:
            olagan_disi =True
        if self.deger >=185:
            olagan_disi = True

        return {
            "olcum_id": self.olcum_id,
            "olcum_turu": self.olcum_turu,
            "skor": skor,
            "sinif": bolge,
            "olagan_disi": olagan_disi,
        }    
# uyku süresi ve evresi ölçümlerini temsil eden alt sınıf
class UykuOlcumu(SaglikOlcumu):
    UYKU_EVRELERI = ("hafif", "derin","rem", "uyanik")
    MIN_DAKIKA = 1.0
    MAX_DAKIKA = 1440.0

    def __init__(self, olcum_id,cihaz_id, deger, kayit_zamani,uyku_evresi="derin", uyanma_sayisi=0, verimlilik=88.0, durum="ham", not_metni=""):
        super().__init__(olcum_id,cihaz_id,deger, kayit_zamani, durum=durum,not_metni=not_metni)
        self.uyku_evresi = uyku_evresi
        self.uyanma_sayisi = uyanma_sayisi
        self.verimlilik = verimlilik

     # ölçüm türünü uyku olarak döndürür
    @property
    def olcum_turu(self):
        return "uyku"
    # ölçüm birimini dk olarak döndürür
    @property
    def birim(self):
        return "dk"
     # uyku evresini döndürür
    @property
    def uyku_evresi(self):
        return self._uyku_evresi
    @uyku_evresi.setter
    def uyku_evresi(self, yeni_evre):
        if not self.metin_gecerli_mi(yeni_evre):
            raise OlcumDogrulamaHatasi("uyku evresi boş olamaz")
        temiz_evre = yeni_evre.strip().lower()
        if temiz_evre not in self.UYKU_EVRELERI:
            raise OlcumDogrulamaHatasi("geçersiz uyku evresi")
        self._uyku_evresi = temiz_evre

    # uyanma sayısını döndürür
    @property
    def uyanma_sayisi(self):
        return self._uyanma_sayisi
    @uyanma_sayisi.setter
    def uyanma_sayisi(self, adet):
        if type(adet) is not int or adet <0:
            raise OlcumDogrulamaHatasi("uyanma sayısı pozitif ve int olmalı")
        self._uyanma_sayisi = adet

      # uyku verimliliğini döndürür
    @property
    def verimlilik(self):
        return self._verimlilik
    @verimlilik.setter
    def verimlilik(self, yuzde):
        sayisal = self.sayi_dogrula(yuzde)
        if not self.aralikta_mi(sayisal,0.0,100.0):
            raise OlcumDogrulamaHatasi("uyku verimliliği 0-100 arasında olmalı")
        self._verimlilik = sayisal

     # uyku süresinin mın- max  aralığında olduğunu kontrol eder
    def kurallara_uygun_mu(self):
        if not self.aralikta_mi(self.deger, self.MIN_DAKIKA, self.MAX_DAKIKA):
            return False, "uyku süresi 1-1440 arasında olmalı"
        return True, "uyku ölçümü kurallara uygun"
    # uyku kalite sınıfını ve skorunu hesaplar
    def degerlendir(self):
        skor = self._verimlilik - (self._uyanma_sayisi * 5.0)
        if skor< 0.0:
            skor = 0.0
        skor =round(skor, 2)

        if skor >= 80.0:
            kalite = "iyi"
        elif skor>= 60.0:
            kalite = "orta"
        else:
            kalite = "dusuk"

        olagan_disi =False
        if self.deger< 180:
            olagan_disi = True

        return {
            "olcum_id": self.olcum_id,
            "olcum_turu": self.olcum_turu,
            "skor": skor,
            "sinif": kalite,
            "olagan_disi": olagan_disi,
        }
# yüksek hassasiyetli ölçümlerde güven skorunu 0.80 yapıyor
class YuksekHassasiyetMixin:
    #  0.80 güven skoru kontrolü yapar
    def kurallara_uygun_mu(self):
        uygun , mesaj = super().kurallara_uygun_mu()
        if not uygun:
            return False, mesaj
        if self.guven_skoru < 0.80:
            return False, "güven skoru en az 0.80 olmalı"
        return True, mesaj
# mixinli  detaylı nabız ölçümü sınıfı
class DetayliNabizOlcumu(YuksekHassasiyetMixin , NabizOlcumu):
    pass

class OlcumServisi:
    def __init__(self, depo=None , eslesmis_cihazlar = None):
        if depo is not None:
            self._depo = depo
        else:
            self._depo = OlcumDeposu()
        self._eslesmis_cihazlar = eslesmis_cihazlar
    
    # ölçüm deposunu döndürür
    @property
    def depo(self):
        return self._depo
      # ölçümü cihaz kontrolü yaparak depoya kaydeder
    def olcum_kaydet(self, olcum):
        if not isinstance(olcum, SaglikOlcumu):
            raise OlcumDogrulamaHatasi("sadece SaglikOlcumu kaydedilebilir")
        if self._eslesmis_cihazlar is not None:
            if olcum.cihaz_id not in self._eslesmis_cihazlar:
                raise EslesmemisCihazHatasi("cihaz eşleşmiş değil")
        self._depo.ekle(olcum)
        return olcum
    # ölçümü doğrular veya reddeder
    def olcumu_dogrula_veya_reddet(self, olcum_id):
        olcum = self._depo.kimlikle_bul(olcum_id)
        if olcum is None:
            raise OlcumKayitHatasi("ölçüm bulunamadı")
        uygun_mu , gerekce = olcum.kurallara_uygun_mu()
        if uygun_mu:
            olcum.dogrula()
        else:
            olcum.reddet(gerekce)
        self._depo.guncelle(olcum)
        return {"olcum_id": olcum.olcum_id , "durum": olcum.durum, "gerekce": gerekce,}
     
     # listedeki ölçümleri  kaydedip doğrular
    def toplu_kaydet_ve_dogrula(self, olcumler):
        dogrulananlar = []
        reddedilenler = []
        for olcum in olcumler:
            self.olcum_kaydet(olcum)
            sonuc = self.olcumu_dogrula_veya_reddet(olcum.olcum_id)
            if sonuc["durum"] == "dogrulanmis":
                dogrulananlar.append(olcum.olcum_id)
            else:
                reddedilenler.append(sonuc)
        return {"dogrulananlar": dogrulananlar , "reddedilenler": reddedilenler,}
     # id değerine göre ölçümü arşivler
    def olcum_arsivle(self, olcum_id):
        olcum = self._depo.kimlikle_bul(olcum_id)
        if olcum is None:
            raise OlcumKayitHatasi("ölçüm bulunamadı")
        olcum.arsivle()
        self._depo.guncelle(olcum)
        return olcum
    # verilen tarihten eski doğrulanmış ve reddedilmiş kayıtları arşivler
    def eski_olcumleri_arsivle(self, kesim_zamani):
        if not isinstance(kesim_zamani , datetime):
            raise OlcumDogrulamaHatasi("kesim zamanı datetime olmalı")
        arsivlenenler = []
        tum_kayitlar = self._depo.tumunu_getir()
        for olcum in tum_kayitlar:
            if olcum.durum == "dogrulanmis" or olcum.durum == "reddedilmis":
                if olcum.kayit_zamani < kesim_zamani:
                    olcum.arsivle()
                    self._depo.guncelle(olcum)
                    arsivlenenler.append(olcum.olcum_id)
        return arsivlenenler
    #  günün  ölçümlerinden günlük özet üretir
    def gunluk_ozet(self, cihaz_id, hedef_tarih):
        kayitlar = self._depo.cihaz_ve_gune_gore_filtrele(cihaz_id, hedef_tarih)
        skorlar = []
        satirlar = []
        for olcum in kayitlar:
            if olcum.dogrulanmis_mi():
                sonuc = olcum.degerlendir()
                skorlar.append(sonuc["skor"])
                satirlar.append(olcum.tanit())

        if len(skorlar) > 0:
            genel_skor = self.ortalama_hesapla(skorlar)
        else:
            genel_skor = 0.0
        return {
            "tarih": str(hedef_tarih),
            "dogrulanan_sayisi": len(satirlar),
            "genel_skor": genel_skor,
            "satirlar": satirlar,
        }
    # cihazın olağan dışı olarak işaretlenen ölçümlerini bulur
    def olagan_disi_olcumler(self , cihaz_id):
        uyarilar = []
        kayitlar = self._depo.cihaza_gore_filtrele(cihaz_id)
        for olcum in kayitlar:
            if olcum.dogrulanmis_mi():
                sonuc = olcum.degerlendir()
                if sonuc["olagan_disi"]:
                    uyarilar.append({
                        "olcum_id": olcum.olcum_id,
                        "deger": olcum.deger,
                        "birim": olcum.birim,
                        "sinif": sonuc["sinif"],
                    })
        return uyarilar
     # son 7 gündeki ölçümün ortalamasını hesaplar
    def haftalik_ortalama(self , cihaz_id , olcum_turu, bitis_tarihi):
        kayitlar = self._depo.cihaza_gore_filtrele(cihaz_id)
        degerler = []
        for olcum in kayitlar:
            gun_farki = (bitis_tarihi - olcum.kayit_gunu()).days 
            if gun_farki >= 0 and gun_farki< 7:
                if olcum.olcum_turu == olcum_turu and olcum.dogrulanmis_mi():
                    degerler.append(olcum.deger)

        if len(degerler) > 0:
            ortalama = self.ortalama_hesapla(degerler)
        else:
            ortalama = 0.0
        return {"baslangic": "son 7 gun", "bitis": str(bitis_tarihi), "ortalama": ortalama,}
    # başlangıç ve bitiş zamanı arasındaki ölçümleri listeler
    def tarih_araligi_listele(self , baslangic , bitis):
        return self._depo.tarih_araligina_gore_filtrele(baslangic , bitis)

    def durum_dagilimi(self, cihaz_id):
        kayitlar = self._depo.cihaza_gore_filtrele(cihaz_id)
        dagilim = {"ham": 0 , "dogrulanmis": 0 , "reddedilmis": 0 , "arsivlenmis": 0 }
        for olcum in kayitlar:
            dagilim[olcum.durum] += 1
        return dagilim
     # sayı listesinin aritmetik ortalamasını hesaplar
    @staticmethod
    def ortalama_hesapla(degerler):
        if len(degerler) == 0:
            raise OlcumDogrulamaHatasi("liste boş olamaz")
        toplam = 0.0
        for sayi in degerler:
            toplam += sayi
        sonuc = toplam / len(degerler)
        return round(sonuc , 2 )