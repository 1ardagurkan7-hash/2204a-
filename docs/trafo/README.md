# 100 Odalı Otelin 500 kVA Sanal Trafo Üzerindeki Yük Yansıması

Bu klasör, 100 odalı tek otelin sabitlenmiş `A`, `D` ve `E` çalışma serilerinin 500 kVA'lık bir sanal dağıtım trafosu üzerindeki toplam yük, yüklenme yüzdesi ve aşım enerjisi etkilerini inceleyen deneyin çıktılarını içerir.

## 1. Deney Kurulumu ve Çalışma Sınırları

- **Komut:** `python -m otel.transformer` (`src/otel/transformer.py`)
- **Otel yapılandırması:** `100` oda, `%80` doluluk (`80` dolu, `20` boş), dolu odalarda `%100` izin (`80` izinli), klima dışı taban yük `40,0 kW` (`±%5` gürültü). Bu değerler `docs/dogrulama/README.md` ve `docs/parametreler.md` içindeki 100 oda deney kaydıyla birebir eşleşir; sonuçlar bu doluluk/izin koşuluyla sınırlıdır.
- **Senaryo kapsamı ve örneklem dürüstlüğü:** İki dış hava profili (`27–37 °C`, `29–40 °C`), `101–110` tohumları, `%10` toplam otel azaltım hedefi (`outdoor_offset_c = 0,0`) ve üç kol (`A`, `D`, `E`). `2 profil × 10 tohum × 3 kol = 60` otel serisi **bir kez** simüle edilmiş, aynı 60 seri iki dış yük (`Bₜ = 400 kW` ve `Bₜ = 420 kW`) ile değerlendirilerek toplam **120 trafo değerlendirmesi** (`1.440` dönem × çözünürlük × eşik satırı) üretilmiştir. `101–110` tohumları daha önce `docs/dogrulama/` turunda kullanıldığından bu deney **yeni bağımsız doğrulama olarak sunulmamaktadır**; mevcut sabit `A/D/E` otel davranışının trafoya yansımasını ölçer (yeniden kalibrasyon yapılmamıştır).
- **Trafo modeli:**
  - $P(t) = B_t + P_{\text{otel}}(t)$ (otelin klima dışı yükü $P_{\text{otel}}(t)$ içinde olduğundan yeniden eklenmez).
  - Sabit güç faktörü $\text{PF} = 0{,}95$, görünür güç $S(t) = P(t)/\text{PF}$, yüklenme yüzdesi $100 \times S(t)/500$. Sabit PF nedeniyle kVA, kW'tan bağımsız yeni bilgi üretmez.
  - İki eşik ayrı işlenir ve **kesin büyüklük (`>`)** kullanılır (eşitlik aşım sayılmaz):
    - **Plan tavanı (%5 pay):** `475 kVA = 451,25 kW` (`plan_451_25kw`).
    - **Anma sınırı:** `500 kVA = 475,0 kW` (`anma_475kw`).
- **Dönem ve çözünürlük ayrımı:**
  - Dönemler: **günlük** `[00.00, 24.00)` (1.440 dk / 96 pencere), **yönetim** `[12.30, 14.30)` (120 dk / 8 pencere) ve **dönüş** `[14.30, 16.30)` (120 dk / 8 pencere).
  - Çözünürlükler: **dakikalık** (`1/60` saat adımlı, gerçek aşım süresi `exceed_duration_min`) ve **sabit 15 dk ortalama** (önce 15 dk ortalama alınıp sonra eşik uygulanır, `0,25` saat adımlı; `pencere sayısı × 15` değeri `exceed_window_span_min` olarak ayrı etiketlenmiştir ve gerçek dakikalık aşım süresi yerine kullanılmaz).
  - Aşım enerjisi: $\sum \max(0, P - P_{\text{eşik}}) \cdot \Delta t_{\text{saat}}$.

---

## 2. Ana Senaryo (`Bₜ = 400 kW`, 20 Profil-Tohum Bloğu Ortalaması)

Dış yük `400 kW` iken otel için kalan plan bütçesi `51,25 kW`'tır (`40 kW` klima dışı yükte klima payı `11,25 kW`). Bu aritmetik, hedefin gerçekleşeceğini garanti etmez; sıcak öğleden sonra saatlerinde 100 odalı otel zaten `~70 kW` çekmektedir.

### 2.1 Plan Tavanı (`451,25 kW` / `475 kVA`)

| Çözünürlük | Dönem | Kol | Maks. güç (kW) | Maks. yük (%) | Aşan koşu (/20) | Aşan adım (dk veya penc.) | En uzun kesintisiz | Maks. aşım (kW) | Aşım enerjisi (kWh) | A'ya göre net (kWh) | Yeni aşım adımı | Önlenen aşım adımı |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 15 dk ort. | Günlük | `A` | 470,49 | 99,05 | 20 | 74,00 penc. | 69,85 penc. | 19,24 | 181,170 | 0,000 | 0,00 | 0,00 |
| 15 dk ort. | Günlük | `D` | 485,89 | 102,29 | 20 | 73,85 penc. | 69,65 penc. | 34,64 | 181,031 | −0,139 | 0,25 | 0,40 |
| 15 dk ort. | Günlük | `E` | 473,27 | 99,64 | 20 | 74,05 penc. | 69,75 penc. | 22,02 | 181,200 | +0,030 | 0,10 | 0,05 |
| 15 dk ort. | Yönetim | `A` | 470,49 | 99,05 | 20 | 8,00 penc. | 8,00 penc. | 19,24 | 37,370 | 0,000 | 0,00 | 0,00 |
| 15 dk ort. | Yönetim | `D` | 472,37 | 99,45 | 20 | 8,00 penc. | 8,00 penc. | 21,12 | 31,870 | −5,500 | 0,00 | 0,00 |
| 15 dk ort. | Yönetim | `E` | 470,49 | 99,05 | 20 | 8,00 penc. | 8,00 penc. | 19,24 | 35,511 | −1,860 | 0,00 | 0,00 |
| 15 dk ort. | Dönüş | `A` | 469,09 | 98,76 | 20 | 8,00 penc. | 8,00 penc. | 17,84 | 31,556 | 0,000 | 0,00 | 0,00 |
| 15 dk ort. | Dönüş | `D` | 485,89 | 102,29 | 20 | 8,00 penc. | 8,00 penc. | 34,64 | 36,590 | +5,034 | 0,00 | 0,00 |
| 15 dk ort. | Dönüş | `E` | 473,27 | 99,64 | 20 | 8,00 penc. | 8,00 penc. | 22,02 | 33,349 | +1,793 | 0,00 | 0,00 |
| Dakikalık | Günlük | `A` | 472,15 | 99,40 | 20 | 1119,80 dk | 970,25 dk | 20,90 | 182,313 | 0,000 | 0,00 | 0,00 |
| Dakikalık | Günlük | `D` | 489,29 | 103,01 | 20 | 1119,05 dk | 968,00 dk | 38,04 | 182,247 | −0,066 | 5,05 | 5,80 |
| Dakikalık | Günlük | `E` | 475,16 | 100,03 | 20 | 1120,15 dk | 967,95 dk | 23,91 | 182,358 | +0,045 | 2,10 | 1,75 |

### 2.2 Anma Sınırı (`475,0 kW` / `500 kVA`)

| Çözünürlük | Dönem | Kol | Maks. güç (kW) | Maks. yük (%) | Aşan koşu (/20) | Aşan adım (dk veya penc.) | En uzun kesintisiz | Maks. aşım (kW) | Aşım enerjisi (kWh) | A'ya göre net (kWh) | Yeni aşım adımı | Önlenen aşım adımı |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 15 dk ort. | Günlük | `A` | 470,49 | 99,05 | 0 | 0,00 penc. | 0,00 penc. | 0,00 | 0,000 | 0,000 | 0,00 | 0,00 |
| 15 dk ort. | Günlük | `D` | 485,89 | 102,29 | 20 | 2,70 penc. | 2,70 penc. | 10,89 | 4,369 | +4,369 | 2,70 | 0,00 |
| 15 dk ort. | Günlük | `E` | 473,27 | 99,64 | 5 | 0,30 penc. | 0,30 penc. | 0,10 | 0,030 | +0,030 | 0,30 | 0,00 |
| 15 dk ort. | Yönetim | `A / D / E` | 470,49 / 472,37 / 470,49 | 99,05–99,45 | 0 | 0,00 penc. | 0,00 penc. | 0,00 | 0,000 | 0,000 | 0,00 | 0,00 |
| 15 dk ort. | Dönüş | `D` | 485,89 | 102,29 | 20 | 2,70 penc. | 2,70 penc. | 10,89 | 4,369 | +4,369 | 2,70 | 0,00 |
| 15 dk ort. | Dönüş | `E` | 473,27 | 99,64 | 5 | 0,30 penc. | 0,30 penc. | 0,10 | 0,030 | +0,030 | 0,30 | 0,00 |
| Dakikalık | Günlük | `A` | 472,15 | 99,40 | 0 | 0,00 dk | 0,00 dk | 0,00 | 0,000 | 0,000 | 0,00 | 0,00 |
| Dakikalık | Günlük | `D` | 489,29 | 103,01 | 20 | 40,50 dk | 36,60 dk | 14,29 | 4,789 | +4,789 | 40,50 | 0,00 |
| Dakikalık | Günlük | `E` | 475,16 | 100,03 | 10 | 6,90 dk | 2,55 dk | 0,96 | 0,113 | +0,113 | 6,90 | 0,00 |
| Dakikalık | Yönetim | `D` | 476,23 | 100,26 | 18 | 3,35 dk | 2,00 dk | 1,26 | 0,046 | +0,046 | 3,35 | 0,00 |
| Dakikalık | Dönüş | `D` | 489,29 | 103,01 | 20 | 37,15 dk | 36,60 dk | 14,29 | 4,742 | +4,742 | 37,15 | 0,00 |
| Dakikalık | Dönüş | `E` | 475,16 | 100,03 | 10 | 6,70 dk | 2,55 dk | 0,96 | 0,112 | +0,112 | 6,70 | 0,00 |

**Ana senaryo yorumu:**
- `A` kolunda 500 kVA (`475 kW`) anma sınırı **hiç aşılmamaktadır** (`0 / 20` koşu, hem dakikalık hem 15 dk ortalamada).
- `D` kolu, yönetim sırasındaki `−5,500 kWh` azaltımın neredeyse tamamını dönüş dönemine (`+5,034 kWh`) taşıdığı için **20 / 20 koşuda yeni anma sınırı aşımı yaratmaktadır** (15 dk ortalamada `2,70` pencere / `4,369 kWh`; dakikalıkta `40,50` gerçek dakika / `4,789 kWh`, maks. `%103,01`).
- `E` kolu, `D`'ye göre bu yeni anma aşımını sertçe azaltır (`E − D`: 15 dk ortalamada `−12,62 kW` tepe, `−4,339 kWh` aşım; dakikalıkta `−14,13 kW` tepe, `−4,676 kWh` ve `−33,60` dk). Ancak **`E` de `A`'ya kıyasla sıfır aşım üretememiştir**: özellikle sıcak `29–40 °C` profilinde dönüşte 15 dk ortalamada `5 / 20` koşuda (`0,30` pencere, `0,030 kWh`), dakikalıkta `10 / 20` koşuda (`6,90` gerçek dakika, `0,113 kWh`) yeni anma aşımı oluşturmuştur.
- Plan tavanında (`451,25 kW`) günlük toplam aşım enerjisi belirgin biçimde azalmamıştır (`D − A = −0,139 kWh`, `E − A = +0,030 kWh`); aşım esas olarak yönetim saatlerinden dönüş saatlerine **taşınmıştır**.

---

## 3. Stres Senaryosu (`Bₜ = 420 kW`, 20 Profil-Tohum Bloğu Ortalaması)

Bu senaryo ana başarı oranına katılmaz; otel bütçesi `31,25 kW`'tır ve klima dışı yük (`~40 kW`) tek başına plan tavanını aşar.

### 3.1 Taban Açığı (`max(0, Bₜ + P_klima_dışı(t) − 451,25)`)

Gürültülü klima dışı yük nedeniyle taban açığı sabit `8,75 kW` değildir; dakikalık ve 15 dk ortalamada gerçek değerler:

| Dönem | Çözünürlük | Taban açığı min (kW) | Taban açığı ort. (kW) | Taban açığı maks. (kW) | Taban açığı enerjisi (kWh) | Gerçek aşım enerjisi (`A`, kWh) | Taban üzeri aşım (`A`, kWh) |
|---|---|---:|---:|---:|---:|---:|---:|
| Günlük | Dakikalık | 6,754 | 8,765 | 10,747 | 210,367 | 651,123 | 440,755 |
| Günlük | 15 dk ort. | 8,059 | 8,765 | 9,530 | 210,367 | 651,123 | 440,755 |
| Yönetim | Dakikalık | 6,783 | 8,729 | 10,712 | 17,457 | 77,370 | 59,913 |
| Dönüş | Dakikalık | 6,770 | 8,771 | 10,709 | 17,542 | 71,556 | 54,014 |

> **Uyarı:** Gerçek açığın taban üzerindeki kısmı (`440,755 kWh/gün`) bütünüyle kontrol edilebilir değildir; misafir konfor sınırları, +1 °C komut tavanı, 15 dk dinlenme kuralı ve yönetim dışındaki saatler nedeniyle bu payın yalnızca küçük bir bölümü yönetilebilir.

### 3.2 Stres Senaryosu Aşım Özeti (`451,25 kW` ve `475,0 kW`)

| Eşik | Çözünürlük | Dönem | Kol | Maks. güç (kW) | Maks. yük (%) | Aşan adım (dk veya penc.) | Maks. aşım (kW) | Aşım enerjisi (kWh) | A'ya göre net (kWh) | Yeni / Önlenen adım |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Plan 451,25 kW | 15 dk ort. | Günlük | `A` | 490,49 | 103,26 | 96,0 penc. | 39,24 | 651,123 | 0,000 | 0,0 / 0,0 |
| Plan 451,25 kW | 15 dk ort. | Günlük | `D` | 505,89 | 106,50 | 96,0 penc. | 54,64 | 651,150 | +0,027 | 0,0 / 0,0 |
| Plan 451,25 kW | 15 dk ort. | Günlük | `E` | 493,27 | 103,85 | 96,0 penc. | 42,02 | 651,225 | +0,102 | 0,0 / 0,0 |
| Plan 451,25 kW | 15 dk ort. | Yönetim | `A / D / E` | 490,49 / 492,37 / 490,49 | 103,26–103,66 | 8,0 penc. | 39,24–41,12 | 77,37 / 71,87 / 75,51 | 0 / −5,500 / −1,860 | 0,0 / 0,0 |
| Plan 451,25 kW | 15 dk ort. | Dönüş | `A / D / E` | 489,09 / 505,89 / 493,27 | 102,97–106,50 | 8,0 penc. | 37,84–54,64 | 71,56 / 76,59 / 73,35 | 0 / +5,034 / +1,793 | 0,0 / 0,0 |
| Anma 475,0 kW | 15 dk ort. | Günlük | `A` | 490,49 | 103,26 | 57,45 penc. | 15,49 | 120,272 | 0,000 | 0,0 / 0,0 |
| Anma 475,0 kW | 15 dk ort. | Günlük | `D` | 505,89 | 106,50 | 57,85 penc. | 30,89 | 120,285 | +0,013 | 0,6 / 0,2 |
| Anma 475,0 kW | 15 dk ort. | Günlük | `E` | 493,27 | 103,85 | 57,30 penc. | 18,27 | 120,329 | +0,057 | 0,0 / 0,15 |
| Anma 475,0 kW | Dakikalık | Günlük | `A` | 492,15 | 103,61 | 870,00 dk | 17,15 | 120,862 | 0,000 | 0,0 / 0,0 |
| Anma 475,0 kW | Dakikalık | Günlük | `D` | 509,29 | 107,22 | 868,90 dk | 34,29 | 120,874 | +0,013 | 5,9 / 7,0 |
| Anma 475,0 kW | Dakikalık | Günlük | `E` | 495,16 | 104,24 | 869,15 dk | 20,16 | 120,921 | +0,059 | 0,50 / 1,35 |

---

## 4. `E − D` Eşleştirilmiş Özeti (20 Blok)

- **Yönetim dönemi (`[12.30, 14.30)`):** `E`, `D`'den daha az müdahale ettiği için yönetim içi aşım enerjisi her iki senaryoda da `D`'den `+3,641 kWh` daha yüksektir (`E` yönetim içi aşımı `D` kadar düşüremez).
- **Dönüş dönemi (`[14.30, 16.30)`):** `E`, dönüş tepe gücünü 15 dk ortalamada `−12,62 kW` (medyan `−12,77 kW`), dakikalıkta `−14,13 kW` (medyan `−14,41 kW`) düşürür; dönüş aşım enerjisini plan tavanında `−3,241 kWh`, ana senaryo anma sınırında ise 15 dk ortalamada `−4,339 kWh` (dakikalıkta `−4,630 kWh`, `−30,45` gerçek dakika) azaltır.
- **Günlük net aşım enerjisi:** Plan tavanında `E − D` günlük net farkı `+0,169 kWh` (`400 kW`) ve `+0,075 kWh` (`420 kW`) ile hafifçe `E` aleyhinedir; buna karşın ana senaryonun `475 kW` anma sınırında `E − D = −4,339 kWh` (15 dk) / `−4,676 kWh` (dakikalık) ile belirgin biçimde `E` lehinedir.

![500 kVA sanal trafo tek örnek koşul grafiği](trafo.png)

---

## 5. Sınırlılıklar

- Bu çalışma, 100 odalı tek otelin sabitlenmiş elektrik gücü serilerini sabit dış yük (`400 kW` veya `420 kW`) ve sabit güç faktörü (`0,95`) ile toplayan **birinci derece sanal trafo yansımasıdır**.
- Trafo yağ/sargı sıcaklığı, gerilim düşümü, harmonikler, dengesiz faz yükleri, dinamik güç faktörü, zamanla değişen dış mahalle yükü ve şebeke koruma röleleri modellenmemiştir.
- Bu nedenle sonuçlardan **gerçek elektrik kesintisi önleme, trafo ömrü/sıcaklık güvenliği, arıza önleme, gerçek saha başarısı veya güvenli işletme** iddiası çıkarılamaz.
- `trafo.png` grafiği önceden belirlenen tek örnek koşulu (`29–40 °C`, tohum `101`) gösterir; genel değerlendirme tüm 20 profil-tohum bloğunu içeren `ozet.csv` üzerinden yapılmalıdır.
