# Ajanlar için proje devri

Bu depo TÜBİTAK 2204-A otel klima yükü yönetimi çalışmasına aittir. Önce [README](README.md), [proje durumu](PROJECT_STATE.md) ve [yol haritasını](docs/09-gelistirme-yol-haritasi.md) oku. Geçmiş konuşma gerekmez. Güncel aşama araştırma ve planlamadır. Geliştirme oturumu kullanıcının yönlendirmesiyle başlar.

## Korunacak kararlar

- Birinci aşama dolu, izinli odalarda güç, konfor ve adalet. Varış, temizlik ve ön soğutma ikinci aşama.
- Güç hedefi toplam otelin 15 dakika ortalaması (kW). Enerji (kWh) ikincil ölçüt.
- Kullanıcının klima tercihi, izni, manuel komutu, konforu ve cihaz sınırları öncelikli. Sonlandırılan işlem eski bir ayarı sonradan geri yazamaz.
- Oda komutu için mevcut ve yetkili otomasyonun desteklediği ayar adımını kullan. Ham misafir verisi veya yetki anahtarını kaydetme.
- Ayar farkını, sıcaklık etkisini ve konfor ihlalini ayrı tut. Aynı güç hedefi ve benzer hedef başarısı ile adaleti kıyasla. Geri dönüşte ikinci zirveyi ölç.
- Senaryonun gerçek gelecek verisini kontrolcüye verme. Aynı dış koşullar ve tohumları bütün deney kollarında kullan.
- Sentetik değerleri, ölçüm verisini ve kaynaklı fiziksel parametreleri etiketle. Gerçekleştirilmemiş deney sonucu veya kesinti önleme iddiası yazma.

## Aşama geçişleri ve devir

Tek oda modeliyle başla. Birim ve fizik kontrolleri sonucu 10 odalı karar deneyine geç. İzin, iptal, süre ve dinlenme denetimleri geçince 100 odalı kıyası hazırla. Ana deneyde tohumları, veri sürümünü, eşleştirilmiş kıyası ve başarısız koşulları kaydet. Ayrıntılar [deney belgesinde](docs/08-deney-tasarimi-ve-metrikler.md).

Her geliştirme oturumunun sonunda [PROJECT_STATE.md](PROJECT_STATE.md) dosyasına değişen dosyaları, doğrulanan sonuçları, açık sorunları ve sıradaki somut işi ekle. Tasarım veya varsayım değiştiyse ilgili docs dosyasını güncelle. Proje kapsamı değişirse README’yi, ajanların izleyeceği kararlar değişirse bu dosyayı güncelle. Önceki bulguların kaynak ve sınırlılıklarını Git geçmişiyle birlikte koru.

## Şebeke deneyine devir

100 odalı temel kıyastan sonra [tek otel ve sanal trafo](docs/13-trafo-ve-sebeke-modeli.md) aşamasına geç. Otel dışı talebi çift sayma. Dinamik ihtiyaç ile mevcut desteği ayrı izle. Dakikalık kVA aşımını, 15 dakika otel kW ortalamasını ve kWh tüketimini ayrı raporla. Planlama payları deney varsayımıdır. Anma aşımından kesinti veya koruma açması türetme.
