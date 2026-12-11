from abc import ABC, abstractmethod
from datetime import datetime
 

#tüm hataların kalıtıldığı ana sınıf
class OlcumHatası(Exception):
    pass

#geçersiz değer tarih veya alan bilgisi alındığında konuşur
class OlcumDogrulamaHatasi(OlcumHatası, ValueError):
    pass

#uygunsuz bir ölçüm durumu denendiğinde konuşur
class OlcumDurumHatasi(OlcumHatası):
    pass

#ölçüm bulunamazsa veya aynı id tekrarlanırsa çalışır
class OlcumKayitHatasi(OlcumHatası):
    pass        
# uygunsuz cihazdan ölçüm olursa
class EslesmemisCihazHatasi(OlcumHatası):
    pass 

#tüm giyilebilir sağlık ölçümlerinin ortak temel soyut sınıfı
class SaglikOlcumu(ABC):
    GECERLI_DURUMLAR =("ham", "dogrulanmis","reddedilmis","arsivlenmis")
    IZINLI_GECİSLER = {
        "ham": ("dogrulanmis", "reddedilmis"),
        "dogrulanmis": ("arsivlenmis",),
        "reddedilmis": ("arsivlenmis",),
        "arsivlenmis": ()
    }
    olusturulan_sayisi=0
    _id_sayaci= 0
    # aralıkları doğrulayarak başlatır 
    def __init__(self,
                olcum_id,
                cihaz_id,
                deger,
                kayit_zamani,
                durum="ham",
                not_metni= "",

    ):
        self._olcum_id= self.kimlik_dogrula(olcum_id, "ölçüm kimliği")
        self._cihaz_id= self.kimlik_dogrula(cihaz_id, "cihaz kimliği")
        self._deger = 0.0
        self._kayit_zamani= datetime.now()
        self._durum = self._baslangic_durumu_dogrula(durum)
        self._not_metni= ""
        self._red_gerekcesi = ""
        self._arsiv_zamani = None

        self.deger = deger
        self.kayit_zamani = kayit_zamani
        self.not_metni= not_metni

        SaglikOlcumu.olusturulan_sayisi += 1

    # ölçüm id si salt okunur sadece property ile okunur
    @property
    def olcum_id(self):
        return self._olcum_id

    # cihaz id si okunur sadece property ile okunur
    @property
    def cihaz_id(self):
        return self._cihaz_id

    #ölçümün sayısal değeri okunur 
    @property
    def deger(self):
        return self._deger

    # ölçümün negatif olmadığını ve sonlu olduğunu doğrular 
    @deger.setter
    def deger(self,yeni_deger):
        sayisal = self.sayi_dogrula(yeni_deger)
        if sayisal < 0:
            raise OlcumDogrulamaHatasi("ölçüm değeri negatif olamaz")
        self._deger = sayisal

    # kayıt zamannı 
    @property
    def kayit_zamani(self):
        return self._kayit_zamani   

    #kayıt zamanını datetime nesnesine çevirir
    @kayit_zamani.setter
    def kayit_zamani(self, yeni_zaman):
        self._kayit_zamani= self.zaman_cozumle(yeni_zaman)
    
    @property
    def durum(self):
        return self._durum

    # durum geçiş kurallarını kontrol edilerek ölçüm durumu güncellenir
    @durum.setter
    def durum(self, yeni_durum):
        self.durum_degistir(yeni_durum)

    @property
    def not_metni(self):
        return self._not_metni

    # ölçüm notunu metin old doğrulayıp temizler 
    @not_metni.setter
    def not_metni(self, metin):
        if not isinstance(metin, str):
            raise OlcumDogrulamaHatasi("ölçüm notu metin olmalı")
        self._not_metni= metin.strip()

     # red gerekçesi salt okunur 
    @property 
    def red_gerekcesi (self):
        return self._red_gerekcesi

    # arşivlenme zamanı salt okunur
    @ property
    def arsiv_zamani(self):
        return self._arsiv_zamani

    #alt sınıfın ölçüm türünün adını döndüren soyut metot 
    @property
    @abstractmethod
    def olcum_turu(self):
        pass

    # alt sınıfın ölçüm birimini döndüren soyut metot 
    @property
    @abstractmethod
    def birim(self):
        pass

    # alt sınıfa özgü olan kuralları kontrol eden soyut metot 
    @abstractmethod
    def kurallara_uygun_mu(self):
        pass

    #alt sınıfa özgü skor özeti ve sınıflandırma üreten soyut metot
    @abstractmethod
    def degerlendir(self):
        pass    

    # ölçümün doğrulanıp doğrulanmadığını kontrol ediyor
    def dogrulanmis_mi(self):
        return self._durum == "dogrulanmis"

    # ölçümün arşiv durumunu kontrol ediyor 
    def arsivlenmis_mi(self):
        return self._durum == "arsivlenmis"

    # ölçümün takvim gününü date nesnesine çevirir
    def kayit_gunu(self):
        return self._kayit_zamani.date()

    # durum geçiş çıktısına göre ölçüm durumunu değiştirir
    def durum_degistir(self, yeni_durum):
        if not self.durum_gecerli_mi(yeni_durum):
            raise OlcumDurumHatasi(f"geçersiz ölçüm durumu: {yeni_durum}")
        if yeni_durum == self._durum:
            return 
        izinli = self.IZINLI_GECİSLER.get(self._durum, ())
        if yeni_durum not in izinli:
            raise OlcumDurumHatasi(f"{self._durum} durumundan {yeni_durum} durumuna geçilemez")
        self._durum = yeni_durum

    # ham ölçümü doğrulanmış duruma getirir
    def dogrula(self):
        self.durum_degistir("dogrulanmis")
        self._red_gerekcesi= ""

    # ham ölçümü sebebini de söyleyrek reddedilmiş hale getirir
    def reddet(self,gerekce):
        if not self.metin_gecerli_mi(gerekce):
            raise OlcumDogrulamaHatasi( "red sebebi boş olamaz")
        self.durum_degistir("reddedilmis")
        self._red_gerekcesi = gerekce.strip()


    # ölçümü arşivler
    def arsivle(self, zaman= None):
        self.durum_degistir("arsivlenmis")
        if zaman is not None:
            self._arsiv_zamani = zaman
        else:
            self._arsiv_zamani = datetime.now()

    # ölçümleri tanıtıyor
    def tanit(self) :
        yil = self._kayit_zamani.year
        ay= self._kayit_zamani.month
        gun = self._kayit_zamani.day
        saat = self._kayit_zamani.hour
        dakika= self._kayit_zamani.minute

        zaman_metni = f"{yil} - {ay} - {gun} -- {saat}:{dakika}"
        tur = self.olcum_turu.upper()
        deger_metni= str(self._deger)

        bilgi= f"{tur} {self._olcum_id} cihaz: {self._cihaz_id} - {deger_metni} {self.birim} {zaman_metni} {self._durum}"
        return bilgi       

    # JSON modeline çevirir özel sınıf nesnelerini dışarıya aktarmak vs. yapmak için önce json modeline çeviriyoruz

    def sozluge_cevir(self):
        if self._arsiv_zamani is not None:
            arsiv_metni = self._arsiv_zamani.isoformat()
        else:
            arsiv_metni = None

        return {
            "olcum_turu": self.olcum_turu,
            "olcum_id": self._olcum_id,
            "cihaz_id": self._cihaz_id,
            "deger": self._deger, 
            "birim": self.birim,
            "kayit_zamani": self._kayit_zamani.isoformat(),
            "durum": self._durum,
            "not_metni": self._not_metni,
            "red_gerekcesi": self._red_gerekcesi,
            "arsiv_zamani": arsiv_metni,
            
        }

    #kayıtlı red ve arsivi gösterir
    def _gecmis_durumu_yukle(self,veri):
        if isinstance(veri.get("red_gerekcesi"),str):
            self._red_gerekcesi = veri["red_gerekcesi"]
        arsiv_ham= veri.get("arsiv_zamani")
        if isinstance(arsiv_ham,str) and arsiv_ham:
            self._arsiv_zamani = datetime.fromisoformat(arsiv_ham)

    # sıralı ve benzersiz id oluşturur
    @classmethod
    def yeni_id_uret(cls, on_ek = "OLC"):
        if not cls.metin_gecerli_mi(on_ek) or not on_ek.strip().isalnum():
            raise OlcumDogrulamaHatasi("ön ek yalnızca harf ve rakamlardan oluşmalı")
        SaglikOlcumu._id_sayaci += 1 
        return f"{on_ek.strip().upper()} - {SaglikOlcumu._id_sayaci:04d}"

    #sayaçları test için sıfırlar
    @classmethod
    def sayaclari_sifirla(cls):
        SaglikOlcumu._id_sayaci = 0
        SaglikOlcumu.olusturulan_sayisi = 0

    # izin verilen geçişleri döndürür
    @classmethod
    def izinli_gecisler(cls,durum):
        if not cls.durum_gecerli_mi(durum):
            raise OlcumDurumHatasi(f"geçersiz ölçüm durumu: {durum}")
        return cls.IZINLI_GECİSLER[durum]

    # metinler boş olup olmadığını kontrol ediyor
    @staticmethod
    def metin_gecerli_mi(metin):
        return isinstance(metin,str) and bool(metin.strip())

    # değerin bool olmayan int ya da float old doğruar
    @staticmethod
    def sayi_dogrula(ham_deger):
        if isinstance(ham_deger,bool) or not isinstance(ham_deger,(int,float)):
            raise OlcumDogrulamaHatasi("değer int veya float olmalı")
        sayisal = float(ham_deger)
        if not (-1000000 < sayisal < 1000000):
            raise OlcumDogrulamaHatasi("geçersiz ya da sınır dışı ölçüm ")
        return sayisal

    # datetime nesnesine çevircez metni
    @staticmethod
    def zaman_cozumle(zaman):
        if type(zaman) == datetime:
            return zaman 
         
        if type(zaman) == str :
            return datetime.fromisoformat(zaman)
        raise OlcumDogrulamaHatasi("geçersiz zaman yazımı")

    # duruma geçerli şeyler girilip girilmediğini kontrol ediyor
    @staticmethod
    def durum_gecerli_mi(durum):
        if durum in SaglikOlcumu.GECERLI_DURUMLAR:
            return True
        return False

    # sayının alt üst içinde old kontrol ediyor
    @staticmethod
    def aralikta_mi(deger,alt,ust):
        return alt <= deger <=ust

    # 135 dk yı 2 saat 15dk yapıyoruz
    @staticmethod 
    def sure_metni(dakika):
        saat= int(dakika) // 60
        kalan = int(dakika)% 60
        return f"{saat} saat {kalan}dk"

    # id geçerliliğini kontrol ediyoryz
    @ staticmethod 
    def kimlik_dogrula(kimlik,etiket):
        if type(kimlik) != str or kimlik.strip()== "":
            raise OlcumDogrulamaHatasi("etiket boş olamaz")
        temiz = kimlik.strip()
        if len(temiz) < 3 or len(temiz) > 25:
            raise OlcumDogrulamaHatasi("etiket belli aralıkta değil")
        return temiz

    # başlangıç durumu doğrulsma
    @staticmethod 
    def _baslangic_durumu_dogrula(durum):
        if not SaglikOlcumu.durum_gecerli_mi(durum):
            raise OlcumDogrulamaHatasi(f"geçersiz başlangıç durumu ")
        return durum
    # özel(dunder) metotlar ölçüm metni verir
    
    def __str__(self):
        return self.tanit()

    # ölçümleri kayıt zamanına göre kıyaslıyor 
    def __lt__(self, diger):
        if not isinstance(diger,SaglikOlcumu):
            return NotImplemented
        return self._kayit_zamani < diger._kayit_zamani

     



        