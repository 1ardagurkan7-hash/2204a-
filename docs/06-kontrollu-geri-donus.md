# İkincil pik ve kontrollü geri dönüş

## Araştırılacak sorun

Sıcak bir günde klimanın hedef sıcaklığı geçici olarak yükseltilince oda dışarıdan, güneşten ve içerideki kişilerden ısı almaya devam eder. Soğutma azalırsa oda, normal çalışmada olacağından daha sıcak kalabilir. Misafir ayarı geri geldiğinde termostat daha yüksek soğutma talep edebilir. Normalde farklı zamanlarda çalışan çok sayıda kompresörün toparlanma dönemleri çakışırsa otelin elektrik gücü kısa süreliğine olağan profilin üzerine çıkabilir. Bu **geri tepme** yeni bir yük zirvesi oluşturabilir. Aynı sırada çevre tüketimi yüksekse trafo yeniden zorlanabilir.

Her ayar komutu aynı etkiyi yaratmaz. Oda çok az ısınmışsa, cihaz zaten üst kapasitedeyse veya cihazların gecikmeleri farklıysa belirgin bir ikinci pik görülmeyebilir. Wang ve arkadaşları azaltım ve toparlanmayı birlikte değerlendiriyor. Agah ve arkadaşları inceledikleri konut grubunda iklimlendirme sistemleri için bu etkiyi saptamamış. Bu nedenle simülasyonda zirve büyüklüğü önceden atanmayacak. Güç izi [oda ve cihaz davranışından](03-fiziksel-simulasyon-modeli.md) çıkacak. [Kaynaklar 4 ve 15](12-kaynakca.md)

**Araştırma sorusu** — Aynı müdahalenin ardından hangi dönüş düzeninde, hangi dış yük koşullarında normal işletimin üzerinde bir tepe oluşuyor? Tepe, azaltım sırasında önlenen trafo aşımının ne kadarını geri getiriyor?

## Üç dönüş düzeni

100 odalı otelin sanal trafo deneyinde ortak bir dönüş başlangıcı belirle. O ana kadar aynı müdahaleyi uygula. Oda sıcaklıkları, kompresör durumları, sayaçlar, kalan izinli süreler ve seçilmiş odalar dahil aynı durumdan üç tekrar başlat. Hava, otel dışı yük ve kullanıcı olayları aynı kalsın. Dönüş etkisini görmek için bu kısa karşılaştırmada yeni oda ekleme.

| Yöntem | Tek değişen karar |
| --- | --- |
| Eş zamanlı | Ortak başlangıçta tüm geçici ayarlar kaldırılır. Cihazların fiziksel yanıtları farklı zamanlarda gelebilir. |
| Sabit aralıklı | Önceden belirlenen gruplar sabit aralıklarla döner. Örnek olarak üç grup 0, 5 ve 10. dakikalarda döner. |
| Trafo yüküne göre dinamik | Aynı grupların dönüş zamanını, dönüş sonrası beklenen toplam trafo yüküne göre belirle. [Yük ve süre kuralları](13-trafo-ve-sebeke-modeli.md) geçerli. |

Örnekte ilk müdahale 5 dakika sürdüyse 15 dakikalık azami süreden 10 dakika kalır. Hiçbir kol bu süreyi aşamaz. Manuel iptal, izin bitişi ve konfor riski zorunlu dönüş getirir. Gerçekleşen dönüş zamanlarını, müdahale derece-dakikalarını ve konfor etkisini kaydet. Daha uzun müdahale tepeyi küçültmüşse bu farkı sonuçla birlikte göster.

## Bir yükselişin geri tepme olup olmadığını ölçmek

Aynı dış koşullarda baştan itibaren müdahalesiz çalışan bir referans kullan. Bu referans yalnız sonuç değerlendirmesinde görülür. Örneğin otel gücü 90 kW’tan 110 kW’a dönerken aynı dakikada normal işletim 108 kW olsaydı, 20 kW artışın yalnız 2 kW’ı normalin üzerinde kalırdı. Bu sayılar temsili.

- Ortak dönüş başlangıcından itibaren iki saat boyunca dakikalık otel kW ve trafo kVA değerlerini izle. Her kol için aynı zaman eksenini kullan. Pencere sonunda toparlanma sürüyorsa işaretle.
- Her dakikada kontrollü otel gücünden aynı dakikanın normal gücünü çıkar. En büyük pozitif farkı, zamanını ve pozitif farkın sürdüğü dakikaları kaydet. Pozitif fark yoksa ek tepeyi sıfır yaz. Ayrı saatlerdeki iki maksimumu birbirinden çıkarma.
- En yüksek mutlak güç ile önceki olay zirvesini de göster. Ek yük oluşması günün en yüksek gücünün aşıldığı anlamına gelmez. Yalnız dış tüketim yükseldiyse değişimi klimaya yükleme.
- Kısa zirveler için bir dakikalık trafo tepesini, anma ve plan üstü süreyi ve kVA·dk aşım alanını karşılaştır. Otel için ortak tam 15 dakikalık pencerelerde tepe ortalamayı da raporla.
- Müdahale ve dönüş dönemi kWh değerlerini ayrı ve birlikte ver. Normal tekrara göre müdahale sırasında önlenen aşım alanı ile dönüşte eklenen alanı kıyasla. Hangi yöntemin daha düşük pik üreteceği deney sorusudur.

Bu karşılaştırma [ana deneydeki](08-deney-tasarimi-ve-metrikler.md) altı kolu korur. Oradaki D−dönüş ortak grup bitişlerini kullanır. Buradaki üç tekrar aynı fiziksel başlangıçtan dönüş zamanlamasını inceleyen ayrı bir trafo deneyidir.
