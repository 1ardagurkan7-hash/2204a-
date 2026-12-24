# Konfor ve adalet

[Otel ve kontrol parametreleri](parametreler.md#otel-ve-kontrol)

Yalnız dolu, izinli, verisi geçerli, dinlenme süresini doldurmuş ve aktif müdahalesi bulunmayan odalar adaydır. Tahmin edilen sıcaklık, tercih + ΔTᵤ − m sınırının altında kalmalıdır. Kontrolcü [cihaz sınırlarına](03-fiziksel-simulasyon-modeli.md) uyar.

Her koruma adımında iptal, izin kaybı, eksik veri, gerçek üst sınıra ulaşma veya azami süre dolumu varsa geçici komutu hemen bitir. Güncel misafir ayarı geçerlidir. Kompresör fiziksel çalışma kısıtlarını izler. Dinlenme süresi müdahalenin bitişinde başlar.

**Geçmiş yük** konaklama boyunca uygulanan ayar ile misafir tercihi arasındaki mutlak farkın süreyle çarpımlarının toplamıdır (°C·dk). Gerçek konfor ihlali ise ölçülen sıcaklığın tercih + ΔTᵤ üzerindeki pozitif farkının süreyle toplamıdır. Tahmin payını ihlal hesabına katma.

[J ölçüleri](parametreler.md#deney-ve-değerlendirme) için izinli dolu odaları müdahale almayanlar dahil değerlendir. İzinli dolu dakika başına geçmiş yükün üst ve alt yüzdelik farkını hesapla. Ham yükü en yüksek gruptaki odaların toplam yükünü tüm grubun toplamına böl. Grup büyüklüğünü yukarı yuvarla. Toplam yük sıfırsa pay yerine “müdahale yok” yaz.
