# 100 odalı otelde trafo bütçesi ve toparlanma

**F değişken yükte günlük anma aşımını önleyemedi.** Kör sınamada A'nın
aştığı 120 günün 72’sinde aşım enerjisi azaldı, 21’inde aynı kaldı, 27’sinde arttı.
Ortalama artış 0,047 kWh oldu. Yönetimde 0,200 kWh azalan aşım,
dönüşte 0,247 kWh arttı. Günlük aşım süresi ortalama 4,025 dakika uzadı.
Geliştirme örnekleminde de günlük ortalama fark +0,039 kWh idi.

- **Dönüş ve konfor.** F, D’ye göre 120/120 blokta daha düşük ek pik verdi
  (19,299 → 1,656 kW). Ek pikin hem 2 kW altında veya eşit hem de D’ye göre
  en az %75 düşük olduğu blok sayısı 61. F tüm dış yüklerde 360/360 blokta
  sıfır konfor ihlali verdi. Değişken yükte D’nin günlük aşım enerjisi
  9,545 kWh, E'nin 3,883 kWh, F'nin 2,783 kWh oldu.
- **Hava sapması.** 27–37 °C ve sıfır sapmada A ve F'nin ortalama günlük
  aşımları 0,484 ve 0,247 kWh oldu. 29–40 °C ve +1 °C sapmada bu değerler
  7,244 ve 7,943 kWh oldu. Sıcak koşuldaki artış diğer gruplardaki kazanımı aştı.
- **Öngörünün katkısı.** F, F0'a göre günlük aşım enerjisini ortalama
  0,194 kWh düşürdü. Aşım süresi 1,133 dakika uzadı ve üst %10 yük payı
  yükseldi. Öngörünün yararı ölçüte bağlıdır.
- **Adalet ve güç.** F’nin ortalama olay azaltımı 0,086 kW (%0,121).
  2 kW ve %3 koşullarını birlikte sağlayan blok yok. %10 pencere hedefi
  0/960. P90−P10 eşiği 120/120 blokta sağlandı. Müdahale edilen 99 blokta
  üst %10 payı ortalama %51,627 oldu ve yalnız ikisinde %20 eşiği sağlandı.
  Sekiz oda için bu eşiği yakalamak eşit sürelerde en az 40 oda gerektirir.
  Adım başına iki yeni komutla 24 adımda en fazla 48 odaya ulaşılabilir.
  Günlük otel tepesi 18 blokta düştü, 40’ında aynı kaldı, 62’sinde arttı.
- **400 kW.** A'nın 9/120 blokta dakikalık aşımı vardı. F bunlardan hiçbirini
  tümüyle gideremedi ve diğer günlerde yeni aşım yaratmadı. A ve F’nin
  sabit 15 dk aşımı sıfırdı. Bu deney önceki sabit yük çalışmasına iki sapma
  ekler ve farklı tohumlar kullanır.
- **420 kW.** F yalnız bir blokta komut verdi. Düşük ek pik büyük ölçüde
  hareketsizlikten kaynaklandı. Aşım enerjisi hiçbir blokta A’dan düşük çıkmadı.

Geliştirme sırasında 15 dakikalık pencere maliyetini ve kısa komutları
1–10 aralığındaki tohumlarla inceledik. Nihai seçimde dakika maliyeti,
tek görev ve adım başına iki başlangıç sınırı kullanıldı. Dış yük için ilk
406 kW plato denemesinden sonra öğlen 407 kW, dönüşte sabit 404 kW
varsayımı seçildi. Profil ve kurallar kör koşudan önce sabitlendi.
Bu sonuçlar incelenen yöntemin sınırlarını gösterir. Ulaşılabilecek en iyi
azaltım için fiziksel bir üst sınır hesaplanmadı.

## Kör sonuçlar

20 yeni tohum × 2 hava profili × 3 sapma × 3 dış yük = 360 eşleştirilmiş blok. Her blokta beş kol vardır. 1.800 değerlendirme, 20 benzersiz tohumdan türetilmiştir. Aşağıdaki her satır 120 blok ortalamasıdır. Aşım enerjisi ve süre 475 kW anma sınırına göredir. Ek pik kW, konfor ihlali °C·dk cinsindendir.

| Dış yük | Kol | Yönetim kWh | Dönüş kWh | Günlük kWh | Günlük dk | Ek pik | İhlal |
|---|---|---:|---:|---:|---:|---:|---:|
| 400 | A | 0,001 | 0,000 | 0,001 | 0,392 | 0,000 | 0,000 |
| 400 | D | 0,091 | 4,711 | 4,802 | 42,008 | 19,299 | 0,000 |
| 400 | E | 0,005 | 0,180 | 0,185 | 8,208 | 4,692 | 0,000 |
| 400 | F0 | 0,002 | 0,001 | 0,003 | 0,508 | 0,101 | 0,000 |
| 400 | F | 0,001 | 0,002 | 0,003 | 0,508 | 0,135 | 0,000 |
| pik | A | 2,565 | 0,118 | 2,736 | 79,125 | 0,000 | 0,000 |
| pik | D | 2,025 | 7,467 | 9,545 | 89,250 | 19,299 | 0,000 |
| pik | E | 2,440 | 1,391 | 3,883 | 96,250 | 4,692 | 0,000 |
| pik | F0 | 2,600 | 0,323 | 2,976 | 82,017 | 1,953 | 0,000 |
| pik | F | 2,365 | 0,365 | 2,783 | 83,150 | 1,656 | 0,000 |
| 420 | A | 29,970 | 23,986 | 121,461 | 870,550 | 0,000 | 0,000 |
| 420 | D | 24,546 | 28,953 | 121,457 | 868,833 | 19,299 | 0,000 |
| 420 | E | 28,127 | 25,748 | 121,516 | 870,150 | 4,692 | 0,000 |
| 420 | F0 | 29,922 | 23,923 | 121,550 | 869,925 | 2,038 | 0,000 |
| 420 | F | 29,970 | 23,986 | 121,461 | 870,550 | 0,001 | 0,000 |

Günlük değerler, yönetim ve dönüş dışındaki saatleri de içerir. Sabit 15 dk hesabında önce ortalama alınır. Üst %10 payı yalnız müdahale edilen günlerin ortalamasıdır. Çizgi, tanımsız payı gösterir.

| Dış yük | Kol | Olay azaltımı kW | Azaltım % | Günlük otel tepesi kW | Aşan pencere | 15 dk aşım kWh | P90−P10 °C | Üst %10 payı % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 400 | A | 0,000 | 0,000 | 70,574 | 0,000 | 0,000 | 0,000 | — |
| 400 | D | 2,713 | 3,878 | 85,933 | 2,758 | 4,259 | 0,028 | 12,761 |
| 400 | E | 0,922 | 1,314 | 73,128 | 0,417 | 0,134 | 0,010 | 41,652 |
| 400 | F0 | 0,001 | 0,002 | 70,573 | 0,000 | 0,000 | 0,000 | 57,150 |
| 400 | F | 0,004 | 0,006 | 70,571 | 0,000 | 0,000 | 0,000 | 50,759 |
| pik | A | 0,000 | 0,000 | 70,574 | 5,100 | 2,439 | 0,000 | — |
| pik | D | 2,713 | 3,878 | 85,933 | 6,300 | 8,745 | 0,028 | 12,761 |
| pik | E | 0,922 | 1,314 | 73,128 | 6,042 | 3,465 | 0,010 | 41,652 |
| pik | F0 | -0,013 | -0,021 | 71,187 | 5,317 | 2,667 | 0,003 | 21,714 |
| pik | F | 0,086 | 0,121 | 70,953 | 5,250 | 2,467 | 0,002 | 51,627 |
| 420 | A | 0,000 | 0,000 | 70,574 | 57,817 | 120,932 | 0,000 | — |
| 420 | D | 2,713 | 3,878 | 85,933 | 57,592 | 120,897 | 0,028 | 12,761 |
| 420 | E | 0,922 | 1,314 | 73,128 | 57,767 | 120,990 | 0,010 | 41,652 |
| 420 | F0 | 0,024 | 0,035 | 71,193 | 57,742 | 121,022 | 0,003 | 19,648 |
| 420 | F | 0,000 | 0,000 | 70,574 | 57,817 | 120,932 | 0,000 | 100,000 |

![Yönetim ve gün toplamındaki anma aşım enerjisi farkı](pik.png)

Sıfırın solunda F, A’ya göre daha az aşım enerjisi üretir. Sapma, gerçekleşen dış hava sıcaklığı eksi tahmindir.

## Değişken yükte eşleştirilmiş farklar

| Referans | Ölçü | F − referans | %95 aralık | Düştü / aynı / arttı |
|---|---|---:|---:|---:|
| A | Günlük aşım (kWh) | 0,047 | 0,031 ile 0,063 | 72 / 21 / 27 |
| A | Aşım süresi (dk) | 4,025 | 3,483 ile 4,567 | 38 / 23 / 59 |
| A | Ek pik (kW) | 1,656 | 1,626 ile 1,686 | 0 / 21 / 99 |
| D | Günlük aşım (kWh) | -6,762 | -6,842 ile -6,685 | 120 / 0 / 0 |
| D | Aşım süresi (dk) | -6,100 | -7,942 ile -4,242 | 68 / 3 / 49 |
| D | Ek pik (kW) | -17,643 | -17,739 ile -17,550 | 120 / 0 / 0 |
| E | Günlük aşım (kWh) | -1,101 | -1,145 ile -1,049 | 120 / 0 / 0 |
| E | Aşım süresi (dk) | -13,100 | -13,958 ile -12,267 | 97 / 2 / 21 |
| E | Ek pik (kW) | -3,036 | -3,077 ile -2,995 | 120 / 0 / 0 |
| F0 | Günlük aşım (kWh) | -0,194 | -0,220 ile -0,170 | 81 / 0 / 39 |
| F0 | Aşım süresi (dk) | 1,133 | 0,650 ile 1,600 | 47 / 7 / 66 |
| F0 | Ek pik (kW) | -0,297 | -0,373 ile -0,220 | 61 / 0 / 59 |

## Deney düzeni

[Parametreler ve kabul eşikleri](../../parametreler.md#f-ve-f0--trafo-bütçesi-deneyi) · [Önceki sabit yük deneyi](../README.md)

Her koşulda aynı 80 dolu oda, misafir izinleri, başlangıç durumları, hava ve
klima dışı otel yükü kullanılır. A müdahalesiz günü, D klasik yönetimi, E mevcut
dönüş korumasını gösterir. F0 ve F trafo bütçesine göre oda seçer. İkisi de
önce izin, dinlenme ve konfor koşullarını uygular. F0 adayın ilk 5 dakika,
F ise 60 dakika boyunca yol açacağı bütçe aşımını değerlendirir. Böylece
F−F0 farkı, dönüş ağırlığını da içeren öngörünün etkisini ölçer.

[Karar katmanı](../../../src/otel/predictive.py) her adımda aynı oda durumundan
komutsuz ve komutlu iki fizik tahmini üretir. Sıradaki odanın marjinal etkisini
o adımda seçilen odaların etkilerine ekler. Karar ufku boyunca pozitif bütçe
aşımlarının kareleri toplamı (kW², dakikada bir örnek) ve o anki sabit pencere
ortalaması birlikte düşerse komut verir. Bu açgözlü seçim küresel optimum
garantisi vermez. 14.25 öncesindeki komutlar bir sonraki karara kadar biter.
Son grup en geç 14.40’ta bırakılır. Dönüş gözlemi 16.30’a, günlük sayaçlar
gece yarısına kadar sürer.

Kontrolcüde hava tahmini ve önceden tanımlı mahalle profili bulunur. Ölçüm
gününün hava sapması ve gürültüsü fizik ve sayaçta uygulanır. Karar sırasında
yalnız mevcut oda durumu ve tamamlanan dakikaların sayacı görünür. A'nın
ölçümü sonradan karşılaştırmaya girer. Aynı otel gününün A/D/E serileri
üç dış yükte tekrar kullanılabilir. F0 ve F her dış yükte yeniden hesaplanır.

## Fiziksel sınırlar

500 kVA × 0,95 = 475 kW anma sınırı. %5 plan payıyla 451,25 kW elde edilir.
13.00’te 407 kW dış yük ve 40 kW taban, anmaya kadar 28 kW klima payı
bırakır. 14.30–15.30 boyunca bu pay 31 kW’tır. Taban gürültüsü her iki değeri
de ±2 kW oynatabilir. Bir dakikada kurtarılması gereken güç
max(0, dış yük + otel gücü − 475) kW’tır. Bunun çalışan klimaların toplamından
küçük olması gerekli bir koşuldur. İzinler, sıcaklık payı, kilitler ve toparlanma
eşzamanlı kullanılabilir gücü daha çok sınırlar.

420 kW stresinde taban gürültüsünün en düşük değerinde bile 420 + 38 = 458 kW
plan sınırını geçer. Anmaya kalan klima payı nominal tabanda 15 kW’tır.
Yönetimden önce oluşan aşımları 12.30’da başlayan bir yöntem gideremez.

## Ölçüm ve yeniden üretim

Günlük aşım enerjisi, her dakikadaki pozitif anma aşımının toplamının 60’a
bölümüdür. Dakika sayısı için yalnız pozitif örnekleri sayarız. Sabit 15 dk
ölçümünde önce ortalama alır, ardından pozitif aşımı 0,25 saatle çarparız.
Dönüş ek piki, 14.30–16.30 arasında aynı dakikadaki yönetilen otel gücü ile
A arasındaki en büyük pozitif farktır. Günlük otel tepesi 96 pencerenin
en büyüğüdür. Üst %10 payında izinli 80 odanın en çok yük taşıyan sekizini
alırız. Komutsuz günlerde bu pay tanımsızdır. P90−P10 hesabına tüm izinli
odalar girer. Az sayıda odaya müdahale edildiğinde iki yüzdelik de sıfır olabilir.

Depo kökünde kurulu Python ortamıyla çalıştırın.

```bash
python -m otel.predictive_validation
python -m otel.predictive_validation --blind
python scripts/summarize_predictive.py
```

İlk iki komut varsayılan dört süreç kullanır. Her profil, tohum ve sapma için
15 satır tek geçici dosyaya yazılır. Blok tamamlanınca dosya atomik olarak
`sonuclar/<kaynak özeti>/` altına taşınır. Aynı komut tamamlanan blokları
yeniden okur. Kaynak değişirse farklı bir kayıt dizini kullanılır. Kör veri
görüldükten sonra yeni kural seçimi yeni bir sınama kümesi gerektirir.

| Veri | Ham sonuçlar | Ortalamalar | Eşleştirilmiş farklar | Kabul sayıları |
|---|---|---|---|---|
| Geliştirme | [900 satır](gelistirme.csv) | [Özet](gelistirme_ozet.csv) | [Fark](gelistirme_fark.csv) | [Kabul](gelistirme_kabul.csv) |
| Kör sınama | [1.800 satır](kor.csv) | [Özet](kor_ozet.csv) | [Fark](kor_fark.csv) | [Kabul](kor_kabul.csv) |

Ham kayıtlarda profile hava aralığının alt ucunu, offset ölçüm günü sapmasını
(°C) gösterir. day, event ve return sırasıyla gün, yönetim ve dönüş dönemidir.
kwh ve minutes dakikalık anma aşımını, windows ve kwh15 sabit pencere
aşımını, plan_kwh dakikalık plan aşımını verir. hits, %10 otel hedefini
karşılayan sekiz pencerenin sayısıdır. Fark dosyasında yön F eksi referanstır.
Her dış yükte aynı tohumun altı eşleşmesini birlikte tutarak tohum ortalamalarını
yeniden örnekleriz. %95 aralıklar yüzdelik yöntemle hesaplanır. Aralıklar
sentetik tohum değişkenliğini yansıtır. Saha koşulları, trafo sıcaklığı,
kesinti olasılığı ve değişken güç faktörü bu modelin kapsamı dışındadır.
