# Aşama 2C — Altı Kollu Bileşen (Ablasyon) Analizi

Bu klasör, 25 odalı otel modelinde hangi kontrol bileşeninin olay içi güç azaltımına, dönüş ek pikine, günlük 15 dk tepe güce, konfora ve adalet dağılımına gerçekte ne kazandırdığını ölçen Aşama 2C deneyinin çıktılarını içerir.

## 1. Deney Tasarımı ve Çalışma Sınırları

- **Komut:** `python -m otel.ablation` (`src/otel/ablation.py`)
- **Ölçek ve koşullar:** 25 oda, %80 doluluk (20 dolu, 5 boş), dolu odalarda %100 izin (20 izinli), iki dış hava profili (`27–37 °C` ve `29–40 °C`), geliştirme tohumları `1–10`, üç toplam otel azaltım hedefi (`%5`, `%10`, `%15`).
- **Koşu sayısı ve bağımsız örneklem ayrımı:** `2 profil × 10 tohum × 3 hedef = 60` eşleştirilmiş blok ve her blokta 6 kol olmak üzere toplam **360 koşu satırı** üretilmiştir (`kosular.csv`). Aynı profil ve tohumdaki müdahalesiz temel (`A`) bir kez simüle edilip üç hedefte değerlendirilmiştir; aynı 10 geliştirme tohumu iki profil ve üç hedefte tekrarlandığından bu 60 blok **60 bağımsız örneklem değildir**. Bu nedenle geliştirme kümesinde istatistiksel anlamlılık testi veya bağımsızlık iddiası kurulmamıştır.
- **Eşleştirme:** Her blokta altı kolun tamamı aynı 24 saatlik dengeleme sonunun bağımsız kopyalarıyla, aynı oda/misafir parametreleriyle, aynı dış hava ve klima dışı yük serisiyle ve aynı gürültüsüz normal tahminle başlatılmıştır. Gerçekleşmiş `A` yalnız değerlendirme aşamasında kullanılmıştır. `B-rastgele` kolu, diğer kollardan bağımsız, profil-tohum-hedef anahtarından türetilen ayrı bir tohumlu rastgele sayı akışı kullanır; kol çalışma sırası sonucu değiştirmez.
- **Sabitlenmiş davranış doğrulaması:** `D` ve `E` kolları yeniden kalibre edilmemiştir. `D` kolunun 60 blokluk çıktısı `docs/kucuk-otel/2b/kosular.csv` ile karşılaştırılmış, pencere isabetinde `0`, olay içi azaltımda ise en fazla `5×10⁻¹⁰ kW` (CSV yuvarlama mertebesi) fark görülmüştür.

### İncelenen Altı Kol

| Kol | Tanım |
|---|---|
| `A` | Mevcut müdahalesiz temel çalışma |
| `B-rastgele` | `D` ile aynı uygunluk, pozitif katkı, konfor, dinlenme, süre, hedefte durma ve dönüş kuralları; yalnız aday seçim sırası tohumlu rastgele permütasyonla değiştirilir (eski belgelerdeki sabit sıra `B` ile karıştırılmamalıdır) |
| `D-adalet` | `D` içindeki geçmiş müdahale yükü terimi kaldırılır; güç (`0,4`) ve geçen süre (`0,3`) terimlerinin göreli ağırlıkları (`4/7` ve `3/7`) korunur, zorunlu 15 dk dinlenme değişmez. Yalnız geçmiş yük terimini sınar |
| `D-dönüş` | `D`'nin 14.30 sonrasına sarkan kademeli bitişleri ortak `14.30` bitişine çevrilir; erken başlayan komutlar uzatılmaz; zorunlu korumalar ve 15 dk azami süre korunur |
| `D` | Mevcut Aşama 2B sıralı yönetim algoritması |
| `E` | Mevcut kalibre edilmiş dönüş-farkındalıklı yöntem (`ReboundDispatcher`, `post_margin=0,06`, `return_weight=0,8`, `spread_weight=2,0`, `event_margin=-0,015`). Birden çok kuralı birlikte değiştirdiğinden `E − D` farkı tek bileşen değil, bir **yöntem paketi** farkı olarak yorumlanır |

### Ölçü Tanımları ve Çıkarma Yönleri

- **Zaman aralıkları:** Yönetim dönemi `[12.30, 14.30)` (8 sabit 15 dk pencere), dönüş dönemi `[14.30, 16.30)`.
- **Yüzde tanımı:** Motor (`src/otel/paired.py`), her 15 dk pencerede `100 × (A_pencere − kol_pencere) / A_pencere` yüzdesini hesaplar ve 8 pencerenin ortalamasını alır (`window_mean_reduction_pct`). `kosular.csv` ve `ozet.csv` dosyalarında ayrıca tüm 2 saatlik olay ortalaması üzerinden `100 × (A_olay − kol_olay) / A_olay` (`overall_reduction_pct`) değeri de ayrı sütun olarak verilmiştir.
- **Sıfır payda ve müdahalesiz durum:** Toplam müdahale yükü sıfır olduğunda (`A` kolu) üst %10 yük payı (`top_share_pct`) tanımsız (`NaN`) bırakılır ve tablolarda **"müdahale yok"** olarak sunulur.
- **Eşleştirilmiş fark yönleri (`farklar.csv`):** `D − B-rastgele`, `D − (D-adalet)`, `D − (D-dönüş)` ve `E − D`. Olay içi azaltım (`reduction_kw`) ve hedef isabeti (`hits`) için **pozitif** fark sol kolun lehine; dönüş ek piki (`rebound_kw`), günlük 15 dk tepe (`day_peak_15m_kw`), konfor ihlali (`violation_c_min`) ve adalet dağılımı (`p90_p10_c`) için **negatif** fark sol kolun lehinedir.

---

## 2. Altı Kolun Genel Özeti (60 Eşleştirilmiş Blok)

| Kol | Olay ort. azaltım (kW) | Olay azaltımı (%) | Hedef isabeti (ort. /8) | Toplam isabet (/480) | Aşım (kWh) | Dönüş ek piki (kW) | Günlük 15 dk tepe (kW) | Günlük enerji (kWh) | Konfor ihlali (°C·dk) | P90−P10 (°C) | Üst %10 yük payı (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `A` | 0,000 | 0,00 | 0,00 | 0 / 480 (%0,0) | 3,470 | 0,000 | 17,659 | 350,579 | 0,000 | 0,0000 | müdahale yok |
| `B-rastgele` | 0,691 | 3,95 | 2,80 | 168 / 480 (%35,0) | 2,230 | 4,783 | 21,473 | 350,578 | 0,000 | 0,0228 | 12,62 |
| `D-adalet` | 0,679 | 3,88 | 2,78 | 167 / 480 (%34,8) | 2,253 | 4,784 | 21,525 | 350,575 | 0,000 | 0,0224 | 12,72 |
| `D-dönüş` | 0,710 | 4,05 | 2,92 | 175 / 480 (%36,5) | 2,200 | 4,782 | 21,299 | 350,582 | 0,000 | 0,0237 | 12,99 |
| `D` | 0,670 | 3,82 | 2,73 | 164 / 480 (%34,2) | 2,270 | 4,804 | 21,542 | 350,571 | 0,000 | 0,0213 | 12,67 |
| `E` | 0,232 | 1,32 | 0,50 | 30 / 480 (%6,3) | 3,021 | 1,202 | 18,325 | 350,593 | 0,000 | 0,0104 | 37,43 |

### Hedefe Göre Özet (Her Hedefte 20 Blok, 160 Pencere)

| Hedef | Kol | Azaltım (kW) | Azaltım (%) | İsabet (/160) | Dönüş ek piki (kW) | Günlük 15 dk tepe (kW) | P90−P10 (°C) | Üst %10 payı (%) | Komut sayısı | Oda-dakika | 14.30 öncesi aktif oda |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| %5 | `B-rastgele` | 0,651 | 3,72 | 92 / 160 | 4,766 | 21,504 | 0,0265 | 14,10 | 57,75 | 853,0 | 10,85 |
| %5 | `D-adalet` | 0,641 | 3,67 | 92 / 160 | 4,565 | 21,378 | 0,0257 | 14,31 | 57,15 | 842,5 | 10,50 |
| %5 | `D-dönüş` | 0,674 | 3,85 | 98 / 160 | 4,625 | 21,186 | 0,0265 | 14,52 | 56,65 | 829,3 | 9,70 |
| %5 | `D` | 0,612 | 3,50 | 89 / 160 | 4,621 | 21,426 | 0,0224 | 14,16 | 57,70 | 850,3 | 10,75 |
| %5 | `E` | 0,227 | 1,30 | 30 / 160 | 1,176 | 18,284 | 0,0104 | 39,62 | 5,10 | 76,0 | 1,80 |
| %10 | `B-rastgele` | 0,702 | 4,01 | 47 / 160 | 4,785 | 21,463 | 0,0221 | 12,23 | 66,65 | 986,0 | 10,25 |
| %10 | `D-adalet` | 0,716 | 4,09 | 46 / 160 | 4,866 | 21,535 | 0,0221 | 12,28 | 66,40 | 981,0 | 10,10 |
| %10 | `D-dönüş` | 0,762 | 4,35 | 48 / 160 | 4,929 | 21,321 | 0,0231 | 12,50 | 66,25 | 963,8 | 9,95 |
| %10 | `D` | 0,717 | 4,09 | 46 / 160 | 4,870 | 21,539 | 0,0221 | 12,28 | 66,40 | 981,3 | 10,10 |
| %10 | `E` | 0,234 | 1,34 | 0 / 160 | 1,216 | 18,346 | 0,0104 | 36,33 | 5,55 | 83,3 | 1,50 |
| %15 | `B-rastgele` | 0,721 | 4,11 | 29 / 160 | 4,797 | 21,453 | 0,0197 | 11,54 | 70,70 | 1047,0 | 11,30 |
| %15 | `D-adalet` | 0,681 | 3,88 | 29 / 160 | 4,920 | 21,661 | 0,0194 | 11,57 | 70,75 | 1043,8 | 12,15 |
| %15 | `D-dönüş` | 0,692 | 3,94 | 29 / 160 | 4,792 | 21,391 | 0,0215 | 11,96 | 70,75 | 1009,0 | 12,15 |
| %15 | `D` | 0,681 | 3,88 | 29 / 160 | 4,921 | 21,662 | 0,0194 | 11,57 | 70,75 | 1043,8 | 12,15 |
| %15 | `E` | 0,234 | 1,34 | 0 / 160 | 1,216 | 18,346 | 0,0104 | 36,33 | 5,55 | 83,3 | 1,50 |

### Komut ve Fiilî Bitiş Dağılımı (60 Blok Ortalaması)

| Kol | Komut sayısı | Toplam oda-dk | Farklı oda (/20) | 14.30 öncesi aktif oda | Bitiş < 14.30 | Bitiş = 14.30 | Bitiş = 14.35 | Bitiş = 14.40 | Bitiş > 14.40 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `B-rastgele` | 65,03 | 962,0 | 20,00 | 10,80 | 54,23 | 6,10 | 3,45 | 1,25 | 0,00 |
| `D-adalet` | 64,77 | 955,8 | 19,95 | 10,92 | 53,85 | 5,77 | 3,43 | 1,72 | 0,00 |
| `D-dönüş` | 64,55 | 934,0 | 19,65 | 10,60 | 53,95 | 10,60 | 0,00 | 0,00 | 0,00 |
| `D` | 64,95 | 958,4 | 19,95 | 11,00 | 53,95 | 5,73 | 3,47 | 1,80 | 0,00 |
| `E` | 5,40 | 80,8 | 5,40 | 1,60 | 3,80 | 1,17 | 0,00 | 0,43 | 0,00 |

---

## 3. Dört Eşleştirilmiş Bileşen Karşılaştırması (60 Blok)

Tablodaki `İ/E/K` üçlüsü sırasıyla sol kolun lehine **iyileşen / eşit / kötüleşen** blok sayılarını gösterir (konfor ihlali tüm 360 koşuda `0,000 °C·dk` olduğu için tüm karşılaştırmalarda `0/60/0` çıkmıştır).

| Karşılaştırma | Olay azaltımı (kW) ort. / med. (İ/E/K) | İsabet (/8) ort. / med. (İ/E/K) | Dönüş ek piki (kW) ort. / med. (İ/E/K) | Günlük 15 dk tepe (kW) ort. / med. (İ/E/K) | P90−P10 (°C) ort. / med. (İ/E/K) |
|---|---:|---:|---:|---:|---:|
| `D − B-rastgele` | −0,021 / −0,019 (21/0/39) | −0,07 / 0,00 (7/43/10) | +0,021 / +0,038 (27/0/33) | +0,069 / +0,100 (18/0/42) | −0,0015 / 0,0000 (12/44/4) |
| `D − (D-adalet)` | −0,009 / 0,000 (2/43/15) | −0,05 / 0,00 (1/55/4) | +0,020 / 0,000 (6/43/11) | +0,018 / 0,000 (6/43/11) | −0,0011 / 0,0000 (7/53/0) |
| `D − (D-dönüş)` | −0,040 / −0,039 (0/20/40) | −0,18 / 0,00 (0/49/11) | +0,022 / +0,008 (26/3/31) | +0,243 / +0,203 (6/3/51) | −0,0024 / −0,0003 (32/28/0) |
| `E − D` | −0,438 / −0,439 (0/0/60) | −2,23 / −2,00 (0/0/60) | −3,601 / −3,623 (60/0/0) | −3,217 / −3,217 (60/0/0) | −0,0109 / −0,0118 (43/8/9) |

![Aşama 2C altı kollu bileşen karşılaştırması](karsilastirma.png)

---

## 4. Temel Bulgular ve Ters Örnekler

1. **Birleşik sıralama (`D − B-rastgele`) beklenen üstünlüğü sağlamadı:** `D` kolu 60 bloğun 39'unda `B-rastgele`'den daha az azaltım yaptı (`−0,021 kW`), 42 blokta daha yüksek günlük 15 dk tepe üretti (`+0,069 kW`) ve 33 blokta daha yüksek dönüş ek piki verdi (`+0,021 kW`). Yalnız %5 hedefinde dönüş ek pikini azalttı (`−0,146 kW`, 15/0/5) ve `P90−P10` ölçüsünde hafif avantaj gösterdi (`−0,0041 °C`, 9/11/0). Yüksek hedeflerde (%10 ve %15) neredeyse tüm uygun odalar zaten sırayla seçildiği için birleşik sıralamanın faydası silinmekte, hatta tersine dönebilmektedir.
2. **Geçmiş yük terimi (`D − (D-adalet)`) yüksek hedeflerde etkisiz:** 60 bloğun 43'ünde sonuç birebir aynıdır (`%10` hedefinde 17/20, `%15` hedefinde 19/20 blok tamamen eşit). Terim yalnızca `%5` hedefinde `P90−P10`'u hafifçe düşürür (`−0,0034 °C`, 7/13/0), ancak bunu ortalama `−0,029 kW` daha az olay azaltımı ve `+0,055 kW` daha yüksek dönüş ek piki pahasına yapar. Zorunlu 15 dk dinlenme kuralı, yüksek hedeflerde yük dağılımını zaten baskın biçimde eşitlediğinden geçmiş yük terimi tek başına sınırlı etki üretmektedir.
3. **`D`'nin kademeli dönüşü (`D − (D-dönüş)`) günlük tepeyi düşürmedi, aksine artırdı:** `D`, ortak 14.30 bitişli `D-dönüş`'e göre 40/60 blokta daha az olay azaltımı (`−0,040 kW`), 51/60 blokta daha yüksek günlük 15 dk tepe (`+0,243 kW`) ve 31/60 blokta daha yüksek dönüş ek piki (`+0,022 kW`) verdi. Bitiş dağılımı olası açıklamayı göstermektedir: `D`'deki komutların ortalama `53,95 / 64,95`'i (%83,1) zaten 14.30'dan önce 15 dk azami süre sınırıyla sonlanmakta, 14.30 öncesinde ortalama `11,0` oda aktif kalmaktadır. Bu 11 odanın `5,73`'ü 14.30'da, `3,47`'si 14.35'te, `1,80`'i 14.40'ta serbest kalmaktadır; yani kademelendirme yalnızca 10 dakikalık dar bir pencereye (`14.30–14.40`) yayılmakta, bu nedenle tüm toparlanma enerjisi hâlâ aynı `[14.30, 14.45)` sabit 15 dk penceresine yığılmakta ve önceki komutların 5–10 dk daha uzun/farklı fazda bitmesi yeni çakışmalara yol açabilmektedir.
4. **`E` yöntemi (`E − D`) dönüş pikini sertçe düşürürken olay azaltımını ve hedef isabetini ciddi biçimde feda ediyor:**
   - **Olumlu yön:** `E`, 60/60 blokta dönüş ek pikini (`−3,601 kW`, ortalama `4,804 → 1,202 kW`) ve günlük 15 dk tepeyi (`−3,217 kW`, `21,542 → 18,325 kW`) düşürdü; konfor ihlali `0,000 °C·dk` kaldı.
   - **Olumsuz ve kritik bulgu:** `E`, ortalama yalnızca **5,40 komut** (`80,8 oda-dk`, `5,40` farklı oda) vererek `D`'nin `64,95` komutunun (`958,4 oda-dk`) onda birinden az müdahale etmiştir. Bu nedenle olay içi azaltım 60/60 blokta gerilemiş (`0,670 → 0,232 kW`, `%3,82 → %1,32`), `%10` ve `%15` hedeflerinde **0 / 320 pencere isabeti** elde edilmiş, `%5` hedefinde ise yalnızca **30 / 160** pencere tutturulmuştur.
   - **Adalet uyarısı:** `E`'nin `P90−P10` değeri (`0,0104 °C`) `D`'den (`0,0213 °C`) küçük görünse de bu üstünlük değildir; `E` odaların çoğuna hiç dokunmadığı için üst %10 yük payı `%12,67`'den **`%37,43`'e** fırlamıştır. Yani az sayıdaki oda tüm yükü taşımaktadır.
   - **Günlük tepe uyarısı (`E − A`):** `E`, `D`'den çok daha düşük günlük tepe verse de 60/60 blokta müdahalesiz `A` temelinden hâlâ yüksektir (`E − A` ortalama `+0,666 kW`, aralık `[+0,530, +0,785] kW`). Ayrıca `E`'de 2/60 blokta 14.30 öncesinde aktif oda sayısı `0` olduğundan, bu iki blok dönüş kademelendirmesi hakkında sınırlı bilgi vermektedir.
5. **Hedef kaçırılan bloklar ve fiziksel tavan:** 25 odalı otelde klima dışı yük sabit ~`10 kW`, klima yükü ise olay sırasında ortalama ~`7,5 kW`'tır. Hiçbir kol hiçbir blokta `%4,90`'ın üzerinde olay azaltımına ulaşamamıştır (`D-dönüş` en yüksek `%4,90`, `D` en yüksek `%4,59`, `E` en yüksek `%1,41`). Dolayısıyla `%10` ve `%15` toplam otel azaltım hedefleri 25 odalı bu kurulumda yalnızca tahmin hatasından değil, +1 °C konfor ve 15 dk dinlenme sınırları altında **fiziksel olarak da ulaşılamaz** düzeydedir.

## 5. Dosyalar

- `kosular.csv`: 360 koşu satırı, tüm olay, dönüş, günlük, konfor, adalet ve komut/bitiş dağılımı ölçüleri.
- `ozet.csv`: Profil × hedef × kol, hedef × kol ve genel özet (60 satır).
- `farklar.csv`: 4 eşleştirilmiş karşılaştırma × 60 blok = 240 satır.
- `karsilastirma.png`: Altı kolun olay azaltımı, dönüş ek piki, günlük 15 dk tepe ve adalet (`P90−P10`) dağılımları.
