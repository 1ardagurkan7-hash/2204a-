# 25 odada normal çalışma (A) ve akıllı yönetim (D)

**D günlük zirveyi düşüremedi.** 12.30–14.30 arasında eşzamanlı ortalama güç `0,604–0,757 kW` azaldı. Buna karşılık 60 D gününün 57’sinde olay içi zirve A’dan yüksekti. Her D gününde en yüksek sabit 15 dakika ortalaması 14.30–16.30 dönüş döneminde görüldü (`21,30–21,81 kW`). Günlük enerji farkı grup ortalamalarında `0,07 kWh`’ın altında kaldı.

## Ölçüm

İki sentetik profil ve geliştirme tohumları 1–10 ile 20 A ve 60 D günü çalıştırıldı. Her eşleşmede 24 saat dengeleme sonundaki aynı oda ve cihaz durumlarından başlandı. 20 dolu ve izinli oda, 5 boş oda ve gerçekleşen klima dışı yük ortak. Bağımsız gürültüsüz normal tahmin, sekiz sabit pencerenin tavanını belirledi. Normal tahminin A’ya göre ortalama mutlak hatası (dış hava sapmasız temel deneyde) her profilde `0,056 kW` oldu.

12.15’te hazırlık yapıldı. 12.30–14.25 arasında beş dakikada bir yapılan seçimler, geçerli pencerenin tamamlanmış ölçümlerini ve aktif komutların planlı bitişlerini içerdi. Son pencerede (`14.15`, `14.20`, `14.25`) üç kademeli dönüş grubuna (`14.30 / 14.35 / 14.40`) pay ayırmak için açığın sırasıyla `1/3`, kalanın `1/2` ve tamamı hedeflendi. Komutlar her dakika denetlendi. [VARSAYIM ve parametreler](../../parametreler.md#aşama-2b--25-odada-a-ve-d)

Aşağıda zirveler her gün ayrı bulunup on tohum üzerinden ortalandı. Başarı her grup için 80 pencerede hesaplandı. Aşım, günlük toplam pozitif tavan aşım enerjisinin ortalamasıdır.

| °C | Hedef | Olay A→D kW | Gün A→D kW | Gün A→D kWh | Başarı | Aşım kWh |
|---|---:|---:|---:|---:|---:|---:|
|27–37|%5|17,246→17,814|17,246→21,335|342,467→342,478|47/80 (%58,75)|0,725|
|27–37|%10|17,246→17,929|17,246→21,305|342,467→342,540|27/80 (%33,75)|2,113|
|27–37|%15|17,246→19,068|17,246→21,510|342,467→342,444|18/80 (%22,50)|3,954|
|29–40|%5|18,072→18,575|18,072→21,518|358,690→358,671|42/80 (%52,50)|0,743|
|29–40|%10|18,072→18,299|18,072→21,773|358,690→358,648|19/80 (%23,75)|2,187|
|29–40|%15|18,072→18,561|18,072→21,814|358,690→358,643|11/80 (%13,75)|3,900|

29–40 °C, tohum 7’de normal günlük zirve 12.15–12.30’da `18,124 kW`, olay içi zirve `18,122 kW` idi. Önceki zirveye müdahale edilmedi. Başarısız pencereler fiziksel imkânsızlık kanıtı oluşturmaz.

![Tohum 1 için sabit 15 dakika ortalamaları. Mavi zemin yönetim, bej zemin dönüş dönemidir.](guc.png)

## Dönüş, konfor ve ikincil pik kök nedeni

Otel ve klima azaltımları eşzamanlı pencere yüzdelerinin ortalamasıdır. Ek tepe sütunu on tohumdaki en büyük dakikalık pozitif D−A farkıdır. Grup sayıları `14.30 / 14.35 / 14.40`’ta fiilen dönen odaların on gün toplamıdır.

| °C | Hedef | Otel / klima azalması | Dönüş A→D kW | Ek tepe kW | Gruplar | P90−P10 °C | İlk iki payı |
|---|---:|---:|---:|---:|---:|---:|---:|
|27–37|%5|%3,55 / %8,50|16,84→21,33|5,447|43 / 36 / 28|0,0173|%13,46|
|27–37|%10|%4,05 / %9,72|16,84→21,30|5,382|42 / 34 / 17|0,0156|%11,73|
|27–37|%15|%3,52 / %8,42|16,84→21,51|5,403|50 / 43 / 30|0,0106|%10,96|
|29–40|%5|%3,43 / %7,71|17,68→21,52|4,732|63 / 29 / 16|0,0275|%14,86|
|29–40|%10|%4,12 / %9,28|17,68→21,77|5,072|69 / 28 / 12|0,0286|%12,84|
|29–40|%15|%4,22 / %9,52|17,68→21,81|4,894|77 / 38 / 5|0,0283|%12,18|

**İkincil pik kök nedeni:** Son pencerede üç kademeli dönüş grubu dengeli dolsa bile (`43 / 36 / 28`, `42 / 34 / 17`) dönüş zirvesi `21,3–21,8 kW` düzeyinde kalmıştır. Bunun iki fiziksel nedeni vardır: (1) Aşama 1’de ölçüldüğü üzere 15 dakikalık bir kapatmanın PI toparlanma (rebound) kuyruğu **~40–50 dakika** sürer; 5’er dakikalık (`10 dk` toplam açıklıklı) kademelendirme bu kuyrukları ayırmaya yetmez. (2) İki saatlik olay içinde `14.15–14.25` arasında biten odaların toparlanması da `14.30–14.40` gruplarının üzerine biner; ayrıca olay içinde önceki pencerelerin toparlanma yükü bir sonraki pencerede birikerek (`before_kw` 17 kW’tan 20+ kW’a çıkarak) başarı oranını düşürür.

**Konfor ve koruma kuralları:** A ve D’de tercih `+1 °C` üzerindeki ihlal `0 °C·dk` oldu. D’de tercihten toplam mutlak sapma her grupta arttı; komut sonrası en yüksek ek ısınma `0,347 °C` (dış hava sapmalı alt deneyde `0,378 °C`) idi. Örnek koşuda (`27–37 °C`, tohum 1, `%10`) 70 komutun 69’u `süre`, 1’i `planlı dönüş` ile sonlandı. `iptal`, `izin kaybı`, `eksik veri` ve gerçek `konfor` kesmesi bu 60 günlük deneyde stokastik olarak enjekte edilmedi; söz konusu koruma kuralları [`tests/test_dispatch.py`](../../../tests/test_dispatch.py) içindeki birim testleriyle doğrulandı.

Adalet hesabı hiç seçilmeyenler dahil 20 odayı kapsar. `P90−P10` için yük izinli dakikaya bölündü; ilk iki payı ham yükten hesaplandı.

## Dış hava tahmin sapması (`δₐ = ±1 °C`) duyarlılığı

[Parametre tablosundaki](../../parametreler.md#otel-ve-kontrol) `δₐ = ±1 °C` koşulu için 60 eşleştirilmiş A/D günü, tohum başına sabit `U(−1, +1) °C` gerçekleşen dış hava sapmasıyla (kontrolcü ve tahmin `δₐ = 0` görerek) ayrıca çalıştırıldı ([`hava-sapmasi.csv`](hava-sapmasi.csv)):

| °C | Hedef | Tahmin MAE (kW) | Başarı (`δₐ=0` → `±1 °C`) | Dönüş D kW | Konfor ihlali (°C·dk) |
|---|---:|---:|---|---:|---:|
|27–37|%5|0,141|%58,75 → %60,00|21,293|0|
|27–37|%10|0,141|%33,75 → %31,25|21,381|0|
|27–37|%15|0,141|%22,50 → %20,00|21,431|0|
|29–40|%5|0,138|%52,50 → %55,00|21,490|0|
|29–40|%10|0,138|%23,75 → %26,25|21,764|0|
|29–40|%15|0,138|%13,75 → %15,00|21,781|0|

Dış hava sapması eklendiğinde tahmin hatası `0,056 → 0,138–0,141 kW`’a (2,5 kat) yükselmiş, buna rağmen `m = 0,3 °C` güvenlik payı sayesinde 60 günün tamamında konfor ihlali `0 °C·dk` kalmıştır.

A/D kıyası tüm yöntemi değerlendirir. Adalet ve dönüşün ayrı etkileri 2C’ye kaldı. Geliştirme sonuçlarından gerçek kesinti önleme veya saha başarısı çıkarılamaz.

## Yeniden üretim

Depo kökünde çalıştırılır.

```bash
python -m pip install -e '.[test,report]'
python -m pytest -q
python -m otel.experiment_2b --output docs/kucuk-otel/2b
python -m otel.experiment_2b --full --output sonuclar/2b
```

227 test geçti. 2A ile 20 normal günün enerji ve zirveleri birebir korundu.

- [Özet](ozet.csv), [dış hava sapması özeti](hava-sapmasi.csv), [tohumlar](kosular.csv) ve [eşleştirilmiş A−D farklarının çeyrekleri](farklar.csv). Özetin `returned_*` sütunları gece yarısından itibaren dakika ile adlandırıldı.
- [480 pencere](pencereler.csv) son karardaki tahmini ve kalan açığı gerçekleşen güç ve aşım enerjisinden ayrı verir. Sıfır paydada yüzde boş bırakılır.
- [Kararlar](kararlar.csv), [komutlar](komutlar.csv) ve [tahminler](tahminler.csv) `27–37 °C`, tohum 1, `%10` örneğidir. Her atama turu `selection_step`, seçim ve bitiş aynı satırda `command_id` ile izlenir.
