from datetime import date, datetime

from app.modules.module_2.base import(
    OlcumDogrulamaHatasi,
    OlcumKayitHatasi,
    SaglikOlcumu,
)
# sağlık ölçümlerini listede saklayan sınıf
class OlcumDeposu:

    def __init__(self):
        self._kayitlar= []
     # id değerine göre ölçümü listede arar
    def kimlikle_bul(self,olcum_id):
        for olcum in self._kayitlar:
            if olcum.olcum_id == olcum_id:
                return olcum
        return None
    # yeni ölçümü depoya ekler
    def ekle(self, olcum):
        if not isinstance(olcum , SaglikOlcumu):
            raise OlcumDogrulamaHatasi("sadece SaglikOlcumu nesnesi eklenebilir")
        mevcut = self.kimlikle_bul(olcum.olcum_id)
        if mevcut is not None:
            raise OlcumKayitHatasi("bu ölçüm kimliği zaten kayıtlı")
        self._kayitlar.append(olcum)
        return olcum
     # depodaki mevcut ölçüm kaydını günceller
    def guncelle(self, olcum):
        if not isinstance(olcum , SaglikOlcumu):
            raise OlcumDogrulamaHatasi("güncellenecek nesne SaglikOlcumu")
        eski_kayit = self.kimlikle_bul(olcum.olcum_id)
        if eski_kayit is None:
            raise OlcumKayitHatasi("güncellenecek ölçüm yok")
        self._kayitlar.remove(eski_kayit)
        self._kayitlar.append(olcum)
        return olcum
    
    # id değerine sahip ölçümü siler
    def sil(self,olcum_id):
        olcum = self.kimlikle_bul(olcum_id)
        if olcum is None:
            raise OlcumKayitHatasi("silinecek ölçüm bulunamadı")
        self._kayitlar.remove(olcum)
        return olcum
     # depodaki tüm ölçümleri zamana göre sıralar
    def tumunu_getir(self):
        sonuclar = []
        for olcum in self._kayitlar:
            sonuclar.append(olcum)
        sonuclar.sort()
        return sonuclar
    
    # seçilen cihaza ait ölçümleri filtreler
    def cihaza_gore_filtrele(self, cihaz_id):
        if not SaglikOlcumu.metin_gecerli_mi(cihaz_id):
            raise OlcumDogrulamaHatasi("cihaz kimliği boş olamaz")
        temiz_id = cihaz_id.strip()
        sonuclar = []
        for olcum in self._kayitlar:
            if olcum.cihaz_id == temiz_id:
                sonuclar.append(olcum)
        sonuclar.sort()
        return sonuclar
# cihaza ve güne göre ölçümleri filtreler
    def cihaz_ve_gune_gore_filtrele(self, cihaz_id, hedef_gun):
        if isinstance(hedef_gun, datetime):
            hedef_gun = hedef_gun.date()
        if not isinstance(hedef_gun , date):
            raise OlcumDogrulamaHatasi("hedef gün date nesnesi olmalı")
        cihaz_olcumleri = self.cihaza_gore_filtrele(cihaz_id)
        sonuclar = []
        for olcum in cihaz_olcumleri:
            if olcum.kayit_gunu() == hedef_gun:
                sonuclar.append(olcum)
        return sonuclar
    # iki tarih arasındaki ölçümleri filtreler
    def tarih_araligina_gore_filtrele(self , baslangic, bitis):
        if not isinstance(baslangic, datetime) or not isinstance(bitis,datetime):
            raise OlcumDogrulamaHatasi("başlangıç ve bitiş datetime olmalı")
        if baslangic > bitis:
            raise OlcumDogrulamaHatasi("başlangıç bitişten büyük olamaz ")
        sonuclar = []
        for olcum in self._kayitlar:
            if olcum.kayit_zamani >= baslangic and olcum.kayit_zamani<= bitis:
                sonuclar.append(olcum)
        sonuclar.sort()
        return sonuclar
    # ölçümü duruma göre filtreler 
    def duruma_gore_filtrele(self, durum):
        if not SaglikOlcumu.durum_gecerli_mi(durum):
            raise OlcumDogrulamaHatasi("geçersiz ölçüm durumu")
        sonuclar = []
        for olcum in self._kayitlar:
            if olcum.durum == durum:
                sonuclar.append(olcum)
        sonuclar.sort()
        return sonuclar
   
    # depodaki toplam kayıt sayısını verir
    def __len__(self):
        return len(self._kayitlar)

