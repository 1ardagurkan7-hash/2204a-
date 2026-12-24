# Klima kontrol mekanizması

## Karar adımı

Simülasyon bir dakikalık çalışır. İlk kontrol taslağı yeni adayları beş dakikada bir değerlendirir. İptal ve konfor koruması her simülasyon adımında işlenir. Beş dakika fiziksel bir cihaz şartı değildir. Yazma sıklığına ayrıca cihaz sınırı uygulanır.

1. Son ölçümler, geçmiş güç, güncel izin ve ayarlar alınır. Geçerli hedef ve pencerede birikmiş enerji okunur.
2. Her uygun oda için mevcut ayarı koruma ve cihaz adımına uygun geçici ayar seçenekleri üretilir. İlk deney önerisi, örneğin cihaz destekliyorsa +0,5 veya +1°C, 5–15 dakikalık aday süre. Adayların bitişleri kayda girer.
3. Her aday için kontrolsüz ve müdahaleli tahmin karşılaştırılır. Öngörü ufku en az hedef pencerenin kalan kısmı ile adayın dönüşünü kapsar. Adayın ısıl etkisi, elektrik profili ve sonraki pencerelere kaydırdığı yük hesaplanır.
4. İzin, konfor, cihaz sınırları, dinlenme ve süre kısıtını ihlal edenler elenir. Uygunlar arasından güç açığını karşılayan ve birikmiş etkiyi düşük tutan adım seçilir. Her ek seçimden sonra toplam güç projeksiyonu ve dönüş bütçesi güncellenir.
5. Yeterli uygun aday kalmazsa tahmin edilen kW açığı ve nedeni yazılır. Deney sonunda gerçekleşen aşım ayrıca hesaplanır. Bir sezgisel yöntem çözüm bulamadığında sonuç “bu yöntemle karşılanamadı” olarak kaydedilir. Klima dışı tüketim tek başına tavanı aşıyorsa fiziksel alt sınır da raporlanabilir.

## Karar anında erişilebilen bilgi

Kontrolcü simülatörün gerçek gelecek hava, güneş, klima dışı yük, izin iptali veya oda sıcaklığı dizilerini okuyamaz. Yalnızca geçmiş ölçüm, o an bilinen durum ve zaman damgalı tahmin verilir. Başlangıç tahmini son gözlemi sürdürme ve önceden belirlenmiş hava profili olabilir. Tahmin hataları senaryoya yazılır. Oda fizik modeli ile kontrolcünün parametreleri farklılaştırılarak kusursuz model bilgisi sınanır. Gerçek gelecek yalnız sonuç hesaplarında kullanılır.

## Komut ve olay kaydı

Her kayıtta oda, zaman, önceki misafir ayarı, uygulanan ayar, öngörülen kW etkisi, bitiş zamanı, dönüş durumu ve karar nedeni bulunur. Komut onayı yoksa enerji azaltımı gerçekleşmiş varsayılmaz. İzin biterse veya misafir yeni ayar verirse eskiden planlanan komutlar iptal edilir. Klima yeni misafir ayarını izler.

```mermaid
flowchart TD
    A["Güncel ölçüm, izin ve hedef"] --> B["Cihazın desteklediği ayar seçenekleri"]
    B --> C["Sıcaklık, güç ve dönüş tahmini"]
    C --> D{"Konfor ve cihaz sınırlarına uygun mu?"}
    D -->|Evet| E["Güç katkısı ve geçmiş etkiyle oda seç"]
    D -->|Hayır| F["Adayı ele"]
    E --> G["Uygula ve ölç"]
    F --> H["Uygun seçenek kalmadıysa açığı kaydet"]
    G --> A
```

## Trafo talebiyle çalışma

[Dinamik deneyde](13-trafo-ve-sebeke-modeli.md) plan tavanı üzerindeki ek ihtiyaç oda seçimini tetikler. İşletme sınırına varıldığında o dakika yeniden değerlendir. Örnek 24°C misafir üst sınırı için 23,7°C plan sınırını sıcaklık tahminine uygula. 0,3°C deney payıdır. Cihaz adımı, süre, iptal ve dinlenme kuralları geçerlidir.
