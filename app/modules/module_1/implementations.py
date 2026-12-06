from.base import CihazDogrulamaHatasi, GiyilebilirCihaz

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