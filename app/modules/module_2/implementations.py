from app.modules.module_2.base import OlcumDogrulamaHatasi , SaglikOlcumu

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

    @property
    def olcum_turu(self):
        return "adim"

    @property
    def birim(self):
        return "adım"

    @property
    def adim_hedefi(self):
        return self._adim_hedefi 
    @adim_hedefi.setter 
    def adim_hedefi(self, yeni_hedef):
        if type(yeni_hedef) is not int or yeni_hedef <= 0:
            raise OlcumDogrulamaHatasi("adım hedefi pozitif tam sayı olmalıdır")
        self._adim_hedefi = yeni_hedef

    @property
    def adim_uzunlugu_cm(self):
        return self._adim_uzunlugu_cm
    @adim_uzunlugu_cm.setter
    def adim_uzunlugu_cm(self , yeni_uzunluk):
        sayisal = self.sayi_dogrula(yeni_uzunluk)
        if not self.aralikta_mi(sayisal, self.MIN_ADIM_CM , self.MAX_ADIM_CM):
            raise OlcumDogrulamaHatasi("adım uzunluğu 30-130 arasında olamlı")
        self._adim_uzunlugu_cm = sayisal

    @property
    def tempo(self):
        return self._tempo
    @tempo.setter
    def tempo(self , yeni_tempo):
        if type(yeni_tempo) is not int or yeni_tempo <0 or yeni_tempo > self.MAX_TEMPO:
            raise OlcumDogrulamaHatasi("adım temposu 0-260 arasında olmalı")
        self._tempo = yeni_tempo

    def kurallara_uygun_mu(self):
        if self.deger > self.AZAMI_ADIM:
            return False , "adım sayısı azami sınırı aşıyor "
        if self.deger > 0 and self._tempo == 0 :
            return False , "tempo değeri 0 olamaz "
        if not self.deger.is_integer():
            return False, "adım sayısı tam sayı olmalıdır"
        return True , "adım ölçümü kurallara uygun"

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
    def mesafe_km(self):
        toplam_cm = self.deger * self._adim_uzunlugu_cm 
        kilometre = toplam_cm / 100000.0
        return round(kilometre,2)

    def kalori_tahmini(self):
        carpan = 1.0 + (self._tempo / 250.0) * 0.25
        kalori = self.deger * 0.04 * carpan 
        return round(kalori,1)

    def hedef_yuzdesi(self):
        oran = (self.deger / self._adim_hedefi) * 100.0
        return round(oran,2)

    def sozluge_cevir(self):
        veri = super().sozluge_cevir()

        veri["adim_hedefi"] = self._adim_hedefi
        veri["adim_uzunlugu_cm"] = self._adim_uzunlugu_cm
        veri["tempo"] = self._tempo
        return veri 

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
