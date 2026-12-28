# Kontrol ve karşılaştırma kolları

[Komut ve karar aralıkları](parametreler.md#otel-ve-kontrol) · [Uygunluk](05-konfor-ve-adalet-algoritmasi.md) · [Hedef](08-deney-tasarimi-ve-metrikler.md)

Her seçim anında aynı pencerenin toplam gücünü mevcut komutlar sürerken tahmin et. Ek ihtiyaç, bu tahminin hedef üzerinde kalan pozitif kısmıdır. Tahmin aktif müdahalelerin etkisini zaten içerir. Aynı desteği tekrar düşme. Uygun odalara sıralarıyla Δu uygula. Her seçimden sonra tahmini güncelle. Açık kapandığında veya uygun aday kalmadığında dur. Karşılanamayan açığı kaydet.

| Kol | Sıra | [Dönüş](06-kontrollu-geri-donus.md) |
|---|---|---|
| A | Normal termostat | Müdahale yok |
| B | Oda numarasına göre döngüsel | Ortak |
| C | En yüksek tahmini kW azaltımı önce | Ortak |
| D | Birleşik puan | Kademeli |
| E | D puanı, öngörülen dönüş yüküyle uygunluk filtresi | [Pencere bütçesi](06-kontrollu-geri-donus.md#e-ile-dönüş-planlaması) |
| D−adalet | Yalnız güç puanı | Kademeli |
| D−dönüş | D ile aynı puan | Ortak |
| F0 | Trafo bütçesi, 5 dk öngörü | [F deneyi](trafo/ongorucu/README.md) |
| F | Trafo bütçesi, 60 dk öngörü | [F deneyi](trafo/ongorucu/README.md) |

Birleşik puan = wₚ × güç + wᵧ × geçmiş yükün ölçek üst sınırına uzaklığı + wₜ × son müdahaleden geçen süre. Her girdiyi [puan aralığına](parametreler.md#otel-ve-kontrol) ölçekle. Yüksek puan önce gelir. Birleşik puan eşitse küçük oda numarası önceliklidir.

**Sezgisel kapasite tahmini** için hedefe ulaşılsa da tüm uygun odaları kullan. Bu ek referansı ana kollardan ayrı raporla. Matematiksel üst sınır iddiası taşımaz.

Koşulan kollar: 2B’de A ve D; 2C’de A, B-rastgele, D−adalet, D−dönüş, D ve E; ölçek doğrulamasında A, D ve E; F deneyinde A, D, E, F0 ve F. Eski B kolu ve C kolu koşulmadı. 2C’deki B-rastgele, eski döngüsel B kolu değildir. [Ölçekleme ve tahmin varsayımları](parametreler.md#aşama-2b--25-odada-a-ve-d) · [2B](kucuk-otel/2b/README.md) · [2C](kucuk-otel/2c/README.md) · [F](trafo/ongorucu/README.md)
