# 25 odada normal çalışma (A) ve akıllı yönetim (D)

**D günlük zirveyi düşüremedi.** 12.30–14.30 arasında eşzamanlı ortalama güç 0,604–0,803 kW azaldı. Buna karşılık 60 D gününün 57’sinde olay içi zirve A’dan yüksekti. Her D gününde en yüksek sabit 15 dakika ortalaması 14.30–16.30 dönüş döneminde görüldü. Günlük enerji farkı grup ortalamalarında 0,07 kWh’ın altında kaldı.

## Ölçüm

İki sentetik profil ve geliştirme tohumları 1–10 ile 20 A ve 60 D günü çalıştırıldı. Her eşleşmede 24 saat dengeleme sonundaki aynı oda ve cihaz durumlarından başlandı. 20 dolu ve izinli oda, 5 boş oda ve gerçekleşen klima dışı yük ortak. Bağımsız gürültüsüz normal tahmin, sekiz sabit pencerenin tavanını belirledi. Normal tahminin A’ya göre ortalama mutlak hatası her profilde 0,056 kW oldu.

12.15’te hazırlık yapıldı. 12.30–14.25 arasında beş dakikada bir yapılan seçimler, geçerli pencerenin tamamlanmış ölçümlerini ve aktif komutların planlı bitişlerini içerdi. Örneğin 12.40’ta son beş dakika boyunca 3 kW azaltım pencere ortalamasını 1 kW düşürür. Komutlar her dakika denetlendi. [VARSAYIM ve parametreler](../../parametreler.md#aşama-2b--25-odada-a-ve-d)

Aşağıda zirveler her gün ayrı bulunup on tohum üzerinden ortalandı. Başarı her grup için 80 pencerede hesaplandı. Aşım, günlük toplam pozitif tavan aşım enerjisinin ortalamasıdır.

| °C | Hedef | Olay A→D kW | Gün A→D kW | Gün A→D kWh | Başarı | Aşım kWh |
|---|---:|---:|---:|---:|---:|---:|
|27–37|%5|17,246→17,595|17,246→21,329|342,467→342,507|55/80 (%68,75)|0,522|
|27–37|%10|17,246→17,960|17,246→21,275|342,467→342,533|27/80 (%33,75)|2,074|
|27–37|%15|17,246→19,068|17,246→21,510|342,467→342,444|18/80 (%22,50)|3,954|
|29–40|%5|18,072→18,471|18,072→21,286|358,690→358,666|48/80 (%60)|0,631|
|29–40|%10|18,072→18,299|18,072→21,605|358,690→358,644|21/80 (%26,25)|2,064|
|29–40|%15|18,072→18,561|18,072→21,769|358,690→358,642|11/80 (%13,75)|3,855|

29–40 °C, tohum 7’de normal günlük zirve 12.15–12.30’da 18,124 kW, olay içi zirve 18,122 kW idi. Önceki zirveye müdahale edilmedi. Başarısız pencereler fiziksel imkânsızlık kanıtı oluşturmaz.

![Tohum 1 için sabit 15 dakika ortalamaları. Mavi zemin yönetim, bej zemin dönüş dönemidir.](guc.png)

## Dönüş ve konfor

Otel ve klima azaltımları eşzamanlı pencere yüzdelerinin ortalamasıdır. Ek tepe sütunu on tohumdaki en büyük dakikalık pozitif D−A farkıdır. Grup sayıları 14.30 / 14.35 / 14.40’ta fiilen dönen odaların on gün toplamıdır.

| °C | Hedef | Otel / klima azalması | Dönüş A→D kW | Ek tepe kW | Gruplar | P90−P10 °C | İlk iki payı |
|---|---:|---:|---:|---:|---:|---:|---:|
|27–37|%5|%4,18 / %10,04|16,84→21,33|5,499|68 / 11 / 3|0,0244|%14,14|
|27–37|%10|%4,17 / %10,00|16,84→21,28|5,392|50 / 32 / 11|0,0156|%11,74|
|27–37|%15|%3,52 / %8,42|16,84→21,51|5,403|50 / 43 / 30|0,0106|%10,96|
|29–40|%5|%3,85 / %8,68|17,68→21,29|5,103|90 / 9 / 1|0,0311|%14,91|
|29–40|%10|%4,48 / %10,11|17,68→21,61|5,075|92 / 13 / 1|0,0290|%12,85|
|29–40|%15|%4,35 / %9,81|17,68→21,77|4,878|87 / 30 / 3|0,0283|%12,18|

A ve D’de tercih +1 °C üzerindeki ihlal 0 °C·dk oldu. D’de tercihten toplam mutlak sapma her grupta arttı. Komut sonrası en yüksek ek ısınma 0,366 °C idi. Grup ortalamalarında komut yükü 807,5–1097,5 °C·dk aralığındaydı. Adalet hesabı hiç seçilmeyenler dahil 20 odayı kapsar. P90−P10 için yük izinli dakikaya bölündü. İlk iki payı ham yükten hesaplandı.

A/D kıyası tüm yöntemi değerlendirir. Adalet ve dönüşün ayrı etkileri 2C’ye kaldı. Geliştirme sonuçlarından gerçek kesinti önleme veya saha başarısı çıkarılamaz.

## Yeniden üretim

Depo kökünde çalıştırılır.

```bash
python -m pip install -e '.[test,report]'
python -m pytest -q
python -m otel.experiment_2b --output docs/kucuk-otel/2b
python -m otel.experiment_2b --full --output sonuclar/2b
```

Başlangıçta 191, son durumda 221 test geçti. İki üretimin özet, koşu, pencere ve grafik dosyaları birebir eşleşti. 2A ile 20 normal günün enerji ve zirveleri karşılaştırıldı.

- [Özet](ozet.csv), [tohumlar](kosular.csv) ve [eşleştirilmiş A−D farklarının alt çeyrek, medyan ve üst çeyreği](farklar.csv). Özetin returned sütunları gece yarısından itibaren dakika ile adlandırıldı.
- [480 pencere](pencereler.csv) son karardaki tahmini ve kalan açığı gerçekleşen güç ve aşım enerjisinden ayrı verir. Sıfır paydada yüzde boş bırakılır.
- [Kararlar](kararlar.csv), [komutlar](komutlar.csv) ve [tahminler](tahminler.csv) 27–37 °C, tohum 1, %10 örneğidir. Seçim ve bitiş aynı satırda command_id ile izlenir. Tam kayıtta kimlik profil, tohum ve hedefle birlikte kullanılır.
