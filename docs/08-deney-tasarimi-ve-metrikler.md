# Deney tasarımı ve metrikler

## Referans ve zaman penceresi

Otelin elektrik gücü bir dakikalık örneklerde oda klimaları ile klima dışı yükün toplamıdır. Sabit saat pencereleri kullanılır. Örneğin 15.00–15.15 aralığı, 15.00 dahil ve 15.15 hariç 15 örnek içerir. Farklı kontrol yöntemleri ve sayaç kıyası aynı pencereleri kullanır.

$$
\overline P_{15}=\frac{1}{15}\sum_{k=1}^{15}P_k=\frac{E_{15}}{0{,}25\ \mathrm{h}}
$$

**Hedef** olay başlamadan önce normal işletim tahmininin ilgili pencere ortalamasından oluşturulur: $P_{hedef,w}=(1-r)\widehat{P}_{normal,w}$. Burada $r$ deneyde talep edilen azaltım oranıdır. Aynı tahmin ve tavan bütün yöntemlerde dondurulur. Örnek olarak 100 kW tahmin ve %10 talep 90 kW tavan verir. Gerçekleşen kontrolsüz profil hedef üretiminde kullanılmaz.

**Gerçekleşen azaltım** aynı senaryonun normal çalışma tekrarındaki gerçek ortalamaya göre hesaplanır: $(\overline P_{normal,w}-\overline P_{yöntem,w})/\overline P_{normal,w}$. Payda sıfırsa yüzde hesaplanmaz. Aynı pencerelerin kW farkı da gösterilir. Bir pencerenin gerçekleşen normal yükü zaten hedefin altındaysa bunu bildir. Bu pencerenin hedefi tutturması aktif azaltım kanıtı değildir.

Pencere içinde kalan bütçe, $0{,}25P_{hedef,w}$ kWh’den gerçekleşen birikmiş enerjinin çıkarılmasıyla bulunur. Bunun kalan saate bölümü, kalan ortalama kW bütçesidir. Açık negatifse pencerenin hedefi artık kurtarılamaz. Aşım enerjisi, her tamamlanmış aralık için $\max(\overline P_{15}-P_{hedef,w},0)\times0{,}25$ kWh. Aşım süresi 15 dakika × aşan pencere sayısıdır. Anlık güç aşımı ayrı bir gösterge olabilir.

## Kıyas yöntemleri

| Kol | Kural |
| --- | --- |
| A | Normal termostat, ek müdahale yok |
| B | Sabit döngüsel sıra, ortak uygunluk kuralları |
| C | Tahmini anlık katkısı en yüksek uygun adaylara öncelik |
| D | Güç, konfor, geçmiş müdahale ve planlı geri dönüş |
| D−adalet | D ile aynı tahmin, kısıtlar ve dönüş, geçmiş müdahale tercihi kaldırılmış |
| D−dönüş | D ile aynı kural ve sınırlar, en çok 15 dakikalık gruplarda ortak bitiş ([dönüş deneyi](06-kontrollu-geri-donus.md)) |

Her yöntem aynı dışsal senaryo, başlangıç durumu, izin ve iptaller, bilgi erişimi ve komut sınırlarını paylaşır. B ve C de aynı konfor ve cihaz korumalarına tabidir. Hedefi uygulayamayan koşuları sakla. Yöntemin bulamadığı çözümü fiziksel olarak imkânsız ilan etme.

## Çekirdek deney

İlk duman testi 10 oda ve birkaç tohum içerir. Ana deney önerisi 100 oda, 2 sıcak gün profili, 2 doluluk düzeyi, 3 talep düzeyi ve 10 bağımsız senaryo tekrarı. Bu plan 120 senaryo bloğu ve 6 kolla **720 koşu** eder. Belirli doluluk ve talep yüzdeleri pilotta seçilir. Önceki 2.560 koşuluk matris yerine bu kapsam, bileşen etkilerini ayırmaya ve tekrarları yorumlamaya odaklanır. Kaynağı belirsiz aşırı sıcaklıklar ana matrise zorunlu eklenmez.

Senaryo üretimini kontrolcünün rastgeleliğinden ayır. Her blokta hava, doluluk, oda parametreleri ve olaylar bir kez üretilip her kola aynen verilir. Geliştirme, eşik ayarı ve nihai kıyas için ayrı tohum setleri kullan. Tahmin hatasını, izin iptalini, klima dışı yük sıçramasını, ilk 15 dakikada güç tepkisi oluşmamasını ve erişilemez hedefi ayrı stres deneyine koy.

## Sonuçların sunumu

- Birlikte raporla. Olay tepe kW, hedef tutturma oranı, aşım enerjisi ve süresi, gerçekleşen kW farkı, konfor ihlali, P90–P10, en çok etkilenen %10 payı ve geri dönüş zirvesi. Toplam kWh, komut sayısı ve toparlanma süresi ikincil metriklerdir.
- Senaryo bloğu başına eşleştirilmiş farkları ve her koşulun medyanını, çeyrekler arası aralığını, en kötü örneklerini göster. Belirsizlik aralığı kullanılacaksa eşleştirilmiş senaryo blokları üzerinden yeniden örnekle, dakikaları bağımsız gözlem sayma. 10 tekrarın kuyruklar için belirsizliğini göster, gerekiyorsa tekrar sayısını artır.
- D ile D−adalet için birincil analiz bütün eşleştirilmiş bloklardaki güç, konfor ve adalet farklarını birlikte gösterir. Pilot sonrasında, ana testten önce benzer güç başarısı bandını ve birincil göstergeleri sabitle. Bu banda giren blokları ek bir betimleyici karşılaştırma olarak sun ve dışarıda kalanların sayısını göster. Yöntemlerin gerçekleşen başarısına göre oluşan alt kümeden genel nedensel üstünlük çıkarma. Adalet avantajı yetersiz kW azaltımı pahasına gelirse ödünleşimi raporla.

## Şebeke ek deneyi

720 koşuluk otel taslağından sonra aynı dış yük profillerinde normal, sabit ve dinamik yönetim için ayrı bir küçük deney yap. Önce sakin gün, kısa sıçrama ve uzun tepe profillerini kullan. Her birinde tepe yüklenme yüzdesini, anma ve plan tavanı üstünde geçen süreleri, kVA aşımını, kVA·dk alanını, önce/sonra farkını, eşleştirilmiş normal koşuya göre destek ve karşılanamayan kW değerini kaydet. [Hesaplar ve kontrol koşulları](13-trafo-ve-sebeke-modeli.md)

### İkincil pik alt deneyi

Sabit ve dinamik güç azaltma kıyasından ayrı olarak aynı müdahale geçmişinden eş zamanlı, sabit aralıklı ve trafo yüküne göre dinamik dönüşleri karşılaştır. Aynı dakikadaki normal işletim referansı ile iki saatlik ek tepeyi ve geri gelen trafo aşımını ölç. [Ortak başlangıç ve ölçüm tanımları](06-kontrollu-geri-donus.md)
