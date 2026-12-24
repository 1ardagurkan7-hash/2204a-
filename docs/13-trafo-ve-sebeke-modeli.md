# Tek otel ve sanal dağıtım trafosu

**Araştırma sorusu** — Sıcak yaz günlerinde otelin, aynı trafodaki diğer tüketicilerle eşzamanlı talebini yönetmek, izinli odalardaki konfor ve adalet kuralları altında trafonun anma gücü üzerindeki yükü ve süreyi ne kadar azaltabilir?

Bu deney 100 oda doğrulandıktan sonra, varış ve ön soğutmadan önce gelir. Tek bir otel ve aynı trafodan beslenen diğer tüketicilerin toplam profili vardır. Simülasyon bir yük hesabıdır. Sargı sıcaklığı, koruma açması ve kesinti olasılığı hesaplanmaz. [Teknik dayanaklar](12-kaynakca.md#trafo-ve-talep-yanıtı)

## 1. Kapasite, sıcaklık ve kesinti ilişkisi

Üretici trafonun tasarımı, sargı akımı, yalıtımın sıcaklık sınırı, soğutma biçimi ve sıcaklık artışı deneyleriyle belirtilen çalışma koşulları için anma görünür gücünü belirler. Projelendirmede eşzamanlı en yüksek beklenen talep, yükün günlük süresi, güç faktörü, büyüme ve kurulum koşulları dikkate alınarak uygun standart güç seçilir. Etiket değeri için gerçek kurulumdaki trafo plakası ve işletmeci bilgisi esas alınır.

Dengeli üç fazda yaklaşık görünür güç **S (kVA) = √3 × fazlar arası gerilim (V) × hat akımı (A) / 1000**. Örneğin 400 V ve 500 kVA yaklaşık 722 A anma akımı verir. Gerilim nominale yakın ve yük dengeliyse anma kVA’sına yaklaşmak akım payının da azalması demektir. Gerilim düşükse veya fazlar dengesizse toplam kVA normal görünürken bir fazın akımı sınırı aşabilir.

- **Aşımın büyüklüğü** akım kaynaklı sargı kayıplarını yaklaşık akımın karesiyle artırır. Aynı gerilim ve dirençte %110 akım, ilgili kayıpta yaklaşık %21 artış demektir. Bu oran sıcaklık artış yüzdesi değildir.
- **Süre ve önceki yük** ısıl birikimi etkiler. Önceden sıcak bir trafoda uzun süren yüklenme, kısa bir tepeye göre daha yüksek sıcak nokta sıcaklığı ve hızlanmış yalıtım yaşlanması yaratabilir.
- **Yaz sıcaklığı** aynı kayıplarda soğutma payını azaltır. Güneş, havalandırma ve soğutma tipi de etkilidir. Etiket sabit kalır. İzin verilebilir sürekli yük için üretici veya işletmeci eğrisi gerekir. Her sıcak gün için tek bir yüzde düşümü uygulanmaz. İlk sürümde sıcaklık klima talebini değiştirir. Trafo için sıcak gün işletme sınırı verilirse ayrıca kullanılır.
- **Kesinti** aşırı akım korumasının zaman-akım eğrisine, varsa sıcaklık korumasına ve ayarlara bağlı olarak devrenin açılması, işletmecinin yük kesmesi veya hasar gelişmesiyle oluşabilir. Kısa bir etiket aşımı doğrudan açma komutu değildir. Korumanın yeri hangi abonelerin etkileneceğini belirler. IEC 60076-7 mineral yağlı trafolar içindir [10–12].

## 2. Sayaç sınırı ve sade model

Alçak gerilim çıkışında aynı dakikaya ait aktif güçleri topla. **P = B + H + K**. B otel hariç bölge, H otelin oda klimaları dışındaki bütün yükü, K oda klimalarının elektrik çekişidir. Birim kW. Otel dahil trafo ölçümü varsa oteli ikinci kez ekleme. Bu modelde hat kayıpları ihmal edilir.

Aktif güç P (kW) iş yapan bileşendir. Görünür güç S (kVA) gerilim ve akımla ilişkilidir. Güç faktörü f = P/S. İlk sanal modelde bütün yükler dengeli ve aynı sabit güç faktöründe kabul edilir. Böylece S = P/f ve oteldeki 1 kW düşüş, diğer yükler sabitken f = 0,95 için yaklaşık 1,053 kVA düşüş verir. Gerçekte sinüzoidal koşullarda aktif ve reaktif güçleri ayrı toplayıp S = √(P² + Q²) kullanmak gerekir. Q birimi kvar’dır. Farklı güç faktörlerinde kVA değerlerini doğrudan toplama. Harmonik veya dengesizlik varsa uygun sayaç ve faz akımları gerekir.

| Büyüklük | Tanım | Örnek |
| --- | --- | --- |
| N | Anma gücü | 500 kVA |
| L | İşletmeciden daha düşük bir çalışma sınırı geldiyse onu, aksi hâlde N’yi kullan | 500 kVA |
| M | Planlama payı, ilk deneyde L’nin %5’i | 25 kVA |
| T | Planlama tavanı L − M | 475 kVA |
| f | Ortak sabit güç faktörü | 0,95 |
| Yüklenme | 100 × S/N | 490 kVA için %98 |
| Kalan anma ve plan payı | N − S ve T − S, negatif değer açık | +10 ve −15 kVA |
| Planlanan otel tavanı | f × T − B | B = 300 kW ise 151,25 kW |

Bu örnek sayılar deney varsayımıdır. Karar eşikleri L üzerinden, anma aşımı N üzerinden izlenir. Plan tavanı %95 **yüklenmeye**, 0,95 güç faktörü ise aktif/görünür güç oranına aittir. İkisi bağımsızdır. Otel tavanı H’den küçükse oda klimalarının tamamı sıfıra inse bile kalan açık en az B + H − fT kW’tır.

## 3. Her dakika karar

Mevcut ölçüm ile geçmişten yapılan kısa tahmini kullan. Müdahale olmasa o dakika beklenen toplamı P₀ olarak kaydet. Basit yaklaşım, güncel B ve H’ye odaların misafir ayarlarında tahmin edilen klima yükünü eklemektir. P₀ aynı andaki **tahmindir**. Deney sonrası normal çalışma tekrarını kontrolcüye verme.

**Toplam ihtiyaç R = max(0, P₀ − fT)** kW. Mevcut müdahaleler sürdüğünde beklenen yük Pₐ ise **ek ihtiyaç = max(0, Pₐ − fT)**. Her aday seçiminden sonra Pₐ’yı güncelle. Aktif desteği yeniden isteme. Ölçülen aşım tahminle çelişirse ölçümü esas alıp projeksiyonu yenile. Bir komutun elektrik etkisini ölçülünceye kadar gerçekleşmiş sayma.

Eşikler her deneyde T ile birlikte değişir. Hazırlık eşiği T − 0,05L, müdahale eşiği T ve erken dönüş eşiği T − 0,02L’dir. Tablodaki yüzdeler yalnız %5 paylı örnek içindir. Her grubun ayrı dönüş sayacı vardır. Her değerlendirmede dönüşten sonraki 15 dakikanın tahmin edilen en yüksek yükünü kullan. Cihazın bilinen gecikmesi daha uzunsa ufku uzat.

| Durum | Deney kuralı |
| --- | --- |
| Normal | Kontrol yokken yük L’nin %90’ından düşükse misafir ayarları sürer. |
| Hazırlık | %90 ile %95 arasında uygun odaları ve olası güç katkısını güncelle. Yeni ayar gerekmiyor. |
| Müdahale | T aşılırsa yalnız gereken kW kadar uygun aday seç. Önce küçük adımları değerlendir, açık büyüdükçe yeni odalar ekle. |
| İşletme sınırında veya üstünde | Ölçülen S ≥ L olduğunda normal beş dakikalık planlama döngüsünü beklemeden o dakika yeniden değerlendir. Açık kapasiteyi aşıyorsa güvenle verilebilen desteğin tamamını kullan. Koruma ve cihaz kuralları aynen geçerli. |
| Gevşetme | Aktif destek varken bir grubun dönüşü dahil öngörülen yük 5 ardışık dakika boyunca L’nin %93’ünü aşmıyorsa o grubu serbest bırak. Sonraki grup için tekrar kontrol et. Artışta sayacı sıfırla. |

Giriş ve çıkış eşiklerinin farklı olması (histerezis) küçük dalgalanmalarda komut tekrarını azaltır. Bekleme yalnız gönüllü erken dönüş içindir. Süre dolumu, konfor riski ve iptal anında ilgili oda normal ayara döner. Bekleme müdahaleyi uzatamaz. Yük düşüyorsa gereksiz yeni komut verme. Yeni komutlar normalde beş dakikalık kararlarla, işletme sınırı kontrolü ve izin denetimi her dakika yapılır. Cihazın tepki süresi ve yeniden komut kısıtları geçerlidir.

**Konfor payı** için örneğin misafirin üst sınırı 24°C ise müdahale ve toparlanma tahmininde en fazla 23,7°C kabul et. 0,3°C fark deney payıdır. Bu değer oda sıcaklığı tahmini içindir, cihazın ayar adımıyla karıştırma. Gerçek ihlali 24°C’ye göre ölç. [Adalet ve dinlenme](05-konfor-ve-adalet-algoritmasi.md) kurallarını koru.

IEC yükleme kılavuzu bu yüzdeleri belirlemez. İlk pilotta %5 payı %2 ve %10 ile karşılaştır. Hazırlığı T’nin 5 yüzde puan, dönüşü 2 puan altında tut (L’ye göre). Konfor payını ayrı bir denemede 0, 0,3 ve 0,5°C olarak değiştir. Aşım süresi, komut sayısı, konfor ve yoğunlaşmayı birlikte incele. Eşikleri ana testten önce dondur.

## 4. Ölçüm ve karşılaştırma

Aynı bir dakikalık dış yük ve hava profillerinde normal termostat, sabit azaltım ve dinamik yönetimi kıyasla. Sabit ve dinamik kollar aynı oda seçim kuralını kullanır. Örneğin sabit kol aynı yoğun saat bloğunda otelin önceden tahmin edilen normal kW değerinin %10’unu azaltmaya çalışır. Dinamik kol R’yi izler. Sabit hedefleri dinamik ihtiyaca ekleme. [15 dakikalık otel kW ortalaması](08-deney-tasarimi-ve-metrikler.md) tümünde raporlanır. Bir dakikalık trafo aşımı ortalamanın içinde kaybolmamalı.

- Maksimum 100 S/N, maksimum pozitif S − N (kVA), S > N olan toplam ve kesintisiz en uzun süre (dk). S > T süresini ayrıca göster. L farklıysa S > L süresini de ekle.
- Pozitif aşım alanı her dakika max(0, S − N) × 1 dk toplamıdır (kVA·dk). Bu bir yüklenme göstergesidir. Isıl ömür kaybı veya kesinti olasılığına çevrilmez.
- Aynı dakika normal tekrar eksi kontrollü yükü kW ve kVA olarak göster. Müdahale öncesi ve sonrası ölçülen farkı da yaz. Dış yük değişebildiği için etkiyi eşleştirilmiş tekrar belirler.
- Planlama açığı max(0, R − öngörülen destek), gerçekleşen artık ihtiyaç max(0, P − fT) kW. En büyük açığı ve dakika toplamı / 60 ile açık enerjisini kWh olarak bildir. Dışarıdan doğrudan istek gelirse istek eksi aynı referansa göre sağlanan destek kullanılır.
- Geri dönüşten sonraki iki saatte ikinci zirveyi ve konfor/adalet ölçülerini koru. Eşit tepe, farklı süre ve aynı yükte farklı güç faktörü için birer kısa kontrol ekle.

## 5. Gerçek erişim ve sanal çalışma

1. **Sanal:** B için zaman damgalı sentetik yaz profili, N ve f için senaryo değerleri kullan. Gerçek trafo verisi gerekmiyor. Karmaşık ısıl model veya koruma simülasyonu ekleme.
2. **Ortak trafo:** Dağıtım işletmecisi ile yetkili paylaşım kapsamında trafo eşlemesi, güncel toplam yük, sınır, zaman damgası ve güncelleme aralığı istenir. AEDAŞ OSOS abonenin kendi sayaç kayıtlarına erişimini açıklar [13]. Otelin sayacından komşu yükleri bulunamaz. Otelin kendi trafosunda varsa mevcut analizör ve bina otomasyonu yetkili veri kaynağı olabilir.
3. **Talep mesajı:** Operatör yük bilgisini paylaşmadan başlangıç, bitiş, referans ve istenen kW değerini iletebilir. Otel kabul edebildiği miktarı ve gerçekleşen desteği döndürür. OpenADR olay iletimine teknik örnektir [14]. Yerel hizmetin varlığı, veri izni ve entegrasyon pilot öncesinde doğrulanır.
4. **Otel tarafı:** Zaman uyumlu ölçüm, oda sıcaklığı, izin durumu, yazılabilir hedef sıcaklık ve komut onayı mevcutsa ek cihazsız kullanım değerlendirilebilir. Yalnızca 15 dakikalık gecikmeli kayıtla dakika denetimi yapılamaz. Veri geçersizse yeni trafo komutunu durdur, süreleri güvenle sonlandır. Sadece otel verisi varsa yerel sabit hedef senaryosuna dön. Yazma yetkisi yoksa personel önerisi üret.

## 6. Temsili hesap

N = L = 500 kVA, f = 0,95, H = 70 kW, T = 475 kVA. Bütün değerler elle kurulmuş örneklerdir. Burada kolay izlemek için tahmin ve gerçekleşen katkı eşit alınmıştır. Her satır bir anı gösterir.

| Durum | B kW | Normal klima kW | Destek kW | Gerçek klima kW | Toplam kW | kVA | Yüklenme |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Normal | 210 | 100 | 0 | 100 | 380 | 400 | %80 |
| Hazırlık | 257 | 110 | 0 | 110 | 437 | 460 | %92 |
| İlk müdahale | 275 | 120 | 14 | 106 | 451 | 474,74 | %94,95 |
| Yük sıçraması | 309 | 120 | 20 | 100 | 479 | 504,21 | %100,84 |
| Dış yük düşer | 280 | 120 | 20 | 100 | 450 | 473,68 | %94,74 |
| İlk grup döner | 250 | 120 | 10 | 110 | 430 | 452,63 | %90,53 |
| Tümü döner | 220 | 110 | 0 | 110 | 400 | 421,05 | %84,21 |

Sıçramada ihtiyaç 499 − 451,25 = 47,75 kW. İlk 14 kW desteğin üzerine 6 kW daha sağlanabilirse kalan 27,75 kW plan açığıdır. Anma aşımı ise 4,21 kVA’dır. Bu yük 3 dakika sabit kalsa aşım alanı yaklaşık 12,63 kVA·dk olur. Geri dönüşlerde her grubun bekleme ve süre koşullarının sağlandığı, ek geri tepmenin sıfır olduğu varsayıldı. Gerçek deneyde toparlanma gücü de dönüş hesabına girer.

## 7. Mevcut desteği ve geri dönüşü tek kez hesaba katma

Aynı gelecek dakika için iki tahmini karşılaştır. Pₐ, mevcut komutlar sürerken beklenen toplam aktif güçtür. Aktif odaların sağladığı destek zaten bu değere yansır. **Ek ihtiyaç = max(0, Pₐ − fT)**. Eşdeğer olarak müdahalesiz P₀’dan başlanırsa mevcut net desteği bir kez çıkar. İki hesabı art arda uygulama.

Örneğin P₀ = 470 kW, mevcut destek 12 kW ve fT = 451,25 kW ise Pₐ = 458 kW olur. Toplam ihtiyaç 18,75 kW, ek ihtiyaç 6,75 kW’tır. Ölçülen 458 kW’tan tekrar 12 kW düşmek açığı gizler.

Bir grup normale dönerken her tahmin dakikasında **P dönüş = Pₐ − grubun müdahale sürerken beklenen gücü + grubun toparlanırken beklenen gücü**. Ardından **S dönüş = P dönüş / f**. Grubun toparlanma gücü hem kaybolan desteği hem varsa ek soğutmayı içerir. Bu bileşenleri tekrar ekleme. Önceden kararlaştırılan dönüşler, zorunlu dönüşler ve değişen çevre yükü ortak tahminde birer kez yer alır. Her grup kararından sonra tahmini yenile.

Örneğin Pₐ = 435 kW iken bir grup 8 kW çekiyor, dönüşte 18 kW bekleniyorsa toplam 445 kW ve f = 0,95 ile 468,42 kVA beklenir. Bu, örnek 475 kVA plan tavanının altında olsa da 465 kVA erken dönüş eşiğini aşar. Dinamik kol gönüllü dönüşü bekletir. Zorunlu dönüşler önceliklidir. [Üç yöntemin karşılaştırması](06-kontrollu-geri-donus.md)
