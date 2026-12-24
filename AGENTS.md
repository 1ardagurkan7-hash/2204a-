# Proje devri · Otellerde klima yükü yönetimi

## Nerede kaldık?

İlk kayıt, yedi sayfalık Proje_Devir_Belgesi.pdf üzerinden hazırlandı. Bu depoya ilk aşamada yalnızca README.md ve AGENTS.md eklendi. Yol haritası henüz kararlaştırılmadı.

- **Belgede çalışan prototip olarak anlatılan** juri-paneli.html çevrimdışı çalışıyor. 100 sentetik oda ve 30 yeni giriş için eşzamanlı başlatma, sabit sıra ve önerilen başlangıç zamanlarını karşılaştırıyor. Örnek soğuma süreleri kullanıyor. Panel dosyası bu oturumda incelenmedi.
- **Belgede tamamlandığı belirtilen diğer işler** önceki plan (otel-proje-plani.pdf) ve kesinti analizi (Yaz_kesintileri.xlsx, Kesinti_verileri.zip). Bunlar da bu oturumda incelenmedi. Kesinti verileri problemin gerekçesini destekliyor, oda modelini eğitmek için kullanılmıyor.
- **Açık işler** tam ısıl simülasyon, geçmişten süre tahmini, konfor adaleti, kontrollü geri dönüş, bunların panele bağlanması ve karşılaştırmalı deneyler. Saha pilotu yapılmadı. Önerilen yöntemin üstünlüğü henüz gösterilmedi.

## Araştırma fikri

Saat 15.00’te beklenen grup 14.30’da gelebilir. Boş odalar soğutulurken geçici olarak ayarı değiştirilen klimalar da eski ayarlarına aynı anda dönerse ikinci bir güç zirvesi oluşabilir. İki talebi aynı çizelgede yönetmenin sabit kademeli programa göre katkısını ölçüyoruz. Öncelik gerçek varışta hazır oda oranı, güç ve konfor. Toplam enerji ikincil ölçüt.

## Tasarım kararları

1. Temiz ve boş odaları beklenen giriş ve tahmini soğuma süresine göre sırala. Temizlik, doluluk, sıcaklık uygunluğu ve müdahale iznini ayrı tut.
2. Odanın veya benzer odaların geçmiş medyan soğuma süresini kullan. Veri azsa belirsizliği işaretle. Gerçek varışı ve gelecekteki hava koşullarını önceden planlayıcıya gösterme.
3. Saatle değişebilen toplam otel güç hedefinden klima dışı yükü, devam eden soğutmayı, zorunlu dönüşleri ve tahmin payını hesaba katarak kalan gücü hesapla. Örneğin 94 kW hedef, 88 kW beklenen toplam yük ve 2 kW pay ile 4 kW kalır. Süre dolunca veya misafir müdahaleyi iptal edince normal ayara dön. Kaçınılmaz aşımı kaydet.
4. Önce boş odaları kullan. Dolu odalarda izin, güncel veri ve konfor sınırlarını gözet. Üst konfor sınırının üzerindeki sıcaklık farkını süreyle çarparak konaklama boyunca biriktir. Örneğin 1 °C fazla sıcaklıkta 20 dakika, 20 derece-dakika eder. Yükü aynı misafire tekrar tekrar bindirme. Misafir değişince geçmişi sıfırla.

## Deney taslağı

Belgedeki ilk model önerisi bir oda, 24 saat, bir dakikalık adımlar ve ısıl direnç-kapasite (RC) modeli. Dış hava, güneş, iç ısı kazançları ve termostat davranışı hesaba katılacak. Isıl kapasite ile elektrik çekişini ayır. İlk otel modeli 100 farklı özellikte oda içerecek. Rastgelelik tohumlarını ve varsayımları sakla.

| Kol | Uygulama |
| --- | --- |
| A | Olağan termostat |
| B | Boş odada tasarruf ve sabit kademeli ön soğutma |
| C | Odaya özgü giriş planı |
| D | Dört modül birlikte |

Aynı hava, girişler, izinler ve komut bütçesiyle karşılaştır. B’nin saatlerini test günlerini görmeden seç. D’de konfor geçmişini kaldırarak, dönüşü sabitleyerek ve ortak soğuma süresi kullanarak her bileşeni ayrı sına.

Örnek taslakta 30 yeni giriş sabit. 3 başlangıç doluluğu × 3 gerçek varış saati × 2 hava profili × 10 tekrar = yöntem başına 180 koşu. Geç temizlik, eksik veri, izin iptali ve çok düşük güç hedefi ayrıca sınanabilir.

15 dakikalık ortalama gücün tepesini, aşım süresini ve enerjisini, müdahale sonrası iki saatin zirvesini, gerçek varışta temiz ve sıcaklığı uygun oda yüzdesini ve en yüksek konfor kaybını birlikte raporla. Toplam kWh, komut sayısı, tahmin hatası ve toparlanma süresini de izle. Başarısız senaryoları sakla.

## Kanıt sınırı ve kaynaklar

Belgeye göre 2025 yazında 10 kıyı ilçesinde 12.115 uzun, bildirimsiz ilçe-kesinti kaydının 486’sı açıkça aşırı yük kodlu. Bunlar kullanıcı-saatin %2,3’ünü oluşturuyor. Otel klimalarının payı ayrıştırılmamış. Şebeke etkisi için hat yükü, kapasite ve koruma verileri gerekir. Simülasyon çıktısını açıkça etiketle. Gerçek otel kontrolü mevcut otomasyonun yetkili arayüzüne bağlı.

Belgeden seçili bağlantılar — [AEDAŞ kayıtları](https://www.akdenizedas.com.tr/tedarik-surekliligi-tablolari), [Kirby ve diğerleri, otel saha çalışması](https://www.osti.gov/biblio/941052), [Wang ve diğerleri, geri tepme](https://doi.org/10.1007/s12273-024-1208-4), [Kim ve Oldham, oda kullanımı](https://doi.org/10.3390/en13071575).

## Sonraki ajanlar için

Çalışmaya başlarken son değişiklikleri ve bu dosyayı oku. İş bitince değişen dosyaları, yapılan kontrolleri, sonuçları ve açık kalan soruları buraya ekle. Önerileri, alınmış kararları ve deneyle doğrulanmış sonuçları ayrı tut.
