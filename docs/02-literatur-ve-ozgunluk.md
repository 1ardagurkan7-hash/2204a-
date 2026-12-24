# Literatür, araştırma soruları ve özgünlük

[Kaynakça](12-kaynakca.md) · [Deney tasarımı](08-deney-tasarimi-ve-metrikler.md)

## Literatür özeti

Klima yüklerinin talep yanıtı (demand response) kapsamında kullanımı uzun süredir çalışılmaktadır. Callaway (2009) ve Lu (2012) termostatik yüklerin 1R1C ısıl modeliyle kısa süreli yük kaydırma potansiyelini incelemiştir. Otel özelinde Kirby ve arkadaşları (2008) saha denemesinde oda yük kontrolünü ve kademeli geri yüklemeyi test etmiştir. İnverter klimalar arasında konforun adil paylaşımı Yu ve arkadaşları (2024) ile Xu, Weng ve Huang (2024) tarafından dağıtık kontrol çerçevesinde ele alınmıştır. Wang ve arkadaşları (2024) talep yanıtı sonrası toparlanma (rebound) yükünün nicel ölçümünü, Agah ve arkadaşları (2024) ise konut iklimlendirme yüklerinde geri tepmenin her koşulda aynı şiddette ortaya çıkmadığını göstermiştir.

## Araştırma soruları

1. **AS1 (Tek oda fiziği ve koruma):** Tek bir otel odasında geçici `+1 °C` ayar yükseltmesi gerçekte hangi kompresör rejiminde (kısılma mı, tam kapanma mı) güç azaltımı sağlar; erken konfor koruması ve kontrolcü ayarları (`Kₚ`, `Tᵢ`) geri dönüş zirvesini ne ölçüde etkiler?
2. **AS2 (Otel düzeyinde adalet ve güç hedefi):** Aynı otel ve dış hava koşullarında geçmiş müdahale yükünü oda seçim puanına katmak, 15 dakikalık pencere güç hedefini tutturma başarısını korumak koşuluyla misafirler arasındaki müdahale eşitsizliğini (`P90−P10` ve üst `%10` payı) azaltır mı?
3. **AS3 (Geri dönüş zamanlaması):** Olay bitiminde kademeli (veya trafo yüküne duyarlı) geri dönüş, ortak bitişe göre ikincil güç zirvesini anlamlı biçimde düşürür mü?

## Sınanabilir hipotezler

- **H1 (Konfor koruması — Aşama 1'de sınandı):** `+1 °C` müdahalede termostat üst bandı (`+0,5 °C`) gerçek konfor sınırını (`+1 °C`) aşmaya izin verir; `m = 0,3 °C` güvenlik payıyla erken sonlandırma, komut sonrası sıcaklık artışına rağmen konfor ihlalini sıfıra indirir.
- **H2 (Adil oda seçimi — Aşama 3'te sınanacak):** Birleşik puanlı seçim (Kol D), yalnız güç öncelikli seçime (Kol C ve D−adalet) göre hedef başarısında `≤ 2` yüzde puan fark içinde kalarak `P90−P10` geçmiş yük dağılımını azaltır.
- **H3 (Kademeli dönüş — Aşama 3 ve 4'te sınanacak):** Kademeli geri dönüş (Kol D), aynı seçim kuralıyla ortak dönüşe (Kol D−dönüş) göre olay sonrası 120 dakikalık penceredeki en yüksek ek güç zirvesini azaltır.

## Özgünlük sınırı

Adil konfor paylaşımı ve kademeli geri dönüş literatürde bilinen yöntemlerdir; bu proje yeni bir kontrol teorisi icat etme iddiası taşımaz. Projenin katkısı:
1. Otel ortamında **misafir izni, azami süre, dinlenme kilidi ve gerçek zamanlı konfor korumasını** tek bir eşleştirilmiş deney düzeneğinde birleştirmesi,
2. **Geçmiş müdahale yükü puanının** ve **kademeli geri dönüşün** etkisini aynı bloklarda faktöriyel (ablasyon) kollarla (`D`, `D−adalet`, `D−dönüş`) ayrı ayrı ayrıştırması,
3. İkincil pik büyüklüğünün oda fiziği (`C`, `R`) ile PI kontrolcü ayarlarına (`Kₚ`, `Tᵢ`) duyarlılığını tek odadan başlayarak şeffaf biçimde belgelemesidir.
