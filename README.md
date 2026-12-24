# TÜBİTAK 2204-A · Otel klima yükü yönetimi

Turistik bölgelerde yaz talebi aynı saatlerde yoğunlaşabilir. Bu araştırma, dolu odalarda geçici klima ayarlarının otelin elektrik yükünü ne kadar düşürebildiğini ve müdahalenin misafirlere nasıl dağıldığını inceleyecek. Enerji tüketimi ikincil ölçüttür.

**Ana ölçüt** toplam otel gücünün [W süreli](docs/parametreler.md#fizik-deneyi-ve-geçiş) sabit pencerelerdeki ortalamasıdır (kW). İzin, konfor ve cihaz kısıtları zorunludur.

## Jüri paneli

Python 3.11 veya üzeriyle depo kökünde çalıştırın.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app/streamlit_app.py
```

Windows PowerShell’de etkinleştirme için `.venv\Scripts\Activate.ps1` kullanın. Tarayıcıda `http://localhost:8501` adresini açın.

**Akıllı Yönetim** ilk açılışta 29–40 °C, tohum 1, %10 hedef ve kapalı tahmin sapmasıyla çalışır. “Simülasyonu çalıştır” seçilen ayarları uygular. Son başarılı koşunun bilgileri göstergelerin üstünde yer alır. “Varsayılanlara dön” yalnız açık bölümün senaryosunu sıfırlar.

- **Tek Oda** normal, 15 dakikalık, stres ve korumalı koşuları karşılaştırır. Tek oda konfor sınırı motorun varsayılanı olan tercih + Δu değeridir. Güç farkı müdahaleli eksi normaldir. CSV tüm günü, çevrimdışı HTML ve PNG seçilen grafik aralığını içerir.
- **25 Odalı Otel** ölçüm günündeki tüketimi, tepeyi ve oda sıcaklıklarını gösterir. Isı haritasında boşluk bilgisi oda kaydından gelir.
- **Akıllı Yönetim** olayda A − D azaltımını ve dönüşte en yüksek pozitif dakikalık D − A farkını gösterir. Pencere seçerek tavanı ve aşımı inceleyin. Karar günlüğünü filtreleyip CSV olarak indirin. CSV dosyaları UTF-8 BOM, noktalı virgül ayırıcı ve ondalık virgül kullanır.

### Streamlit Community Cloud

1. Community Cloud’da GitHub hesabınızı bağlayıp özel depo için erişim verin.
2. **Create app** üzerinden `1ardagurkan7-hash/2204a-` deposunu, `main` dalını ve `app/streamlit_app.py` girişini seçin.
3. Gelişmiş ayarlarda Python 3.12 seçip **Deploy** ile başlatın. Kök [requirements.txt](requirements.txt) dosyası projeyi `.[ui]` grubuyla kurar.
4. Açılışta Akıllı Yönetim için sekiz pencereyi ve diğer bölümlere geçişi kontrol edin.

## Planı okuma sırası

- [Durum ve açık kararlar](PROJECT_STATE.md) · [Yol haritası](docs/09-gelistirme-yol-haritasi.md) · [Ajan devir metni](AGENTS.md)
- [Parametreler](docs/parametreler.md) · [Kapsam](docs/01-proje-kapsami.md) · [Literatür](docs/02-literatur-ve-ozgunluk.md)
- [Fizik](docs/03-fiziksel-simulasyon-modeli.md) · [Doğrulama](docs/07-veri-ve-model-dogrulama.md)
- [Oda seçimi](docs/04-klima-kontrol-mekanizmasi.md) · [Konfor ve adalet](docs/05-konfor-ve-adalet-algoritmasi.md) · [Dönüş](docs/06-kontrollu-geri-donus.md)
- [Deney](docs/08-deney-tasarimi-ve-metrikler.md) · [Sanal trafo](docs/13-trafo-ve-sebeke-modeli.md) · [Sınırlılıklar](docs/11-riskler-ve-sinirliliklar.md) · [Kaynaklar](docs/12-kaynakca.md)

## Aşama 1 · Tek oda

Oda fiziği, klima kontrolü, deney koşucusu ve ölçümler [Python paketinde](src/tek_oda/) ayrı modüllerdedir. [İlk deneyin tablosu ve grafikleri](docs/tek-oda/README.md) ile [geçiş kontrolleri](docs/07-veri-ve-model-dogrulama.md) erişilebilir.

Python 3.11 veya üstü ile:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test,report,ui]'
python -m pytest -q
python -m tek_oda --output sonuclar
```

Son komut çıktı klasörüne (`--output sonuclar` ile `sonuclar/`) toplam **11 CSV ve 3 PNG** yazar: iki hava profili için üçer günlük zaman serisi CSV’si (`27-37-normal.csv`, `27-37-I.csv`, `27-37-tf.csv` ve `29-40` önekli karşılıkları), iki zaman serisi grafiği (`27-37.png` ve `29-40.png`), `ozet.csv`, `korumali.csv`, `analitik.csv`, `duyarlilik.csv` ve `duyarlilik.png`. Ardından 25 odalı normal otel doğrulaması çalıştırıldı. [Proje durumu](PROJECT_STATE.md)


## Aşama 2A · 25 odalı normal otel

Aynı kurulumdan sonra iki profil ve on geliştirme tohumu için normal oteli çalıştır:

```bash
python -m otel --output sonuclar/kucuk-otel
```

Komut 20 koşunun özetini ve oda enerjilerini, ayrıca tohum 1’in iki profildeki tam dakika kayıtlarını ve grafiklerini yazar. Tüm tohumların dakika kayıtlarını almak için `--tum-kayitlar` kullan. Oda sayısı, doluluk, izin ve hava profili Python API’sindeki `otel.HotelConfig` ile ayarlanır. [Aşama 2A sonuçları](docs/kucuk-otel/README.md)

## Aşama 2B · 25 odada normal ve yönetilen çalışma

```bash
python -m otel.experiment_2b --output sonuclar/2b
```

Komut 20 normal ve 60 yönetilen günün karşılaştırmasını üretir. Tüm karar kayıtları için `--full` ekle. [Deney raporu ve grafik](docs/kucuk-otel/2b/README.md) olay ortalamasındaki düşüşü ve dönüşte yükselen günlük zirveyi birlikte gösterir. Sıradaki karşılaştırma 2C’dir.
