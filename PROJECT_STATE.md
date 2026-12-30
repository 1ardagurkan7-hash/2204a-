# Proje durumu

Rapor yazacak ajanlar önce [RAPOR_BRIFING.md](RAPOR_BRIFING.md) dosyasını okur. Aşağıdaki tarihçe bölümleri eski oturum notlarıdır. Güncel hipotez durumu [docs/02-literatur-ve-ozgunluk.md](docs/02-literatur-ve-ozgunluk.md), güncel sınırlılıklar [docs/11-riskler-ve-sinirliliklar.md](docs/11-riskler-ve-sinirliliklar.md) içindedir.

## Literatür araştırması

29 Aralık 2026’da otel klima yükü, rebound, konfor, adalet ve trafo yükü için tarama yapıldı. Kayıt [LITERATUR_ARASTIRMASI.md](LITERATUR_ARASTIRMASI.md) içindedir. Giriş bölümü yazılmadı. `proje.docx` değiştirilmedi. Açık iş: Yöntem atıflarındaki Lu 1R1C ifadesi ve boş Kaynaklar listesi, rapor metnine öğrenci denetiminden sonra işlenmelidir.

## Faz 1 · F ve sanal trafo

[Deney ve veriler](docs/trafo/ongorucu/README.md) · [Parametreler](docs/parametreler.md#f-ve-f0--trafo-bütçesi-deneyi)

- 100 odalı panel A/D/E/F, toplu deney ayrıca F0 çalıştırır. %10 hedefte
  10 geliştirme ve 20 kör tohumla 900 + 1.800 kol değerlendirmesi yapıldı.
  201–220 artık görülmüş veri. Sonraki kural değişikliği için yeni tohumlar gerekli.
- Değişken yükte F'nin günlük aşımı A’ya göre ortalama 0,047 kWh arttı.
  Ek pik D’ye göre 19,299 → 1,656 kW, konfor ihlali sıfır. Üst %10 payı
  müdahaleli günlerde %51,627. Tam önleme ve yük dağılımı hedefleri açık.
- Sonraki araştırma sorusu sıcak dış hava sapmasında dönüşün yükü nasıl
  değiştirdiği ve daha çok odaya daha dengeli görev verilip verilemeyeceği.
  271 test geçti. Chromium’da 768 ve 1400 pikselde panel kontrol edildi.

## Yeni ajan / yeni oturum için tek seferlik devir özeti

- **Proje:** TÜBİTAK 2204-A · **Otel Klima Yükü Yönetimi** (`https://github.com/1ardagurkan7-hash/2204a-`, dal `main`).
- **Ana bilimsel amaç:** Yaz pik saatlerinde dolu otel odalarına uygulanan geçici klima müdahalelerinin (`+1 °C`) otelin **15 dakikalık sabit pencere ortalama elektrik gücünü (kW)** ne kadar düşürebildiğini, geri dönüşte (rebound) oluşan ek piki ve müdahalenin misafirler arasında **adaletli** dağılımını sentetik simülasyonla ölçmek. İzin, konfor (`tercih + 1 °C` üst sınırı, `0,3 °C` planlama payı) ve kompresör kilit kısıtları zorunludur; enerji tasarrufu ikincil ölçüttür.
- **Tamamlanan aşamalar:**
  1. **Aşama 1 — Tek Oda (`src/tek_oda/`, `docs/tek-oda/`):** 1R1C fizik modeli, inverter/PI klima, 60 dk stres vs `0,3 °C` korumalı erken kesme, analitik doğrulama, duyarlılık analizi ve akademik kaynakça tamamlandı (`170` test).
  2. **Aşama 2A — 25 Odalı Normal Otel (`src/otel/`, `docs/kucuk-otel/`):** 25 oda (%80 dolu / 20 dolu / 5 boş), 24 saat dengeleme + 24 saat müdahalesiz ölçüm, 2 hava profili (`27–37 °C`, `29–40 °C`), 10 tohum tamamlandı (`191` test).
  3. **Aşama 2B — 25 Odada Akıllı Yönetim A vs D (`src/otel/dispatch.py`, `src/otel/paired.py`, `docs/kucuk-otel/2b/`):** 12:15 bildirim, 12:30–14:30 yönetim, 14:30–16:30 dönüş takibi, `±1 °C` dış hava tahmin sapması alt deneyi. Tüm gruplarda olay ortalaması düştü ve konfor ihlali `0 °C·dk` kaldı; ancak 5 dk kademeli dönüş ~45 dk toparlanma kuyruğunu tek başına bastıramadığı için dönüşte günlük zirve yükseldi (`227` test).
  4. **Jüri Paneli — Arayüz Adım 1 & 2 + PR #3 (`app/streamlit_app.py`, `tests/test_panel.py`):** Üç bölümlü (`Akıllı Yönetim`, `25 Odalı Otel`, `Tek Oda`) Streamlit 1.69 + Plotly 6.9 paneli, 5A görsel tasarım turu, 5 ekran boyutunda (`768×1024`–`1440×900`) Playwright doğrulaması, Türkçe senaryo meta sütunlu CSV/HTML/PNG dışa aktarım, Euler kararlılık kontrolü ve GitHub Actions CI (`.github/workflows/tests.yml`) tamamlandı (`554f27c`, **`244 passed`**). Bu üç sekme akışı sonraki tek ekran turunda kaldırıldı.
  5. **Üç kollu panel ve ölçek doğrulaması** · [E](src/otel/rebound.py) her seçimde 15 dakikalık otel takvimini yeniden kurar. [Çalışma kuralları](docs/parametreler.md#a-d-ve-e-ölçek-doğrulaması) 25 odada 1–10 tohumlarıyla geliştirildi. [Raporda](docs/dogrulama/README.md) 10 benzersiz test tohumundan (`101–110`) türetilen 810 test karşılaştırması (`3 ölçek × 3 profil × 3 hedef × 3 sapma`) ayrı izlenir. Kalibre E (PR #6 bitiş/kazanç temizliği sonrası) ile 810 test karşılaştırmasının tamamında dönüş ek piki D’den düşük (`11,239 → 2,663 kW`), tamamında olay gücü A’dan düşük (`0,528 kW`) ve hepsinde konfor ihlali sıfırdır; hedefe uyan pencere `348 / 6480` (yalnız `%5` hedefinde) olmuş, günlük 15 dk tepe ise 810 koşulun tamamında A’nın üzerinde kalmıştır (`+1,630 kW`).
  6. **Aşama 2C ablasyon ve 500 kVA sanal trafo (`src/otel/ablation.py`, `src/otel/transformer.py`)** · 25 odada 6 kollu (`A`, `B-rastgele`, `D-adalet`, `D-dönüş`, `D`, `E`) 360 koşuluk bileşen analizi ([2C raporu](docs/kucuk-otel/2c/README.md)) ve 100 odada `400 / 420 kW` dış yüklü 120 trafo değerlendirmesi ([trafo raporu](docs/trafo/README.md)) tamamlandı.
  7. **Jüri paneli tek ekran akışı** · Sekmeler kalktı. Açılışta yalnız kurulum kartı vardır. 1 oda laboratuvar analizine, 2–99 oda A/D/E karşılaştırmasına, 100 oda A/D/E/F trafo karşılaştırmasına gider. Grafikler Streamlit 1.69 `st.echarts_chart` (`axis` tooltip + `dataZoom`) kullanır.
  8. **F ve F0 trafo bütçesi** · [Kör sınama](docs/trafo/ongorucu/README.md) 201–220 tohumlarıyla yapıldı. Değişken yükte F'nin günlük aşımı A'ya göre ortalama `0,047 kWh` arttı. Tam önleme `0/120`. Ayrıntı [RAPOR_BRIFING.md](RAPOR_BRIFING.md) içindedir.
- **Açık sorular** · Rapor yazımı başlayabilir; sonuç metni konforun korunduğunu, dönüş ek pikinin D'ye göre düştüğünü, günlük aşım ve güç hedeflerinin tutmadığını birlikte yazmalıdır. H2 yazıldığı haliyle tam sınanmadı çünkü Kol C koşulmadı. H3 2C'de desteklenmedi. `101–110` ve `201–220` görülmüş veridir. `C` kolu, `%60/%90` doluluk, dinamik dönüş alt deneyi, gerçek Antalya TMYx EPW, canlı saha ve fiziksel tablet doğrulaması yapılmadı.
- **Değişmez çalışma kuralları:** Tüm sayısal girdiler yalnız [parametre tablosundan](docs/parametreler.md) alınır; kaynaksız değerler `VARSAYIM` etiketlidir. Çalıştırılmamış deney sonucu yazılmaz; bulgular sentetik simülasyon olarak sunulur (gerçek saha ölçümü veya kesinti önleme iddiası yok). Yeni oturumda önce yalnız `PROJECT_STATE.md` ve `REPO_MAP.md` okunur; rapor işinde ardından [RAPOR_BRIFING.md](RAPOR_BRIFING.md) okunur ([AGENTS.md](AGENTS.md)).

---

**Güncel durum** · [Rapor brifingi](RAPOR_BRIFING.md) · [F sonuçları](docs/trafo/ongorucu/README.md) · [A/D/E sonuçları](docs/dogrulama/README.md) · [Jüri paneli](README.md#jüri-paneli)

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

## Yayın sonrası panel denetimi (PR #3 · `554f27c`)

Başlangıç `30abb8e` (`240 passed`) üzerine PR #3 inceleme düzeltmeleriyle birlikte `main`'e birleştirildi (**`244 passed`**, GitHub Actions `.github/workflows/tests.yml` eklendi):

- Yakınlaştırma düğmelerinin `disabled` durumu `on_click` ile seçime eşitlendi; `Tek Oda` yakınlaştırma sıfırlama anahtar uyuşmazlığı giderildi. Yönetim grafiğinde yakınlaştırma artık seçili 15 dk pencereyi görünür tutar (`focus`).
- Bölüm sıfırlama varsayılan görünüm ve seçicileri (`2a_room`, `2a_minute`, `room_minute`, `room_case`) açık varsayılan değerlerle geri yükler.
- Kapalı karar günlüğü artık tablo hazırlamaz (`on_change="rerun"`). CSV çıktıları son başarılı koşunun profil ve ayarlarını tutarlı Türkçe sütunlarla (`dış_hava_alt_c`, `dış_hava_üst_c`, `tohum`, `hedef_oranı`, `tahmin_sapması`, vb.) içerir.
- Tek Oda girişinde kararsız ileri Euler adımı (`Δt/(RC) ≥ 2`) simülasyon başlamadan bildirilir. Tekrarlı sekme üst başlığı kaldırıldı. Motor ve deney parametreleri değişmedi.

## Sıradaki iş ve açık kararlar

Bu başlık eski bir oturum notuydu. 2C, 100 oda ölçeği ve sanal trafo sonradan tamamlandı. Güncel açık işler:

- Rapor metni [RAPOR_BRIFING.md](RAPOR_BRIFING.md) kaydına göre yazılır. Yeni algoritma turu rapor taslağı için şart değildir.
- Fiziksel tablet ve Streamlit Community Cloud son denetimi kayıtlı değil.
- Kol C, `%60/%90` doluluk, dinamik dönüş alt deneyi ve gerçek Antalya TMYx EPW açık.
- Yeni kural denenirse `101–110` ve `201–220` yerine yeni tohum gerekir.

[Yol haritası](docs/09-gelistirme-yol-haritasi.md) · [HARITA.md](HARITA.md) · [AGENTS.md](AGENTS.md) · [RAPOR_BRIFING.md](RAPOR_BRIFING.md)


## E kalibrasyonu ve 10 test tohumundan türetilen 810 test koşulu

E için dönüş marjı 0,06 × tahmini tepe, dönüş skoru ağırlığı 0,8, eşzamanlı bitiş cezası 2,0 ve olay içi pay -0,015 × tahmini tepe seçildi. Seçim yalnız 25 odalı 60 geliştirme koşuluyla yapıldı. Sabit E ile test kümesinde 810, geliştirme kümesinde 90 karşılaştırma yeniden üretildi.

| 810 test koşulu | Eski E | Kalibre E |
|---|---:|---:|
| Hedefe uyan pencere (E) | 0 / 6480 | 348 / 6480 |
| Olay azaltımı A−E, ortalama (kW) | 0,117 | 0,528 |
| Dönüş ek piki E, ortalama (kW) | 0,893 | 2,663 |
| Dönüş ek piki D, ortalama (kW) | 11,239 | 11,239 |
| Günlük 15 dk tepe E, ortalama (kW) | 40,837 | 42,304 |
| Günlük 15 dk tepe A, ortalama (kW) | 40,675 | 40,675 |
| Günlük tepe E−A, ortalama (kW) | 0,162 | 1,630 |
| Günlük tepe E−A, düştü / aynı / arttı | 126 / 252 / 432 | 0 / 0 / 810 |
| En yüksek E konfor ihlali (°C·dk) | 0,000 | 0,000 |

[Kalibrasyon ve doğrulama sonuçları](docs/dogrulama/README.md).

## Tur 2 · Aşama 2C bileşen analizi ve 500 kVA sanal trafo

Sabitlenmiş `A`, `D` ve `E` davranışları korunarak (`src/tek_oda/`, `app/` ve `E` parametrelerine dokunulmadan) iki yeni deney betiği eklendi ve çalıştırıldı. Eksik kollar, eşleştirme uyuşmazlıkları, sonlu olmayan değerler ve eksik zaman serileri her iki betiğin çalışma zamanı doğrulamalarıyla denetlenmiştir. *(PR #6 sonrası `E` bitiş/kazanç temizliğiyle her iki deney yeniden üretilmiş ve sayılar güncellenmiştir.)*

### 1. Aşama 2C — Altı kollu bileşen analizi (`python -m otel.ablation`)

- **Kurulum:** 25 oda, %80 doluluk, dolu odalarda %100 izin, `27–37 °C` ve `29–40 °C`, geliştirme tohumları `1–10`, `%5 / %10 / %15` hedefleri → `60` eşleştirilmiş blok × `6` kol (`A`, `B-rastgele`, `D-adalet`, `D-dönüş`, `D`, `E`) = **360 koşu satırı** ([rapor](docs/kucuk-otel/2c/README.md), `docs/kucuk-otel/2c/`). Aynı 10 tohum tekrarlandığından 60 blok bağımsız örneklem değildir.
- **Temel bulgular:**
  - `D − B-rastgele`: Birleşik sıralama 60 bloğun 39'unda `B-rastgele`'den daha az azaltım (`−0,021 kW`), 42 blokta daha yüksek günlük 15 dk tepe (`+0,069 kW`) verdi; yalnız %5 hedefinde dönüş ek pikini (`−0,146 kW`) ve `P90−P10`'u hafifçe iyileştirdi.
  - `D − (D-adalet)`: 43/60 blokta (`%10`'da 17/20, `%15`'te 19/20) sonuç birebir aynıdır; yüksek hedeflerde zorunlu 15 dk dinlenme zaten baskındır.
  - `D − (D-dönüş)`: `D`'nin 14.30–14.40 arası dar kademeli dönüşü ortak 14.30 bitişine göre 51/60 blokta günlük 15 dk tepeyi artırdı (`+0,243 kW`) ve 40/60 blokta olay azaltımını düşürdü (`−0,040 kW`).
  - `E − D` (yöntem paketi): `E` dönüş ek pikini (`4,804 → 1,166 kW`, 60/60) ve günlük 15 dk tepeyi (`21,542 → 18,291 kW`, 60/60) sertçe düşürür; ancak ortalama yalnızca `5,00` komut (`73,9 oda-dk`) verdiği için olay azaltımı `0,670 → 0,232 kW`'a düşer, `%10/%15` hedeflerinde `0 / 320` isabet alır, üst %10 yük payı `%12,67 → %40,63`'e çıkar ve 60/60 blokta günlük tepe `A`'dan yüksektir (`E − A = +0,632 kW`). Konfor ihlali tüm 360 koşuda `0,000 °C·dk`'dır.

### 2. 500 kVA sanal trafo yansıması (`python -m otel.transformer`)

- **Kurulum:** 100 oda, %80 doluluk, dolu odalarda %100 izin, `40,0 kW` klima dışı taban yük, `27–37 °C` ve `29–40 °C`, `101–110` tohumları, `%10` hedef, `A / D / E` → **60 otel serisi** iki dış yükle (`Bₜ = 400 kW` ana senaryo ve `Bₜ = 420 kW` stres senaryosu) değerlendirilerek **120 trafo değerlendirmesi** üretildi ([rapor](docs/trafo/README.md), `docs/trafo/`). `101–110` tohumları daha önce `docs/dogrulama/` turunda kullanıldığından yeni bağımsız doğrulama değildir.
- **Temel bulgular:**
  - **Ana senaryo (`400 kW`):** `A` kolunda 500 kVA (`475 kW`) anma sınırı hiç aşılmaz (`0/20`). `D` kolu dönüş piki nedeniyle **20/20 koşuda yeni anma aşımı** yaratır (15 dk ort. maks. `485,89 kW` / `%102,29`, `4,369 kWh`; dakikalık `40,50 dk`, `4,789 kWh`). `E` bunu `D`'ye göre sertçe azaltır (`E − D`: `−12,62 kW` tepe, `−4,339 kWh` 15 dk anma aşımı), ancak `A`'ya göre sıfır değildir (15 dk `5/20` koşuda `0,030 kWh`, dakikalık `10/20` koşuda `6,90 dk` / `0,113 kWh`). Plan tavanında (`451,25 kW`) günlük toplam aşım enerjisi hemen hemen değişmez (`D − A = −0,139 kWh`, `E − A = +0,030 kWh`); aşım yönetimden dönüşe taşınır.
  - **Stres senaryosu (`420 kW`):** Plan tavanı tüm gün aşılır (`96/96` pencere, `1.440/1.440` dk); taban açığı tek başına `6,75–10,75 kW` (ort. `8,77 kW`, `210,37 kWh/gün`). Anma sınırında `D` tepeyi `505,89 kW` (`%106,50`) düzeyine çıkarırken `E` `493,27 kW`'ta (`%103,85`) tutar; günlük net aşım enerjisi her iki kolda da `A`'dan hafifçe yüksektir (`D +0,013`, `E +0,057 kWh`).

### Açık kalan noktalar

Bu alt başlık 2C ve sabit yüklü trafo turunun notudur. Sonraki F deneyi [üst bölümde](#faz-1--f-ve-sanal-trafo) ve [RAPOR_BRIFING.md](RAPOR_BRIFING.md) içindedir.

- `E` yönteminin dönüş pikini bastırırken olay azaltımını (`%1,32`) aşırı kısması ve `D`'nin `14.30–14.40` kademelendirmesinin yetersiz kalması kayıtlıdır. F bu boşluğu günlük aşım hedefinde kapatmadı.
- Önceki kayıtlardaki "810 bağımsız test" ifadesi gerçekte `10` benzersiz tohumun (`101–110`) 3 ölçek × 3 profil × 3 hedef × 3 sapma çarpımıdır; raporlarda koşu sayısı ile bağımsız tohum sayısı ayrı tutulmalıdır.
- Sabit dış yük ve sabit `PF = 0,95` varsayımı nedeniyle trafo sıcaklığı, gerilim düşümü, gerçek saha ölçümü veya kesinti önleme iddiası kapsam dışındadır. F deneyi değişken dış yük ekler; saha ve kesinti iddiası yine kapsam dışındadır.
- `C` kolu, gerçek Antalya TMYx EPW verisi ve fiziksel tablet testi açık kalmaktadır.

## Jüri paneli tek ekran yeniden tasarımı

Başlangıç `a09ddfb` üzerinde tam paket `261 passed`, `1 failed` idi. Başarısız test `tests/test_rebound.py::test_calendar_against_direct_projection` motor tarafındadır (`ReboundDispatcher` komut üretmedi); bu turda motor ve o test değiştirilmedi.

Panel `app/` içinde tek ekrana alındı. `src/tek_oda/` ve `src/otel/` aynı kaldı. `calculate()` eski motor eşleşme testleri için duruyor; panel `jury_run()` çağırır. Kurulu Streamlit `1.69.0` içinde `st.card` ve `st.echarts_chart` vardır; yedek bileşen gerekmedi. Özel CSS yaması kaldırıldı; tema `.streamlit/config.toml` içindedir.

- Açılışta grafik/tablo yoktur. **Simülasyonu başlat** 1 odada laboratuvarı, 2–99 odada A/D/E karşılaştırmasını çalıştırır. 100 odada F de çalışır. Bu madde tek ekran turunun notudur; sonraki F paneli üst bölümde kayıtlıdır. Taslak ayar son başarılı koşuyu silmez.
- Dört özet kartı, güç karşılaştırması, 300 px konfor grafiği ve kapalı bilimsel çekmece vardır. CSV UTF-8 BOM / `;` / `,` kullanır. PNG Matplotlib ile çevrimdışıdır.
- AppTest açılış, 1 oda, taslak uyarı, önbellek ve günlük kolunu kapsar. Playwright ile `768×1024`, `1024×768` ve `1440×900` boyutlarında 1 / 25 / 100 oda koşuları 0 yatay taşma ve 0 konsol hatası verdi.
- Bu turun sonunda tam paket `260 passed`, aynı `1 failed` (`test_calendar_against_direct_projection`). Geçen test sayısındaki düşüş, eski üç sekmeli arayüz testlerinin yeni akış testleriyle değişmesindendir; motor testi silinmedi veya gevşetilmedi.

## Uçtan uca son denetim ve PR #6 sonrası çıktı yenilemesi

1. **`main` kesin hata düzeltmeleri (`f515fee`):** `Config` ve `HotelConfig` içine `2·R·C > Δt` ileri Euler kararlılık kontrolü eklendi; kırık `test_calendar_against_direct_projection` testi düzeltildi; ilk KPI kartındaki yanıltıcı yeşil ok kapatıldı; `docs/parametreler.md` ve `PROJECT_STATE.md` kodla eşitlendi (**`264 passed`, `0 failed`**).
2. **PR #6 birleştirmesi (`271e834`) ve deney/belge eşitlemesi:** PR #6 (`src/otel/rebound.py` içinde 15 dk sınırını aşan sahte planlanan bitişlerin kaldırılması ve olay dışı kazancın elenmesi, ölü `app/panel.css` ile kullanılmayan `plotly` bağımlılığının silinmesi, panelde 1 oda `qi`/`solar_peak` girdileri, `A/D` günlük tepeleri, `D` konfor eğrisi ve 1 oda güç PNG indirmesi) birleştirildikten sonra etkilenen `docs/dogrulama/`, `docs/kucuk-otel/2c/` ve `docs/trafo/` CSV/PNG çıktıları ile ilgili raporlar ve `docs/parametreler.md` baştan üretilip güncellendi.

## Rapor ajan brifingi

Diğer ajanların aynı proje kaydından rapor yazması için [RAPOR_BRIFING.md](RAPOR_BRIFING.md) eklendi. [AGENTS.md](AGENTS.md), [README.md](README.md), [HARITA.md](HARITA.md), hipotez belgesi, kol tablosu, yol haritası, sınırlılıklar ve doğrulama giriş cümlesi bu brifinge bağlandı. Eski “2C yapılacak” ve “H2/H3 sınanacak” cümleleri güncel kayıtla değiştirildi. Motor, panel ve deney CSV’leri bu turda değişmedi. Açık iş: rapor metninin yazılması.

## Rapor · Öneriler ve kaynak denetimi

`proje.docx` içinde açık deneylere yönelik beş öneri, metinde kullanılan dokuz kaynak, ÜYZ beyanı ve Git kayıtlarına dayalı çizelge önerisi yer alıyor. Wang vd. atıfları cilt yılıyla (2025) eşleştirildi. Çizelge tarihleri ekip günlüğüyle, araç sürümleri ve erişim tarihleri kullanım kayıtlarıyla karşılaştırılmalı. Başvuru öncesi öğrenci ekibi son metni ve atıfları doğrulamalı. Özet, Amaç ve Giriş eklendikten sonra sayfa sınırı yeniden kontrol edilmeli.

## Rapor · nihai metin düzenlemesi · 30 Aralık 2026

`proje.docx` içine Özet, Amaç ve Giriş yazıldı. Proje başlığı eklendi. Yöntem, Bulgular, Sonuç ve Tartışma, Öneriler, tablolar ve ekler kayıtlı sonuçlarla tutarlı hâle getirildi. Taslak etiketleri akademik model kabulü diline çevrildi. Sayılar değiştirilmedi. C kolu, %60/%90 doluluk, dinamik geri dönüş, TMYx ve saha kalibrasyonu koşulmadığı için tamamlanmış deney gibi yazılmadı. Metinde atıf yapılan Efron (1979) kaynakçaya eklendi. PDF önizlemesinde belge 22 sayfadır; şablon sınırı 20 sayfadır. Proje ana alanı ve tematik alanı ekip tarafından doldurulmalıdır. Öğrenci ve danışman son metin denetimi açıktır.

