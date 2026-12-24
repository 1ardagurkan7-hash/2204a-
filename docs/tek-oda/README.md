# İlk tek oda deneyinin sonuçları

Her profil için 24 saat normal dengelemenin ardından eşleştirilmiş 24 saatlik kollar (`Normal`, `I · 15 dk`, `Stres · 60 dk`) ve konfor korumalı senaryolar (`m = 0,3 °C`, `m = 0,0 °C`) 1 dakikalık fizik adımıyla ölçüldü. Güç farkının işareti `müdahaleli − normal`'dir. Ana amaç elektriksel aşırı yüklenmeyi (güç zirvesini) azaltmaktır; günlük enerji tüketimindeki küçük artışlar aşağıda açıkça raporlanır.

## Ana deney · Enerji, ikincil pik ve konfor

| Dış hava | Kol | Komut ort. ΔkW | Ertelenen kWh | Dönüş zirve ek kW | Dönüş 120 dk pozitif kWh | Dönüş 120 dk net kWh | Günlük ΔkWh | Maks. ΔT (°C) | Konfor ihlali (dk) | Kompresör kapalı / kısılı (dk) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 27–37 °C | I (15 dk) | −0,3399 | 0,0850 | 0,2178 | 0,1300 | 0,0787 | +0,0061 | +0,517 | 0 | 15 / 0 |
| 27–37 °C | Stres (60 dk) | −0,2234 | 0,2234 | 0,5752 | 0,4029 | 0,2082 | +0,0953 | +1,531 | 37 | 46 / 2 |
| 29–40 °C | I (15 dk) | −0,3801 | 0,0950 | 0,2447 | 0,1459 | 0,0878 | +0,0017 | +0,568 | 0 | 15 / 0 |
| 29–40 °C | Stres (60 dk) | −0,2065 | 0,2065 | 0,5522 | 0,3769 | 0,1827 | +0,0041 | +1,538 | 38 | 41 / 2 |

**Temel bulgular:**
- **Kompresör davranışı:** `I` (15 dk) komutunda `+1 °C` ayar yükseltmesi alt termostat bandını (`−0,5 °C`) aştığı için kompresör 15 dakikanın tamamında kapanmaktadır (`15 / 0 dk`). Bu rejimde müdahale fiilen aç-kapa yük kesintisine eşdeğerdir; sürekli inverter kısılması ancak ayar farkı banttan küçükken (`Δu < b`) gözlenir.
- **Enerji kaydırma vs. net fark:** 15 dk komutta 120 dakikalık *pozitif* ek tüketim (`0,130–0,146 kWh`) ertelenen enerjiden (`0,085–0,095 kWh`) büyüktür; ancak PI salınımında normalin altına düşülen anlar da katıldığında 120 dk *net* dönüş farkı (`0,079–0,088 kWh`) ertelenen enerjiye yakındır. Günlük toplam tüketim hafif artar (`+0,0017` ile `+0,0061 kWh`, yani `+%0,03–+%0,12`).

## Konfor korumalı senaryo (60 dk pencere, erken sonlandırma)

60 dakikalık stres testinde ayar `24 °C` iken termostat üst bandı (`+0,5 °C`) nedeniyle oda `24,53–24,54 °C`'ye çıkıp `24 °C` konfor sınırını `37–38 dk` aşmaktadır. Erken sonlandırma eklendiğinde sonuçlar şöyledir ([ham veri](korumali.csv)):

| Dış hava | Senaryo | Gerçek komut (dk) | Ertelenen kWh | Dönüş zirve ek kW | Dönüş net kWh | Günlük ΔkWh | Maks. T (°C) | Komut sonrası artış (°C) | Konfor ihlali (dk) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 27–37 °C | Korumalı (`m = 0,3 °C`) | 21 | 0,1187 | 0,2969 | 0,1097 | +0,0189 | 23,717 | +0,0077 | 0 |
| 27–37 °C | Korumalı (`m = 0,0 °C`) | 30 | 0,1689 | 0,4139 | 0,1662 | +0,0272 | 24,013 | +0,0055 | 3 |
| 29–40 °C | Korumalı (`m = 0,3 °C`) | 19 | 0,1202 | 0,3036 | 0,1109 | +0,0019 | 23,730 | +0,0114 | 0 |
| 29–40 °C | Korumalı (`m = 0,0 °C`) | 27 | 0,1704 | 0,4200 | 0,1565 | +0,0019 | 24,026 | +0,0089 | 4 |

Güvenlik payı sıfırken (`m = 0,0 °C`) komut kaldırıldıktan sonra kompresör tepki gecikmesi (`τ = 3 dk`) yüzünden sıcaklık `+0,006` ile `+0,009 °C` daha artarak `3–4 dk` ihlal üretir. `m = 0,3 °C` payı ihlali tamamen sıfırlar ve stres testine göre geri dönüş zirvesini neredeyse yarıya (`0,575 → 0,297 kW`) indirir.

## Analitik doğrulama ve sayısal geçiş

Sabit dış koşullarda (`Tₐ = 35 °C`, `Qₛ = 0,4 kW`, 4 saat) ileri Euler çözümü SymPy ile türetilen bağımsız 1R1C analitik çözümüyle karşılaştırıldı ([ham veri](analitik.csv)):

| Senaryo | Adım `Δt` | Euler son (°C) | Analitik son (°C) | Maks. mutlak hata (°C) | Yakınsama oranı (`60s / 10s`) |
|---|---:|---:|---:|---:|---:|
| Serbest ısınma (`Q = 0`) | 60 sn | 30,055654 | 30,051662 | 0,003992 | — |
| Serbest ısınma (`Q = 0`) | 10 sn | 30,052327 | 30,051662 | 0,000665 | 6,00 |
| Sabit soğutma (`Q = 1,5 kW`) | 60 sn | 21,232418 | 21,234549 | 0,002132 | — |
| Sabit soğutma (`Q = 1,5 kW`) | 10 sn | 21,234194 | 21,234549 | 0,000355 | 6,00 |

Sayısal geçiş ölçütleri (kodun ayrık tutarlılığı; gerçek saha doğrulaması değildir):

| Ölçüt | Gözlenen en büyük değer | Eşik |
|---|---:|---:|
| Dengeleme bağımsızken `εᵀ` | 0,000834 °C | <0,05 °C |
| Dengeleme bağımsızken `εᵂ` | %0,000226 | <%1 |
| Ortak deney başlangıcında `εᵀ` | 0,000834 °C | <0,05 °C |
| Ortak deney başlangıcında `εᵂ` | %0,000680 | <%1 |
| Bağımsız koşularda `εᴱ` | %1,28×10⁻¹³ altında | <%0,1 |

Sayaç birim testinde `12 kW × 0,25 saat = 3 kWh` doğrulanmıştır. [Doğrulama düzeyleri](../07-veri-ve-model-dogrulama.md) · [Ham özet CSV](ozet.csv)

## Duyarlılık analizi

27–37 °C profilinde 6 parametrenin (`C`, `R`, `Kₚ`, `Tᵢ`, `COP`, `b`) tek yönlü taraması yapıldı ([tam tablo](duyarlilik.csv)):

- **En büyük fiziksel etki — Isıl kapasite `C`:** `C = 0,10 kWh/K` (hafif oda) olduğunda oda `5,87 dk`'da `24 °C`'ye ulaşır ve 15 dk `I` komutunda bile `12 dk` konfor ihlali oluşur (`C = 0,5`'te `29,76 dk`, `C = 1,5`'te 60 dk boyunca hiç ulaşılmaz).
- **İkincil pikte PI ayarının payı (`Kₚ`, `Tᵢ`):** `I` (15 dk) kolunda ertelenen enerji neredeyse sabit (`~0,085 kWh`) kalırken `Kₚ` `0,5 → 2,0 kW/K` arttığında geri dönüş zirvesi `0,141 → 0,354 kW` (**2,5 kat**), `Tᵢ` `60 → 10 dk` düştüğünde `0,170 → 0,303 kW` (**+%78**) yükselir. Dolayısıyla ikincil pik büyüklüğü yalnızca oda fiziğine değil, güçlü biçimde PI kontrolcü ayarına bağlıdır.
- **COP ve termostat bandı `b`:** `COP` (`2,5 → 4,0`) elektriksel güç ve enerjiyi ters orantılı ölçeklerken sıcaklığı değiştirmez. Stres testinde maks. sıcaklık sapması neredeyse birebir `1 + b` (`1,28`, `1,53`, `1,78 °C`) olarak izlenir.

![Duyarlılık analizi · Geri dönüş zirvesi](duyarlilik.png)

## Zaman serisi grafikleri

Dikey çizgiler 14.00 komut başlangıcını ve 14.15 ile 15.00 bitişlerini, kırmızı yatay çizgi `24 °C` konfor üst sınırını gösterir.

![27–37 °C profilinde sıcaklık ve güç](27-37.png)

![29–40 °C profilinde sıcaklık ve güç](29-40.png)
