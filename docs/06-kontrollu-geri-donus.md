# Geri dönüş ve ikincil pik

Geçici ayar sırasında biriken ısı, eski ayara dönüşte kompresörlerin birlikte daha yüksek güç çekmesine yol açabilir. [İkincil pik](08-deney-tasarimi-ve-metrikler.md) odaların fiziksel tepkisinden ölçülür. [Araştırma dayanağı](02-literatur-ve-ozgunluk.md)

## Otel deneyinin bitiş düzenleri

2B yönetimi 12.30–14.30 arasındadır. 29–40 °C, tohum 7’de normal zirve 12.15–12.30 hazırlığına denk gelir. Ortak bitişte dönüş saati `tₒ = 14.30`’dur. Kademeli bitişte üç grubun dönüş saatleri `tₛ = 14.30, 14.35, 14.40`, ilgili en erken başlangıç saatleri (`tₛ − 15 dk`) ise `tₑ = 14.15, 14.20, 14.25`’tir. [Zaman tablosu ve çakışma hesabı](parametreler.md#otel-ve-kontrol) · [Zorunlu dönüşler](05-konfor-ve-adalet-algoritmasi.md)

**VARSAYIM** · D her seçimden sonra süre ve konfora uyan grupların aktif sayılarını yeniden değerlendirir. En az dolu grup, eşitlikte erken saat seçilir. Hiçbir saate yetişemeyen erken komutlar süre sınırında sonlanır. Zorunlu bitişler önceliklidir. [Dönüş sonuçları](kucuk-otel/2b/README.md)

## Trafo sonrasındaki alt deney

Aynı müdahale geçmişi ve cihaz durumundan eş zamanlı, sabit aralıklı ve [trafo yüküne göre dinamik](13-trafo-ve-sebeke-modeli.md) dönüşleri karşılaştır. Aynı dış koşulları ve zorunlu dönüşleri koru. Bu kıyas ana otel deneyine ek kol getirmez.

Bu dinamik dönüş alt deneyi henüz koşulmadı. [F deneyi](trafo/ongorucu/README.md) yönetim sırasında trafo bütçesine göre oda seçer; bu alt deneyin yerine geçmez. 2C kaydı, D'nin 14.30–14.40 kademeli dönüşünün ortak 14.30 bitişine göre ek piki düşürmediğini gösterir.

## E ile dönüş planlaması

[Parametreler](parametreler.md#a-d-ve-e-ölçek-doğrulaması) · [E kontrolcüsü](../src/otel/rebound.py) · [Karşılaştırma](dogrulama/README.md)

E, mevcut oda ve cihaz durumundan iki tahmin yürütür. İlki hemen normal termostata döner. İkincisi komutu planlanan bitişe dek uygular. Bitiş sonrasındaki pozitif dakika farklarını sabit pencerelere toplar ve her toplamı 15'e böler. Böylece kısmi pencere de tam pencere ortalamasına doğru katkı yapar.

Otel takvimi her seçimde güncel durumdan yeniden kurulur. Aktif komutlar bir kez sayılır. Biten komutların kalan etkisi oda sıcaklığında, PI integralinde ve cihaz kapasitesinde taşınır. İlk pencerede geçmiş dakikalar sayaçtan gelir. Sonraki dakikalarda tahmini taban ve oda güçleri kullanılır. Takvimdeki `return_kw` halen planlanan komutların hemen bırakmaya göre **pozitif** ek gücüdür. Tavan denetimi ise tüm otelin tahminine komutun **işaretli** net etkisini ekler. Böylece aynı toparlanma yükü iki kez eklenmez.

Bir pencerenin gücünü artırıp tavanı aşıran oda o turda elenir. Günlükte gerekçe, pencere saati, sınır ve adaylı tahmin yer alır. Kalanlar D puanıyla sıralanır. Her atamada otel tahmini güncellenir ve tavan yeniden denetlenir. Sonraki seçimde elenen odalar yeniden aday olabilir. Yöntem sezgiseldir. Kısa komut, erken kesme ve yük sınırı birlikte değiştiği için tek bir bileşenin nedensel etkisi çıkarılamaz.
