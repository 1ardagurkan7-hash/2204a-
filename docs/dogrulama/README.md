# Dönüş yükü ve günlük tepe

E, bağımsız tohumlarla yapılan 810 karşılaştırmanın tamamında D’nin dönüş ek pikini düşürdü. E’nin günlük tepe gücü A’ya göre 126 koşulda düştü, 252 koşulda eşit kaldı ve 432 koşulda yükseldi.

## Eşleştirilmiş sonuçlar

Güçler kW cinsinden aritmetik ortalamalardır. Her satırda A, D ve E aynı oda ve cihaz durumlarından başlar, aynı dış yükü ve havayı görür. Dönüş ek piki 14.30–16.30 arasında aynı dakikadaki A gücüne göre en büyük pozitif farktır. Günlük tepe, 96 sabit 15 dakikalık ortalamanın en büyüğüdür. Son sütun E'nin günlük tepesini A ile karşılaştırır. Eşitlik yuvarlamadan önce sınanır.

| Küme ve oda | Koşul | Olay ortalaması A / D / E | Ek pik D / E | Günlük tepe A / D / E | Düştü / aynı / arttı |
|---|---:|---:|---:|---:|---:|
| Geliştirme · 25 | 90 | 17,290 / 16,633 / 17,238 | 4,897 / 0,341 | 17,436 / 21,466 / 17,457 | 24 / 30 / 36 |
| Test · 25 | 270 | 17,318 / 16,684 / 17,274 | 4,807 / 0,332 | 17,460 / 21,377 / 17,527 | 30 / 105 / 135 |
| Test · 50 | 270 | 34,630 / 33,340 / 34,530 | 9,697 / 0,763 | 34,910 / 42,907 / 35,057 | 33 / 78 / 159 |
| Test · 100 | 270 | 69,092 / 66,580 / 68,885 | 19,211 / 1,583 | 69,654 / 85,460 / 69,927 | 63 / 69 / 138 |
| Test · 25, sapmasız | 90 | 17,317 / 16,682 / 17,270 | 4,788 / 0,332 | 17,459 / 21,351 / 17,477 | 27 / 18 / 45 |
| Antalya · 25 | 90 | 16,893 / 16,286 / 16,852 | 5,002 / 0,301 | 17,042 / 21,221 / 17,126 | 9 / 27 / 54 |
| Antalya · 50 | 90 | 33,785 / 32,542 / 33,678 | 10,017 / 0,727 | 34,079 / 42,543 / 34,258 | 0 / 21 / 69 |
| Antalya · 100 | 90 | 67,411 / 64,992 / 67,193 | 19,880 / 1,534 | 67,997 / 84,739 / 68,353 | 12 / 12 / 66 |

Son dört satır test kümesinin alt kümeleridir. Geliştirme ile doğrudan kıyas için 25 odalı sapmasız satırı kullanın.

## Hangi koşullarda tekrarlanıyor?

Her bölüm 810 test karşılaştırmasını başka bir değişkene göre gruplar. İlk iki başarı sütunu koşul sayısıdır. Hedef sütunu her koşulun sekiz olay penceresinden tavana uyanların toplamıdır.

| Test grubu | Koşul | E olayda A’dan düşük | E ek pikte D’den düşük | Hedefte pencere D / E | Günlük E−A düştü / aynı / arttı |
|---|---:|---:|---:|---:|---:|
| 27-37 | 270 | 192 | 270 | 797 / 0 | 54 / 96 / 120 |
| 29-40 | 270 | 228 | 270 | 675 / 0 | 51 / 96 / 123 |
| Antalya | 270 | 246 | 270 | 811 / 0 | 21 / 60 / 189 |
| %5 | 270 | 222 | 270 | 1262 / 0 | 42 / 84 / 144 |
| %10 | 270 | 222 | 270 | 643 / 0 | 42 / 84 / 144 |
| %15 | 270 | 222 | 270 | 378 / 0 | 42 / 84 / 144 |
| -1 °C | 270 | 126 | 270 | 913 / 0 | 12 / 234 / 24 |
| +0 °C | 270 | 270 | 270 | 750 / 0 | 111 / 18 / 141 |
| +1 °C | 270 | 270 | 270 | 620 / 0 | 3 / 0 / 267 |

E, 0 / 6480 pencerede hedefi karşıladı. D için aynı sayı 2283. Hedef başarısı 2 yüzde puanı içinde kalan 0 koşulda E’nin ek piki 0 kez daha düşüktü. Konfor ihlali en yüksek koşuda A / D / E sırasıyla 0,000 / 0,000 / 0,000 °C·dk oldu. E günlük tepeyi A’ya göre en fazla 0,336 kW düşürdü. En büyük artış 1,218 kW oldu. Günlük tepe olay dışında oluşabilir. E, öngörülen dönüş yüküne yer açmak için komutları azaltır. Karşılaştırma aynı hedefle yapılır ve gerçekleşen azaltım farklıdır.

[25 oda grafiği](guc-25.png) · [50 oda grafiği](guc-50.png) · [100 oda grafiği](guc-100.png)

![100 odada üç hava için olay gücü, ek pik ve günlük tepe. E’nin ek piki D’den düşük, olay ortalaması A’ya yakındır.](guc-100.png)

Her işaret bir oda ölçeği ve profil için 90 test karşılaştırmasının ortalamasıdır. Düşey eksenler ölçüte ve ölçeğe göre değişir. A’nın kendisine göre ek piki sıfırdır.

## Yöntem ve yeniden üretim

Kurulumdan sonra depo kökünde `python -m otel.validation` çalıştırın. [Parametre tablosu](../parametreler.md#a-d-ve-e-ölçek-doğrulaması) ve [karar kuralı](../06-kontrollu-geri-donus.md#e-ile-dönüş-planlaması) girdileri açıklar. Geliştirmede 25 oda, tohum 1–10 ve iki sinüs profiliyle dönüş bütçesi denendi. Son kural sabitlendikten sonra Antalya dahil 90 geliştirme karşılaştırması ve ayrı tohumlarla (101–110) 810 test karşılaştırması yapıldı. %80 doluluk ve dolu odalarda %100 izin sabittir. Ölçüm gününün −1 ve +1 °C uçları paneldeki tohumlu sapmadan ayrıdır. Tahminde sapma sıfırdır. Kontrolcüler gerçekleşmiş A eğrisini almaz.

- [Koşu özeti](kosular.csv) her tohum, profil, ölçek, sapma ve hedef için bir satır içerir. `mean_kw` 12.30–14.30 ortalaması, `hits` hedefe uyan pencere sayısı, `violation` günlük °C·dk, `p90_p10_c` izinli dakika başına yük farkıdır.
- [Koşul özeti](ozet.csv) 90 grupta onar tohumu birleştirir. `day_e_a` günlük E−A, `rebound_e_d` ek pik E−D, `event_a_e` olay A−E farkıdır (kW). `median` medyan, `iqr` çeyrekler arası genişlik, `mean_lo/hi` ortalama için %95 yüzdelik bootstrap sınırlarıdır. Her hücrede üç kol birlikte tutularak on tohum yerine koymalı örneklenir. On tohumla aralıklar keşifseldir. Aynı tohum farklı koşullarda yinelendiği için 810 bağımsız gün varsayılmadı.

Antalya profili **VARSAYIM**. Bu çalışmada gerçek oda sensörü ve sayaç kaydı kullanılmadı. Saha kalibrasyonu için zaman damgası, iç/dış sıcaklık, güneş kazancı, ayar ve elektrik gücü eşleştirilip `tek_oda.experiment.room_step` girdilerine dönüştürülebilir. R, C ve COP ayrı eğitim günlerinde kestirilmeli, sıcaklık ve güç hataları ayrılmış günlerle doğrulanmalıdır. Hazır sensör bağlantısı yoktur.

Grafik yöntemi için kullanılan yerel beceri kaynağı · Kassis, T., Agarwal, V., He, Y., Patel, D. ve Brueckner, A. M. (2026). [Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents](https://doi.org/10.48550/arXiv.2609.00065).
