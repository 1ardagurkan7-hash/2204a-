# TÜBİTAK 2204-A · Otel klima yükü yönetimi

Turistik bölgelerde yaz talebi aynı saatlerde yoğunlaşabilir. Bu araştırma, dolu odalarda geçici klima ayarlarının otelin elektrik yükünü ne kadar düşürebildiğini ve müdahalenin misafirlere nasıl dağıldığını sentetik simülasyonla inceler. Enerji tüketimi ikincil ölçüttür.

**Ana ölçüt** toplam otel gücünün [W süreli](docs/parametreler.md#fizik-deneyi-ve-geçiş) sabit pencerelerdeki ortalamasıdır (kW). İzin, konfor ve cihaz kısıtları zorunludur.

## Jüri paneli

Python 3.11 veya üzeri gerekir. Tek ekran panelinin kurulumu ve tarayıcı doğrulaması **Python 3.12.3** (`streamlit 1.69.0`, `matplotlib 3.11.2`, `numpy 2.5.5`, `pandas 3.1.2`) ile depo kökünde yapılmıştır.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -m streamlit run app/streamlit_app.py
```

Windows PowerShell’de etkinleştirme için `.venv\Scripts\Activate.ps1` kullanın. Tarayıcıda `http://localhost:8501` adresini açın. Sunucu başlatma için elle `PYTHONPATH`, eski CSV, haricî yazı tipi veya Chrome/Kaleido gerekmez.

Açılışta yalnız **Simülasyon kurulumu** kartı görünür; grafik ve tablo, **Simülasyonu başlat** denmeden çizilmez. Ana kartta oda sayısı kaydırıcısı (`1–100`), hava koşulu ve 2–100 odada azaltım hedefi (`%5` / `%10` / `%15`) vardır. Tohum, `±1 °C` tahmin sapması ve 1 odadaki `R` / `C` / `COP` girdileri sağ üstteki **Gelişmiş ayarlar** içindedir. Ayar değişince pahalı koşu kendiliğinden başlamaz; son başarılı sonuç kalır ve uyarı gösterilir.

- **1 oda** tek oda fizik ve konfor analizini çalıştırır: normal, 15 dakikalık müdahale, 60 dakikalık stres ve `0,3 °C` korumalı koşu. Antalya bu seçimde gizlenir. Fizik girdileri motor çağrısından önce doğrulanır.
- **2–100 oda** otel akıllı yönetim karşılaştırmasını çalıştırır. Grafikte **Müdahalesiz (Normal)**, **Klasik Yönetim (D)**, **Dönüş Korumalı Yönetim (E)** ve **Hedef Tavanı** birlikte durur. Ayrı “25 Odalı Otel” veya “Tek Oda” sekmesi yoktur.

**100 oda** seçildiğinde [trafo deneyi](docs/trafo/ongorucu/README.md) açılır. Dış yükü değişken pik, 400 kW veya 420 kW seçip simülasyonu başlatın. A/D/E yanında öngörücü F çalışır. Kartlar günün en yüksek dakikalık gücünü, 475 kW üzerindeki süreyi ve aşım enerjisini verir. Grafikte 1 dk ve 15 dk arasında geçiş yapabilirsiniz. Deneyle doğrudan karşılaştırmak için %10 hedef ve sapma kapalı seçin. F0 yalnız toplu deneyde kullanılır.

2–100 odada iki sinüs profiline ek olarak çevrimdışı **Antalya (VARSAYIM)** seçilebilir. 1–10 geliştirme tohumlarıdır. 101–110 E ölçek testinde kullanıldı ve sonuçları görüldü. F kör sınaması 201–220 tohumlarındadır; bu küme de görüldü. Panelde ±1 °C seçeneği tohumlu bir sapma çeker. [Toplu doğrulama](docs/dogrulama/README.md) iki uç değeri ayrı sınar. Rapor yazacak ajan [RAPOR_BRIFING.md](RAPOR_BRIFING.md) dosyasından başlar.

Sonuçların üstünde dört özet kartı vardır: yönetim sırasında güç azaltımı (`kW` ve `%`), dönüş ek yükü (klasik ile dönüş korumalı), günlük 15 dk tepe güç ve misafir konforu (`0 ihlal` / korundu veya aşım). Güç grafiğinin altında sabit boylu konfor grafiği, dolu odaların tercih sıcaklığına göre ortalama ve en yüksek farkı `+1,0 °C` sınırıyla gösterir. Yakınlaştırma grafik içindeki `dataZoom` ile yapılır.

**Bilimsel detaylar, karar günlüğü ve indirme** bölümü kapalı açılır. Tam karşılaştırma tablosu, D/E karar günlüğü, CSV ve PNG buradadır. İndirmeler son başarılı koşunun ayarlarını kullanır. CSV dosyaları UTF-8 BOM, noktalı virgül ve ondalık virgül kullanır. PNG, Kaleido veya Chrome olmadan Matplotlib ile üretilir.

### Streamlit Community Cloud

1. Community Cloud’da GitHub hesabınızı bağlayın ve **özel depo** (`1ardagurkan7-hash/2204a-`) için okuma erişimi verin.
2. **Create app** ekranında depo olarak `1ardagurkan7-hash/2204a-`, dal olarak `main`, giriş dosyası olarak `app/streamlit_app.py` seçin.
3. Gelişmiş ayarlarda **Python 3.12** seçip **Deploy** ile başlatın. Kök [requirements.txt](requirements.txt) dosyası projeyi `.[ui]` grubuyla kurar; ek ortam değişkeni veya sır gerekmez.
4. Yayından sonra kurulum kartının boş açıldığını, 1 oda ile 25 oda koşularını, konfor grafiğini ve alttaki indirme bölümünü kontrol edin.

### Testler

```bash
python -m pip install '.[test,report,ui]'
python -m pytest -q
```

GitHub Actions, `main` dalını hedefleyen pull request’lerde aynı testleri çalıştırır.

## Planı okuma sırası

- [Durum ve açık kararlar](PROJECT_STATE.md) · [Rapor ajan brifingi](RAPOR_BRIFING.md) · [Yol haritası](docs/09-gelistirme-yol-haritasi.md) · [Ajan devir metni](AGENTS.md)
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

Komut 20 normal ve 60 yönetilen günün karşılaştırmasını üretir. Tüm karar kayıtları için `--full` ekle. [Deney raporu ve grafik](docs/kucuk-otel/2b/README.md) olay ortalamasındaki düşüşü ve dönüşte yükselen günlük zirveyi birlikte gösterir. D'nin değişmeyen 2B koşuları yeni karşılaştırmada referans olarak kullanılır.

## Dönüş yükünü planlama ve ölçek doğrulaması

```bash
python -m otel.validation
```

Komut [doğrulama klasöründeki](docs/dogrulama/README.md) koşu tablosunu, eşleştirilmiş özetleri ve üç ölçeğin grafiklerini üretir. Dört işlem kullanır. Panel bu dosyalara ihtiyaç duymaz. E, adayın bitişinden sonraki en az 45 dakikayı tahmin eder. Dönüş yükünü sınırlamak olay azaltımını da kısıtlayabilir. Günlük 15 dakikalık zirve ile dakikalık ek pik farklı ölçütlerdir.

## Aşama 2C · Altı kollu bileşen (ablasyon) analizi

```bash
python -m otel.ablation
```

Komut 25 odalı otelde 60 eşleştirilmiş blok (`2 profil × 10 geliştirme tohumu × 3 hedef`) boyunca `A`, `B-rastgele`, `D-adalet`, `D-dönüş`, `D` ve `E` kollarını çalıştırır (**360 koşu**) ve [2C çıktıları ile raporunu](docs/kucuk-otel/2c/README.md) üretir. Sonuçlar, `D`'nin 14.30–14.40 dar kademelendirmesinin günlük tepeyi düşürmediğini (`D − (D-dönüş)` günlük tepe `+0,243 kW`), geçmiş yük teriminin yüksek hedeflerde etkisiz kaldığını ve `E`'nin dönüş ek pikini sertçe düşürürken (`4,804 → 1,166 kW`) olay azaltımını ciddi biçimde kıstığını (`0,670 → 0,232 kW`) göstermektedir.

## 500 kVA sanal trafo yansıması

```bash
python -m otel.transformer
```

Komut 100 odalı otelde (`%80` doluluk, dolu odalarda `%100` izin, `40 kW` klima dışı taban, `101–110` tohumları, `%10` hedef) **60 otel serisi** üretip aynı serileri `400 kW` (ana) ve `420 kW` (stres) dış yüklerle (**120 trafo değerlendirmesi**) inceler; çıktılar [trafo raporunda](docs/trafo/README.md) yer alır. Ana senaryoda `A` 500 kVA (`475 kW`) anma sınırını hiç aşmazken `D` dönüş pikiyle `20/20` koşuda yeni anma aşımı yaratır (`+4,369 kWh` 15 dk), `E` ise bunu `D`'ye kıyasla belirgin biçimde azaltır (`0,030 kWh` 15 dk, `5/20` koşu) ancak `A`'ya göre sıfırlayamaz.
