# GİYİLEBİLİR SAĞLIK TAKİP SİSTEMİ

Hitit Üniversitesi Bilgisayar Mühendisliği
Nesne Yönelimli Programlama Dersi Projesi

## Ekip ve Proje Bilgileri

- Proje Konusu: Proje 6 - Giyilebilir Sağlık Takip Sistemi
- Ekip No ve Adı: Ekip 14 - Hayrulnisa-Yiğit
- Üyeler ve Modülleri:
  1) Yiğit Topuksak (yigittpksk) - Modül 1: Cihaz Yönetim Modülü (app/modules/module_1)
  2) Hayrulnisa Kandemir (kandemirhayrulnisa) - Modül 2: Ölçüm Yönetim Modülü (app/modules/module_2)

## Ekip İçi Kod Paylaşımı

- Yiğit Topuksak (module_1):
  - app/modules/module_1/base.py: CihazHatasi, CihazDogrulamaHatasi, DurumGecisHatasi, CihazKayitHatasi, GiyilebilirCihaz
  - app/modules/module_1/implementations.py: AkilliSaat, AkilliBileklik, AkilliYuzuk, CihazServisi
  - app/modules/module_1/repository.py: CihazDeposu
  - app/modules/module_1/demo.py ve app/modules/module_1/__init__.py
  - tests/test_modul_1.py: Modül 1 birim testleri
  - main.py: Cihaz ekleme, eşleştirme, senkronizasyon ve pil özeti kısmı

- Hayrulnisa Kandemir (module_2):
  - app/modules/module_2/base.py: OlcumHatası, OlcumDogrulamaHatasi, OlcumDurumHatasi, OlcumKayitHatasi, EslesmemisCihazHatasi, SaglikOlcumu
  - app/modules/module_2/implementations.py: AdimOlcumu, NabizOlcumu, UykuOlcumu, YuksekHassasiyetMixin, DetayliNabizOlcumu, OlcumServisi
  - app/modules/module_2/repository.py: OlcumDeposu
  - app/modules/module_2/demo.py ve app/modules/module_2/__init__.py
  - tests/test_modul_2.py: Modül 2 birim testleri
  - main.py: Eşleşmiş cihazdan ölçüm doğrulama, günlük özet ve reddetme kısmı

## Bağımlılıklar

- Python 3.10 ve üzeri gereklidir.
- Ek kütüphane yoktur, sadece Python standart kütüphanesi (abc, datetime, unittest) kullanılmıştır.

## Çalıştırma Komutları

Proje klasöründe terminalden şu komutlar çalıştırılır:

```bash
python main.py
python -m app.modules.module_1.demo
python -m app.modules.module_2.demo
python -m unittest discover -s tests -v
```

## Klasör Yapısı

```text
OOP-Proje/
├── app/
│   ├── __init__.py
│   └── modules/
│       ├── __init__.py
│       ├── module_1/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── implementations.py
│       │   ├── repository.py
│       │   └── demo.py
│       └── module_2/
│           ├── __init__.py
│           ├── base.py
│           ├── implementations.py
│           ├── repository.py
│           └── demo.py
├── tests/
│   ├── __init__.py
│   ├── test_modul_1.py
│   └── test_modul_2.py
├── main.py
├── github.txt
└── README.md
```
