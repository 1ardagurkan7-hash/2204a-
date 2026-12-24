# Veri ve model doğrulama

## Kaynaklar ve veri şeması

| Veri | Kaynak önceliği | Gerçek veri yoksa |
| --- | --- | --- |
| Saatlik dış hava, nem, güneş | Yakındaki istasyon, yetkili MGM verisi veya konumu ve dönemi belgelenmiş EPW [8] | Belgelenmiş sıcak gün profilleri. Tipik meteorolojik yıl tek bir tarihli sıcak hava olayı sayılmaz. |
| Boyut, cephe, malzeme, yalıtım | Anonim otel planı, malzeme teknik dökümanı | Üç oda tipi için fiziksel aralıklar, ilgili kaynak veya varsayım kaydı. |
| Klima kapasitesi, gücü, ayar adımı, geçişler | Seçilen modelin üretici teknik verisi ve yetkili arayüz dokümanı | Belirtilmiş performans eğrileri ve duyarlılık aralığı. Standart test noktası bütün işletim eğrisini vermez [7]. |
| Oda sıcaklığı ve oda klima gücü | Zaman damgalı mevcut otomasyon kayıtları, varsa devre sayacı | Kontrollü sentetik ısınma, soğuma ve toparlanma izleri. |
| Toplam ve klima dışı yük | Otel 15 dakikalık sayacı ve varsa klima alt sayacı | Ayrı sentetik taban yükü ve talep şoku. Toplam sayaçtan ayrıştırmanın belirsizliği kaydedilir. |
| Doluluk ve izin | Kimliksiz yetkili kayıtlar | Başlangıç doluluğu, tercih, izin oranı ve iptal anı. Eşleşmiş yöntemler için aynı dosya. |

Her kayda birim, zaman dilimi, örnekleme aralığı, kaynak ve kalite işareti ekle. Hava ve sayaç saatlerini eşleştir. Sentetik senaryo kimliğini, tohumları, parametre sürümlerini ve kaynak tarihlerini tut. Misafir kimliği, rezervasyon ayrıntısı veya erişim anahtarlarını depoya ekleme.

## Doğrulama sırası

1. **Hesap denetimi.** Isı akış işaretleri, adım birimi, kapalı klimanın ısınma deneyi, sabit koşulda denge, bir dakika ve daha küçük adım kıyası. Sabit 12 kW yük 15 dakikada 3 kWh ve 15 dakikalık ortalamada 12 kW olmalı.
2. **Cihaz denetimi.** Kapasite/güç aralığı, düşük yükte çevrim, gecikme, dur-kalk kısıtı, ayar adımı ve dönüş grafiği. Sonuçları seçilen teknik veri ve varsayımlarla karşılaştır.
3. **Kalibrasyon.** Varsa kontrollü ısınma ve soğuma kayıtlarıyla parametreleri ayarla. Toplam otel sayacı tek başına oda R, C ve COP değerlerini ayrı tanımlamaya yetmez.
4. **Bağımsız sınama.** Ayar için ayrılan günlerle performans günlerini ayır. Elde veri varsa oda sıcaklığı ortalama mutlak hatasını (°C), 15 dakikalık güç MAE’sini (kW), zirve yüksekliği ve saati hatalarını göster. Kabul sınırları sensör çözünürlüğü ve araştırma ölçeği görüldüğünde testten önce belirlenir. Veri yoksa saha doğrulaması yerine hesap denetimi ve parametre duyarlılığını raporla.

Referans ölçümler oda hava sıcaklığı ve elektrik çekişidir. Kurulum izinleri veya ölçüm eksikleri dijital modelin geliştirilmesini engellemez. Gerçek otele ilişkin çıkarımların kapsamını sınırlar.
