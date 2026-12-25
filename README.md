# TÜBİTAK 2204-A · Otel klima yükü yönetimi

Turistik bölgelerde yaz talebi aynı saatlerde yoğunlaşabilir. Bu araştırma, dolu odalarda geçici klima ayarlarının otelin elektrik yükünü ne kadar düşürebildiğini ve müdahalenin misafirlere nasıl dağıldığını inceleyecek. Enerji tüketimi ikincil ölçüttür.

**Ana ölçüt** toplam otel gücünün [W süreli](docs/parametreler.md#fizik-deneyi-ve-geçiş) sabit pencerelerdeki ortalamasıdır (kW). İzin, konfor ve cihaz kısıtları zorunludur.

## Jüri paneli

Python 3.11 veya üzeri gerekir; temiz kurulum ve beş ekran boyutlu tarayıcı doğrulaması **Python 3.12.16** (`pip 25.0.1`, `streamlit 1.69.0`, `plotly 6.9.0`, `matplotlib 3.11.2`, `numpy 2.5.5`, `pandas 3.1.2`) ile depo kökünde yapılmıştır.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -m streamlit run app/streamlit_app.py
```

Windows PowerShell’de etkinleştirme için `.venv\Scripts\Activate.ps1` kullanın. Tarayıcıda `http://localhost:8501` adresini açın. Sunucu başlatma için elle `PYTHONPATH`, eski CSV, haricî yazı tipi veya Chrome/Kaleido gerekmez.

**Akıllı Yönetim** ilk açılışta 29–40 °C, tohum 1, %10 hedef ve kapalı tahmin sapmasıyla çalışır. “Simülasyonu çalıştır” seçilen ayarları uygular; taslak değişiklik varken uyarı gösterilir ve son başarılı koşu korunur. “Varsayılanlara dön” yalnız açık bölümün girdilerini ve görünümünü sıfırlar.

- **Tek Oda** normal, 15 dakikalık, 60 dakikalık stres ve 0,3 °C korumalı koşuları aynı başlangıçtan karşılaştırır. Fizik girdileri motor çağrısından önce doğrulanır; komutsuz normal koşuda yapay bitiş veya geri dönüş atanmaz. CSV tüm günü (1.440 dk), çevrimdışı HTML ve PNG ekrandaki seçili aralığı içerir.
- **25 Odalı Otel** ölçüm günündeki tüketimi, 15 dakikalık tepeyi ve oda sıcaklıklarını gösterir. Isı haritasında boşluk bilgisi oda kaydından gelir; oda ve saat seçicisi metin karşılığını verir.
- **Akıllı Yönetim** olayda A − D azaltımını (olay geneli yüzde ve motor pencere ortalaması ayrı etiketlerle), hedefe uyan pencere sayısını, dönüşte en yüksek pozitif dakikalık D − A farkını ve konfor ihlalini gösterir. Sekiz pencereden biri seçildiğinde ilgili 15 dakika grafikte vurgulanır; `Yakınlaştır` / `Uzaklaştır` / `Görünümü sıfırla` dokunmatik ve klavye ile eksen aralığını günceller. Karar günlüğü dört filtreyle süzülüp tek dokunuşla temizlenebilir. CSV dosyaları UTF-8 BOM, noktalı virgül ayırıcı ve ondalık virgül kullanır. Son başarılı koşunun ayarları dosyaya Türkçe sütunlarla yazılır. Hedef oranı `hedef_oranı` sütununda 0–1 aralığındadır.

### Streamlit Community Cloud

1. Community Cloud’da GitHub hesabınızı bağlayın ve **özel depo** (`1ardagurkan7-hash/2204a-`) için okuma erişimi verin.
2. **Create app** ekranında depo olarak `1ardagurkan7-hash/2204a-`, dal olarak `main`, giriş dosyası olarak `app/streamlit_app.py` seçin.
3. Gelişmiş ayarlarda **Python 3.12** seçip **Deploy** ile başlatın. Kök [requirements.txt](requirements.txt) dosyası projeyi `.[ui]` grubuyla kurar; ek ortam değişkeni veya sır gerekmez.
4. Yayından sonra Akıllı Yönetim açılışını, sekiz pencere seçimini, diğer iki bölüme geçişi ve indirmeleri kontrol edin.

### Testler

```bash
python -m pip install '.[test,report,ui]'
python -m pytest -q
```

GitHub Actions, `main` dalını hedefleyen pull request’lerde aynı testleri çalıştırır.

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
