# Deney tasarımı

[Senaryo](01-proje-kapsami.md) · [Kollar](04-klima-kontrol-mekanizmasi.md) · [Deney matrisi ve tohumlar](parametreler.md#deney-ve-değerlendirme)

Her hava, ana deney doluluğu, hedef ve test tohumu birleşimi bir bloktur. Blok içindeki bütün kollar aynı oda, izin, hava, dış yük ve başlangıç koşullarını paylaşır. Geliştirme doluluğu ve tohumları test dışında tutulur.

## Hedef ve ölçüm

Gürültüsüz hava ve klima dışı yük profiliyle müdahalesiz bir tahmin koşusu yap. Her W penceresinin ortalama tahmini toplam otel gücünden r payını çıkararak hedefi oluştur. Hedef blok içinde sabittir. Kontrolcü tahmini ve karar anına kadar gözlenen verileri kullanır. Gerçek geleceği ve A kolunun ilerideki tüketimini göremez.

- Sabit W penceresi ortalaması, pencerenin kWh değerinin saat cinsinden süresine bölümüdür. Hedef başarısı olayda tavanı aşmayan pencerelerin oranıdır. Pozitif ortalama güç aşımı ile pencere süresinin çarpımlarını toplayarak aşım kWh değerini bul.
- Her pencerede gerçekleşen azaltımı A ile aynı anın kW farkından hesapla. Toplam otel ve klima gücü için kendi farklarını kendi A referanslarına bölerek ayrı yüzdeler raporla. Sıfır paydada yüzde tanımsızdır. Günlük elektrik enerjisini ayrıca tut.
- [Konfor ve adaleti](05-konfor-ve-adalet-algoritmasi.md) birlikte raporla. Ortak olay bitiminden itibaren tₚ içinde kontrollü otel gücü ile aynı dakikanın A gücü arasındaki en büyük pozitif fark ek tepedir. Pozitif fark yoksa ek tepe sıfırdır. Tam W pencerelerindeki en yüksek ortalamayı da göster.

## İstatistik

Blok içindeki eşleştirilmiş farkları, medyanı ve çeyrekler arası aralığı raporla. Güven aralığı için blokları tüm kolları birlikte kalacak şekilde yerine koyarak yeniden örnekle. Benzer güç başarısı için hedef başarılarının mutlak farkına δ uygula. Bu alt grubu ayrıca göster. Başarısız koşuları silme. [Ek referans](04-klima-kontrol-mekanizmasi.md) ana koşu sayısına dahil değildir.
