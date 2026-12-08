from .base import CihazDogrulamaHatasi, CihazKayitHatasi, GiyilebilirCihaz


#cihazlari bellek ici sozlukte saklayan,arayan ve listeleyen depo sinifi
class CihazDeposu:
    #bos cihaz sozlugunu baslatir
    def __init__(self):
        self._cihazlar = {}

    #yeni bir cihazi kimligine gore depoya ekler
    def ekle(self, cihaz):
        if not isinstance(cihaz, GiyilebilirCihaz):
            raise CihazDogrulamaHatasi("Depoya yalnizca giyilebilir cihazlar eklenebilir.")
        if cihaz.cihaz_id in self._cihazlar:
            raise CihazKayitHatasi(f"bu cihaz kimligi zaten kayitli: {cihaz.cihaz_id}")
        self._cihazlar[cihaz.cihaz_id] = cihaz
        return cihaz

    #kimligi verilen cihazi dondurur,yoksaq hata firlatir
    def getir(self,cihaz_id):
        if cihaz_id not in self._cihazlar:
            raise CihazKayitHatasi(f"Cihaz bulunamadi: {cihaz_id}")
        return self._cihazlar[cihaz_id]
    
    #kimligi verilen cihazi dondurur yoksa None verir
    def bul(self, cihaz_id):
        return self._cihazlar.get(cihaz_id)

    #depoda kayitli bir cihazi gunceller
    def guncelle(self, cihaz):
        if not isinstance(cihaz, GiyilebilirCihaz):
            raise CihazDogrulamaHatasi("Guncelleme icin GiyilebilirCihaz nesnesi gereklidir.")
        if cihaz.cihaz_id not in self._cihazlar:
            raise CihazKayitHatasi(f"Guncellenecek cihaz bulunamadi: {cihaz.cihaz_id}")
        self._cihazlar[cihaz.cihaz_id] = cihaz
        return cihaz

    #kimligi verilen cihazi depodan siler ve silinen cihazi dondurur
    def sil(self, cihaz_id):
        if cihaz_id not in self._cihazlar:
            raise CihazKayitHatasi(f"Silinecek cihaz bulunamadi: {cihaz_id}")
        return self._cihazlar.pop(cihaz_id)

    #cihazin depoda kayitli olup olmadigini dondurur
    def mevcut_mu(self, cihaz_id):
        return cihaz_id in self._cihazlar

    #depodaki toplam cihaz sayisini dondurur
    def sayisi(self):
        return len(self._cihazlar)

    #depodaki tum cihazlari liste olarak dondurur
    def hepsini_listele(self):
        return list(self._cihazlar.values())

    #belirli bir kullaniciya ait cihazlari listeler
    def sahibe_gore_listele(self, sahip_adi):
        sonuc = []
        aranan = sahip_adi.strip().lower()
        for cihaz in self._cihazlar.values():
            if cihaz.sahip_adi.lower() == aranan:
                sonuc.append(cihaz)
        return sonuc

    #belirli bir durumdaki cihazlari listeler
    def duruma_gore_listele(self, durum):
        sonuc = []
        for cihaz in self._cihazlar.values():
            if cihaz.durum == durum:
                sonuc.append(cihaz)
        return sonuc

    #belirli bir turdeki cihazlari listeler
    def ture_gore_listele(self, cihaz_turu):
        sonuc = []
        for cihaz in self._cihazlar.values():
            if cihaz.cihaz_turu == cihaz_turu:
                sonuc.append(cihaz)
        return sonuc

    #pil seviyesi esik degerinde veya altinda olan cihazlari listeler
    def dusuk_pilli_cihazlar(self, esik=20):
        sonuc = []
        for cihaz in self._cihazlar.values():
            if cihaz.pil_dusuk_mu(esik):
                sonuc.append(cihaz)
        return sonuc

    #olcum alabilecek aktif cihazlari listeler
    def aktif_cihazlar(self):
        sonuc = []
        for cihaz in self._cihazlar.values():
            if cihaz.aktif_mi():
                sonuc.append(cihaz)
        return sonuc

    #depodaki tum kayitlari temizler
    def temizle(self):
        self._cihazlar.clear()