# Riskler ve sınırlılıklar

| Konu | Etki | Sınama veya sınır |
| --- | --- | --- |
| Isıl kütle ve güneş | Sıcaklık ve dönüş yanlış zamanlanabilir | Farklı cephe/kütle örnekleri, 1R1C hatası belirginse ikinci düğüm |
| Kısmi yük ve nem | Sabit COP güç düşüşünü abartabilir, hava sıcaklığı konforu eksik temsil eder | Üretici noktaları, duyarlılık ve nem verisi varsa ayrı rapor |
| Tahmin hatası | Hedef ve oda uygunluğu şaşabilir | Gelecek ölçümlerini gizle, gecikme ve güncel olmayan veriyi sına |
| Gerçek cihaz arayüzü | Küçük ayar adımı ve sık yazma her tesiste mümkün olmayabilir | Yetkili arayüzün okuma/yazma, komut onayı ve sınırlarını kontrol et |
| VRF ve merkezi HVAC | Oda güçlerinin toplamı gerçek tesisat davranışını vermez | İlk sonucun kapsamı bağımsız oda kliması. Ortak ünite verisi varsa ayrı kalibrasyon |
| İzin dağılımı | Bazı odaların sürekli seçilmesine veya yetersiz esnekliğe yol açabilir | Oda bazında üst süre, dinlenme, adalet metrikleri ve izin oranı senaryosu |
| Hedef uygulanabilirliği | Tipik hedef aşırı sıcaklık veya yüksek klima dışı yükte erişilemez | Kalan açığı, klima dışı alt sınırı ve koruma nedeniyle elenen odaları raporla |
| Şebeke bağı | Otel zirvesindeki düşüş, hat zirvesiyle çakışmayabilir | Zaman eşleşmeli hat verisi ve doğrulanabilir kapasiteyle ayrı senaryo |
| Küçük ve sentetik örneklem | Sonuçlar başka otele taşınamayabilir | Parametre aralıkları, bağımsız tohumlar ve veri geldiğinde ayrılmış günlerde doğrulama |

Ek donanım gerektirmeyen kullanım, hâlihazırda uygun erişim ve ölçüm olan oteller için bir tasarım hedefidir. Veri okunabiliyor fakat yazma yetkisi yoksa çıkış personel için karar önerisi olabilir. Bu, canlı otomasyon deneyi olarak değerlendirilmez.
