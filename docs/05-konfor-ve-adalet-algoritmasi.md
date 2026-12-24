# Konfor ve adalet

## Önce uygunluk

Müdahale için oda dolu olmalı, izin güncel olmalı, sıcaklık güvenilir olmalı ve tahmin edilen sıcaklık belirsizlik payıyla birlikte misafirin kabul bandında kalmalı. İzin verilmeyen odaların konforu normal işleyişte izlenebilir ama adalet puanı müdahale için izinli odalar arasında değerlendirilir. İzin geri çekilince veya yeni manuel ayar verilince mevcut işlem sona erer. Süre dolduğunda uzatmak yeni bir karar olarak ele alınır ve dinlenme kısıtına tabidir. İlk duyarlılık önerisi azami 15 dakika müdahale ve en az 15 dakika dinlenme. Bu süreler deney varsayımıdır.

## Birbirine karıştırılmayacak kayıtlar

| Kayıt | Hesap ve kullanım |
| --- | --- |
| Ayar müdahalesi | Misafir ayarıyla uygulanan ayar arasındaki mutlak fark × süre. Toplam °C·dk, komut yükü. |
| Konfor bandı ihlali | Ölçülen oda sıcaklığının kabul bandı dışındaki mesafesi × süre. Sıcak ve soğuk ihlallerini ayrı sakla. |
| Müdahaleye bağlanan ek ısınma | Kayıtlı normal çalışma tekrarına göre oda sıcaklığı etkisini deney sonrası ölç. Karar anındaki karşı-olgusal tahminle ayrı kaydet. |
| Yoğunluk ve süre | Konaklama boyunca birikim, izinli dolu dakika başına müdahale, en uzun kesintisiz müdahale ve arka arkaya seçimler. |

Örnek olarak misafir ayarı 23°C, komut 24°C ve müdahale 10 dakika ise ayar yükü 10 °C·dk. Oda kabul sınırını aşmadıysa ölçülen band ihlali 0 °C·dk olabilir. Bu iki sayı aynı şeyi ifade etmez.

## Oda seçimi

Sıcaklık ve cihaz sınırlarına göre uygun adayları belirle. Benzer tahmini kW katkısı ve konfor etkisine sahip seçeneklerde birikmiş ayar yükü düşük, son müdahalesi daha eski odayı öne al. Düşük ısınma riski ve beklenen geri dönüşü de karşılaştır. İlk sürüm için basit sıralama kullan. Puan ağırlıkları veya benzerlik toleransları deneme günlerinde seçilir, ana testte sabit kalır. Birikimler konaklama boyunca saklanır ve misafir değişince sıfırlanır.

## Adalet ölçümü

- **P90–P10:** İzinli, dolu dakika başına müdahale yükünün oda dağılımı. Eşit uzunluktaki konaklamalarda ham birikimi de göster. Alt ve üst yüzdelikleri ayrı raporla. Oda başına teknik ve konfor koşullarını sağlayan müdahaleye uygun dakikayı ve bu dakika başına yükü de ver. Yöntemler sonraki oda sıcaklığını değiştirdiğinden uygun dakika sayısı yönteme göre değişebilir. Sıfır uygunluğu ayrıca göster ve her oda için ham yükü, izinli süreyi ve uygun süreyi sakla.
- **En çok etkilenen %10’un payı:** En yüksek ham yükü taşıyan $\lceil 0{,}10n \rceil$ izinli oda-konaklamanın yükü / tüm izinli oda-konaklamaların yükü. Paydanın sıfır olduğu durumda “müdahale yok” yaz. Küçük $n$ için grup büyüklüğünü açıkça göster.
- **Konfor:** En yüksek ve P90 band ihlali, etkilenmiş oda oranı ve normal çalışmaya göre ek ihlal. Komut yoğunluğu dengeli olsa bile ısıl etkiler eşitsiz kalabilir.
- Adalet puanlarını aynı hedefte ve yakın güç başarısında değerlendir. Gerekli kW’ı sağlayamayan düşük müdahaleli koşu, kendi başına adalet kazanımı göstermez.
