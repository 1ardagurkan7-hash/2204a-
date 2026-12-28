# Literatür, araştırma soruları ve özgünlük

[Kaynakça](12-kaynakca.md) · [Deney tasarımı](08-deney-tasarimi-ve-metrikler.md)

## Literatür özeti

Klima yüklerinin talep yanıtı (demand response) kapsamında kullanımı uzun süredir çalışılmaktadır. Callaway (2009) ve Lu (2012) termostatik yüklerin 1R1C ısıl modeliyle kısa süreli yük kaydırma potansiyelini incelemiştir. Otel özelinde Kirby ve arkadaşları (2008) saha denemesinde oda yük kontrolünü ve kademeli geri yüklemeyi test etmiştir. İnverter klimalar arasında konforun adil paylaşımı Yu ve arkadaşları (2024) ile Xu, Weng ve Huang (2024) tarafından dağıtık kontrol çerçevesinde ele alınmıştır. Wang ve arkadaşları (2024) talep yanıtı sonrası toparlanma (rebound) yükünün nicel ölçümünü, Agah ve arkadaşları (2024) ise konut iklimlendirme yüklerinde geri tepmenin her koşulda aynı şiddette ortaya çıkmadığını göstermiştir.

## Araştırma soruları

1. **AS1 (Tek oda fiziği ve koruma):** Tek bir otel odasında geçici `+1 °C` ayar yükseltmesi gerçekte hangi kompresör rejiminde (kısılma mı, tam kapanma mı) güç azaltımı sağlar; erken konfor koruması ve kontrolcü ayarları (`Kₚ`, `Tᵢ`) geri dönüş zirvesini ne ölçüde etkiler?
2. **AS2 (Otel düzeyinde adalet ve güç hedefi):** Aynı otel ve dış hava koşullarında geçmiş müdahale yükünü oda seçim puanına katmak, 15 dakikalık pencere güç hedefini tutturma başarısını korumak koşuluyla misafirler arasındaki müdahale eşitsizliğini (`P90−P10` ve üst `%10` payı) azaltır mı?
3. **AS3 (Geri dönüş zamanlaması):** Olay bitiminde kademeli (veya trafo yüküne duyarlı) geri dönüş, ortak bitişe göre ikincil güç zirvesini anlamlı biçimde düşürür mü?

## Sınanabilir hipotezler

- **H1 (Konfor koruması — Aşama 1'de sınandı):** `+1 °C` müdahalede termostat üst bandı (`+0,5 °C`) gerçek konfor sınırını (`+1 °C`) aşmaya izin verir; `m = 0,3 °C` güvenlik payıyla erken sonlandırma, komut sonrası sıcaklık artışına rağmen konfor ihlalini sıfıra indirir. [Tek oda kaydı](tek-oda/README.md#konfor-korumalı-senaryo-60-dk-pencere-erken-sonlandırma): korumasız 60 dk streste ihlal `37–38 dk`, `m = 0,3 °C` ile `0`, `m = 0,0 °C` ile `3–4 dk`.
- **H2 (Adil oda seçimi — yazıldığı haliyle tam sınanmadı):** Birleşik puanlı seçim (Kol D), yalnız güç öncelikli seçime (Kol C ve D−adalet) göre hedef başarısında `≤ 2` yüzde puan fark içinde kalarak `P90−P10` geçmiş yük dağılımını azaltır. Kol C koşulmadı. [2C kaydı](kucuk-otel/2c/README.md) D ile D−adalet'i 25 odada ve geliştirme tohumlarıyla karşılaştırdı: 60 bloğun 43'ünde sonuç aynı, `P90−P10` farkı ortalama `−0,0011 °C`, isabet D `164/480`, D−adalet `167/480`. Bu kayıt H2'yi desteklemez.
- **H3 (Kademeli dönüş — 2C'de sınandı, desteklenmedi):** Kademeli geri dönüş (Kol D), aynı seçim kuralıyla ortak dönüşe (Kol D−dönüş) göre olay sonrası 120 dakikalık penceredeki en yüksek ek güç zirvesini azaltır. [2C kaydı](kucuk-otel/2c/README.md): `D − (D-dönüş)` ek pik farkı ortalama `+0,022 kW` (`26/3/31`); günlük 15 dk tepe `51/60` blokta daha yüksek (`+0,243 kW`). AS3 içindeki trafo yüküne duyarlı dinamik dönüş alt deneyi ayrıca koşulmadı. F, yönetim sırasında trafo bütçesine göre oda seçer; H3 karşılaştırmasının yerine geçmez.

## Özgünlük sınırı

Adil konfor paylaşımı ve kademeli geri dönüş literatürde bilinen yöntemlerdir; bu proje yeni bir kontrol teorisi icat etme iddiası taşımaz. Projenin katkısı:
1. Otel ortamında **misafir izni, azami süre, dinlenme kilidi ve gerçek zamanlı konfor korumasını** tek bir eşleştirilmiş deney düzeneğinde birleştirmesi,
2. **Geçmiş müdahale yükü puanının** ve **kademeli geri dönüşün** etkisini aynı bloklarda faktöriyel (ablasyon) kollarla (`D`, `D−adalet`, `D−dönüş`) ayrı ayrı ayrıştırması,
3. İkincil pik büyüklüğünün oda fiziği (`C`, `R`) ile PI kontrolcü ayarlarına (`Kₚ`, `Tᵢ`) duyarlılığını tek odadan başlayarak şeffaf biçimde belgelemesidir.
