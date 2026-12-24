# Proje durumu

**Güncel aşama** araştırma ve yol haritası. Bu depoda simülasyon kodu veya üretilmiş deney sonucu yok.

## Alınan kararlar

- İlk araştırma dolu ve izinli odalarda konfor ile adil yük paylaşımı üzerine. Erken/geç geliş, boş oda, temizlik ve ön soğutma ikinci aşamada.
- Birincil hedef toplam otelin 15 dakikalık ortalama elektrik gücü. Enerji kWh ikincil çıktı. Hat ve kesinti etkisi ayrı kanıt gerektirir.
- Mevcut otomasyonla çalışabilecek sıcaklık ayarı komutlarından başla. Gerçek cihaz sınırları, izin, manuel iptal, konfor ve süre güç hedefinin önünde.
- Ayar müdahalesi ile ölçülen sıcaklık etkisi farklı kayıtlarda tutulacak. Adalet ve kontrollü geri dönüş ayrı çıkarma deneyleriyle kıyaslanacak.
- Kontrolcüye gerçekleşmiş gelecek gösterilmeyecek. Hedef normal işletim tahmininden, gerçekleşen etki eşleştirilmiş normal işletim tekrarından ölçülecek.

## Tamamlanan ve açık işler

| Durum | İş |
| --- | --- |
| Bu repoda tamamlandı | Revize yol haritası, model ve ölçü tasarımı, kaynak kapsamı, ajan devir düzeni |
| Önceki devirde bildirildi | Kesinti analizi, beş sayfalık önceki plan ve çevrimdışı HTML jüri prototipi. Dosyaları bu depoda bulunmuyor. |
| Açık | Model girdileri ve cihaz tipi seçimi, simülasyon, doğrulama, 6 kollu deney, panel, ikinci aşama, olası saha pilotu |

## Kesinleşmemiş varsayımlar ve sorular

- Cihaz markası/modeli, üretici eğrileri, ayar adımı, komut ve kompresör süresi.
- Oda R ve C aralıkları, iklim dosyası ve test günleri. Gerçek oda ve sayaç verisinin erişilebilirliği.
- İlk konfor bantları, azami müdahale ve dinlenme süresi, adalet sıralamasının ayarları.
- Klima dışı yük ve normal işletim tahmininin hatası. Hangi hedefler erişilebilir ve bunun ne kadarı konfordan ödün vermeden yapılabilir?
- 1R1C geri dönüş davranışını yeterince temsil ediyor mu? Sıcak ve nemli koşullarda sıcaklık temelli gösterge ne kadar sınırlı?
- D’nin adalet ve dönüş katkısı benzer güç başarısında korunuyor mu?

## Bir sonraki geliştirme oturumu

1. [Fiziksel model](docs/03-fiziksel-simulasyon-modeli.md) ve [veri planına](docs/07-veri-ve-model-dogrulama.md) göre bir cihaz örneği ile bir adet 24 saatlik hava profili seç. Parametreleri kaynak veya senaryo varsayımı olarak etiketle.
2. İlk onaylı kodlama oturumunda tek odalı simülasyonla normal çalışma ve bir geçici ayar karşılaştırması yap. Sıcaklık, elektrik gücü, kWh ve dönüş grafiğini üret.
3. Birim, denge, kompresör süresi ve 15 dakika kW kontrollerini kaydet. Test başarısı ve kalan varsayımları bu belgeye ekle.

Önceki proje planı ve araştırma bağlamı için Git geçmişindeki `90ebd6f` commit’ine bakılabilir.

## Son kararlar · şebeke bağlantısı

[Trafo modeli](docs/13-trafo-ve-sebeke-modeli.md) ve [kaynakları](docs/12-kaynakca.md) planlandı. Tek oda → 10 oda → 100 oda ve sabit hedef kıyası → tek otel ile sanal trafo → panel → varışlar. İlk geliştirme işi tek oda olarak kalır.

- Şebeke deneyinde bir dakikalık kVA, süre ve artık ihtiyaç ölçülecek. 15 dakikalık otel kW raporu korunur. Dinamik talep sabit yüzdeli deneyden ayrı bir koldur.
- Ortak güç faktörü, 500 kVA, %5 plan payı, %90 hazırlık, %93 dönüş, beş dakika bekleme ve 0,3°C konfor payı örnektir. Pilot öncesinde gerçek trafo, ölçüm çözünürlüğü, yetkili erişim ve dış yük profili araştırılacak. Veri yoksa sentetik senaryo kullanılacak.
- Açık kontrol soruları arasında kısa aşım ile sürekli yüklenme farkı, yük dalgalanmasında komut sayısı ve zorunlu dönüşteki ikinci zirve var. Sayısal örnek elle hesaplandı. Simülasyon veya saha sonucu üretilmedi.

## İkincil pik araştırması

100 odalı sanal trafo aşamasına [üç dönüş karşılaştırması](docs/06-kontrollu-geri-donus.md) eklendi. Aynı başlangıçtan eş zamanlı, sabit aralıklı ve trafo yüküne göre dinamik dönüşleri incele. İkincil pik oluşmayabilir. Ek tepe için aynı dakikanın müdahalesiz tekrarını kullan. [Trafo hesabı bölüm 7](docs/13-trafo-ve-sebeke-modeli.md) mevcut desteğin iki kez düşülmesini ve dönüş gücünün iki kez eklenmesini önleyen örnekleri içerir. Deney yapılmadı. İlk geliştirme adımı tek odadır.
