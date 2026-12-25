# Proje durumu

**Aşama 2B tamamlandı.** [A ve D deney raporu](docs/kucuk-otel/2b/README.md) · [Çalıştırma](README.md#aşama-2b--25-odada-normal-ve-yönetilen-çalışma)

Aşama 1'in tek oda fizik motoru, sayısal doğrulaması ve bağımsız hakem eleştirileri sonrası bilimsel/teknik iyileştirmeleri tamamlandı (`170 passed` pytest). Aşama 2A’da 25 odalı normal otel simülasyonu ve sayısal kontroller tamamlandı (170 mevcut ve 21 yeni pytest testi geçti). [Otel deney kaydı](docs/kucuk-otel/README.md) · [Çalıştırma](README.md#aşama-1--tek-oda) · [Deney kaydı](docs/tek-oda/README.md)

## Aşama 1 iyileştirme oturumu özeti (diğer ajanlar için devir notu)

Bağımsız değerlendirmedeki eleştiriler kod üzerinde sayısal olarak doğrulandı ve Aşama 1 sınırları içinde şu iyileştirmeler yapıldı:

- **Konfor korumalı erken sonlandırma (`run_guarded`):** 60 dk stres testinde termostat üst bandının (`+0,5 °C`) odayı `24,53–24,54 °C`'ye çıkarıp `37–38 dk` ihlal ürettiği doğrulandı. Stres testi korundu; `m = 0,3 °C` ve `m = 0,0 °C` erken kesme senaryoları eklendi (`docs/tek-oda/korumali.csv`). `m = 0,0 °C`'de komut sonrası atalet artışı (`+0,006–+0,009 °C`) `3–4 dk` ihlal üretirken `m = 0,3 °C` ihlali sıfırladı ve geri dönüş zirvesini yarıya yaklaştırdı.
- **Kompresör rejim analizi (`compressor_regimes`):** 15 dk `I` komutunda `+1 °C` artışın kompresörü `15/15 dk` tamamen kapattığı doğrulandı ve raporlandı; sürekli inverter kısılması küçük adımda (`Δu < b`) ayrıca test edildi.
- **Genişletilmiş enerji ve pik ölçütleri (`compare`):** Ertelenen kWh, dönüş 120 dk pozitif ek kWh, dönüş 120 dk net kWh, günlük ΔkWh, maks. sıcaklık sapması, komut sonrası artış ve konfor ihlali yan yana raporlandı (`docs/tek-oda/ozet.csv`).
- **Analitik doğrulama (`analytic_temperature`, `analytic_validation`):** Sabit koşullarda 1R1C kapalı çözümü SymPy ile doğrulandı; ileri Euler `60s` ve `10s` adımlarının `O(Δt)` yakınsaması (`oran = 6,00`, maks. hata `< 0,004 °C`) eklendi (`docs/tek-oda/analitik.csv`). Birim testi (`12 kW × 0,25 saat = 3 kWh`), analitik doğrulama, sayısal tutarlılık ve saha doğrulaması [doğrulama belgesinde](docs/07-veri-ve-model-dogrulama.md) netçe ayrıldı.
- **Duyarlılık analizi (`sensitivity.py`):** `C`, `R`, `Kₚ`, `Tᵢ`, `COP`, `b` tek yönlü tarandı (`docs/tek-oda/duyarlilik.csv`, `duyarlilik.png`). En yüksek fiziksel duyarlılık `C`'de; ikincil pik büyüklüğünün ise güçlü biçimde PI ayarlarına (`Kₚ` 0,5→2,0 ile `2,5×`, `Tᵢ` 60→10 dk ile `+%78`) bağlı olduğu gösterildi.
- **Kaynakça, hipotezler ve trafo tutarlılığı:** [Kaynakça](docs/12-kaynakca.md) Crossref DOI'leri ve birincil parametre kaynaklarıyla (MHI SRK25ZS-S, Ahmed vd. 2017, Yurtseven vd. 2014, Lu 2012, Callaway 2009) güçlendirildi. [Araştırma soruları ve hipotezler](docs/02-literatur-ve-ozgunluk.md) netleştirildi. [Trafo parametrelerinde](docs/parametreler.md#sanal-trafo-ve-örnek-denetimi) oda başı güç `0,75 → 0,35 kW` olarak tek oda modeliyle uyumlu hale getirildi ve ulaşılabilir ana senaryo (`Bₜ = 400 kW`) ile fiziksel olarak ulaşılamayan stres senaryosu (`Bₜ = 420 kW`) ayrıldı.

## Kalan bilimsel sınırlar (Aşama 1 sonrası)

- Gerçek bir oda ölçümüyle (`R`, `C`, `COP`) saha kalibrasyonu yapılmadı.
- Sabit `COP = 3` ve bağımsız split klima modeli korundu; sıcaklığa bağlı dinamik COP ve merkezi chiller/fan-coil veya VRF sistemleri kapsam dışındadır ([sınırlılıklar](docs/11-riskler-ve-sinirliliklar.md)).
- `R`, `C`, `Kₚ`, `Tᵢ`, `τ`, `b`, `tₐç/tₖₐₚ` değerleri hâlâ **VARSAYIM** etiketlidir.

## Aşama 2A kararları

- Kullanıcı onayıyla geliştirme oteli 25 oda, %80 doluluk ve dolular için %100 izin olarak belirlendi. 24 saatlik dengeleme sonunda 24 saatlik müdahalesiz ölçüm yapıldı. İki sinüs profili ve on geliştirme tohumu kullanıldı.
- **VARSAYIM** · Klima dışı yük, 100 odalı örneğin 40 kW değerinden oda sayısıyla ölçeklenir. 25 odada taban 10 kW ve dakika başına tohumlu düzgün ±%5 sapma uygulanır. Aynı tohumla iki profil oda özelliklerini ve klima dışı gücü paylaşır. Hava profiline ayrı sapma eklenmez.
- **VARSAYIM** · Boş odada cihaz beslemesi kesik ve iç kazanç sıfırdır. Dolu odada bekleme tüketimi korunur. Başlangıç sıcaklığı dolu odada tercihe, boş odada tek oda temel ayarına eşittir. Cihazlar durma kilidi tamamlanmış ve PI integrali sıfır olarak başlar.
- **VARSAYIM** · Doluluk ve izin sayıları en yakın tam sayıya, yarım durumunda yukarıya yuvarlanır. Tohumlu odalar gün boyunca aynı statüdedir. Pencereler 00.00’dan başlayarak ardışık 15 dakikadır.

[Sayısal varsayımlar](docs/parametreler.md#aşama-2a-normal-küçük-otel) · [Geçiş kontrolleri](docs/07-veri-ve-model-dogrulama.md#aşama-2a-normal-otel-kontrolleri)

## Aşama 2B · Kontrol ve dönüş

Başlangıç `6602e70` üzerinde 191 test geçti; 2B ve sonrasındaki denetim düzeltmeleriyle **227 test** geçti. 20 A ve 60 D günü (artı `δₐ = ±1 °C` dış hava sapmalı 60 eşleştirilmiş gün) çalıştırıldı. 2A referansı korundu. 12.15 bildiriminden sonra 12.30–14.30 yönetim, 14.30–16.30 dönüş takibi uygulandı. 29–40 °C, tohum 7’de A zirvesi yönetimden önceydi. Her alt grupta olay ortalaması düştü, ancak ortalama günlük zirve dönüşte yükseldi (`21,30–21,81 kW`). Hem `δₐ = 0` hem `δₐ = ±1 °C` altında konfor ihlali `0 °C·dk` kaldı.

**2B denetim düzeltmeleri (devir notu):**
- `rank()` içindeki `elapsed_min` min–maks ölçekleme hatası düzeltildi; hiç seçilmemiş odalar (`None → 1,0`) artık yeni dinlenmeden çıkmış odalardan (`tᵣ → 0,0`) kesin üstün (`27–37 °C %5`'te `P90−P10` `0,0244 → 0,0173`).
- Son 15 dk pencerede (`14.15 / 14.20 / 14.25`) kademeli dönüş payı (`1/3`, `1/2`, `1`) eklendi; üç grup (`14.30 / 14.35 / 14.40`) fiilen dengeli doldu (ör. `43 / 36 / 28`), buna karşın ~45 dk toparlanma kuyruğu nedeniyle 5’er dakikalık kademelendirmenin tek başına dönüş zirvesini bastıramadığı ampirik olarak doğrulandı.
- `missing` ile sonlu olmayan (`NaN`) sıcaklık davranışı `_choose()` içinde birleştirildi; `kararlar.csv` / `komutlar.csv` için `selection_step` sütunu, `hava-sapmasi.csv` (`δₐ = ±1 °C`) alt deneyi ve 25 odalı ısıl enerji dengesi testi eklendi.

[2B kararları](docs/parametreler.md#aşama-2b--25-odada-a-ve-d) kapatıldı. Kesirli izin sayısı ve yük sapması için 2A kuralları korundu.

## Arayüz adım 1

[Streamlit ve Plotly paneli](app/streamlit_app.py) üç bölümde mevcut motoru çağırıyor. [Kurulum ve Community Cloud](README.md#jüri-paneli). Başlangıç `7d69f0b` üzerinde 227, panelle 235 test geçti. Python 3.12 temiz ortamda `pip install -r requirements.txt`, sunucu sağlık kontrolü ve üç bölümün Streamlit AppTest açılışı doğrulandı.

- Tek oda girişleri Config alanlarına, kartları compare ve energy sonuçlarına bağlı. 2A sayaçları normal rapor özetinden, sıcaklıklar dakika başı oda kayıtlarından gelir.
- A ve D aynı başlangıçtan çalışır. Sapma açıksa outdoor_bias_c ile iki ölçüm gününe aynı sapma eklenir. evaluate sabit pencereleri, yüzdeleri, konfor ve adaleti hesaplar. Ek pik saati 14.30 dahil, 16.30 hariç ilk maksimumdur.
- Arayüz tercihi olarak 2B sıcak profilde tohum 1, %10 hedef ve kapalı sapma ile açılır. 2A ve Tek Oda varsayılan motor profilini kullanır. Son başarılı sonuç ve taslak bölüm bazında saklanır.

## Arayüz adım 2 (denetim, 5A tasarım turu ve tarayıcı doğrulaması)

Başlangıç sürümü `6e1f5e4` (`235 passed`) satır satır denetlendi; motor dosyalarına (`src/tek_oda/`, `src/otel/`) ve bilimsel eşiklere dokunulmadan arayüz ve görsel tasarım güncellendi, 5 kalıcı regresyon testi eklendi (**`240 passed`**, 0 başarısız, 0 atlanan).

- **Temiz kurulum:** Depo dışı temiz sanal ortamda `Python 3.12.16` ve `pip 25.0.1` ile `pip install -r requirements.txt` ve `pip check` hatasız geçti (`streamlit 1.69.0`, `plotly 6.9.0`, `matplotlib 3.11.2`, `numpy 2.5.5`, `pandas 3.1.2`).
- **Düzeltilen bulgular:**
  - `2B` ana kartında `Olay geneli` (`100 × (ort. A − ort. D) / ort. A`) ile motorun pencere ortalaması (`hotel_pct`) ayrı etiketlendi ve işaret (`signed_pct`) korundu.
  - `Tek Oda` Normal koşusundaki yapay geri dönüş/komut bitişi kaldırıldı (`release=None`, `"Komut yok"` / `"Geri dönüş yok"`); fizik girdileri motor çağrısından önce doğrulanarak geçersiz girişte son başarılı koşu korundu.
  - `Karar günlüğü` dört bağımlı filtre, tek dokunuşla `"Filtreleri temizle"`, görünür kayıt/benzersiz komut sayacı, aktif filtre özeti, yeni koşuda otomatik filtre sıfırlama ve yaşam döngüsü sütunlarıyla (`Komut`, `Planlanan bitiş`, `Gerçek bitiş`, `Fiilî süre (dk)`, `Sonlandırma nedeni`) güçlendirildi; Streamlit tablo araç çubuğunun temizle düğmesini örtmesi giderildi.
  - `Streamlit 1.69` React Aria `combobox` yapısında `"Varsayılanlara dön"` sonrası tarayıcı açılır listesinin eski değerde kalması `session_state` tek doğruluk kaynağı yapılarak giderildi.
  - `5A tasarım turu`: kompakt üst kontrol satırı, belirgin birincil KPI, seçili 15 dk pencere vurgusu + altında hizalı 5 değer şeridi, dokunmatik/klavye uyumlu `Yakınlaştır` / `Uzaklaştır` / `Görünümü sıfırla` kontrolleri, `opacity: 1` ile `>= 4,5:1` altyazı kontrastı (`8,64:1`) ve `>= 44×44` CSS px birincil dokunma alanları uygulandı.
  - `png()` dışa aktarımında tek eksenli grafiklerde `tr.yaxis is None` hatası giderildi; adım (`hv`) güç eğrileri ve başlık/lejant uyumu doğrulandı.
- **Gerçek tarayıcı doğrulaması (Playwright / Chromium, temiz kurulum sunucusu):** Beş boyutta (`768×1024`, `820×1180`, `1024×768`, `1180×820`, `1440×900`) üç bölüm, 8 pencere motor eşleşmesi, CSV/çevrimdışı HTML (ağ kapalı)/PNG indirmeleri, grafik üzeri dokunmatik dikey kaydırma, yakınlaştırma/sıfırlama, lejant aç/kapa, `768×1024 → 1024×768` yön dönüşü, çoklu oturum yalıtımı, tam klavye turu ve `%200` yakınlaştırma 0 taşma ve 0 konsol/sayfa/sunucu hatasıyla geçti.

## Yayın sonrası panel denetimi

Başlangıç `30abb8e` üzerinde 240 test geçti. Yakınlaştırma düğmelerinin durumu seçime eşitlendi. Yönetim grafiğinde seçili pencere yakınlaştırma sırasında görünür kalır. Bölüm sıfırlama varsayılan görünümü de geri yükler.

Kapalı karar günlüğü artık tablo hazırlamaz. CSV çıktıları son başarılı koşunun profil ve ayarlarını içerir. Tek Oda girişinde kararsız Euler adımı, `Δt/(RC) ≥ 2` olduğunda simülasyon başlamadan bildirilir. Bu sınır sabit koşullu 1R1C denkleminin sayısal kararlılık koşuludur. Motor ve deney parametreleri aynı kalır.

## Sıradaki iş ve açık kararlar

- Fiziksel tablet cihazında ve canlı Streamlit Community Cloud yayınında son elden denetim henüz yapılmadı (yerel temiz kurulum ve Playwright dokunma emülasyonuyla doğrulandı).
- Kullanıcı başlattığında 2C’de adalet ve kademeli dönüşün ayrı etkileri (`D`, `D−adalet`, `D−dönüş`, `B`, `C`) karşılaştırılacak. 2B bulgusuna göre 5 dk kademelendirme 45 dk toparlanma kuyruğuna yetmediğinden, 2C öncesinde dönüş kademe aralığının / toparlanma kontrolünün genişletilip genişletilmeyeceği karar altına alınmalıdır. Antalya TMYx EPW verisi kullanımı ileriki aşamalar için açık.

[Yol haritası](docs/09-gelistirme-yol-haritasi.md) · [HARITA.md](HARITA.md) · [AGENTS.md](AGENTS.md)
