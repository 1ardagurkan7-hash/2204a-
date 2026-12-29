# Literatür araştırması

Bu belge, TÜBİTAK 2204-A otel klima yükü yönetimi projesi için 29 Aralık 2026’da yapılan literatür taramasının kaydıdır. Giriş bölümü yazılmamıştır. `proje.docx` değiştirilmemiştir. Tarama sistematik derleme değildir. Bulunan kayıtlar, projenin sorularıyla ilişkisine göre seçilmiştir.

Proje, dolu otel odalarında geçici `+1 °C` ayar yükseltmesinin otelin 15 dakikalık ortalama elektrik gücünü, dönüş ek pikini, günlük 15 dakikalık otel tepesini, konforu, müdahale dağılımını ve sanal trafo aşım enerjisini sentetik simülasyonla ölçer. Bu ölçüler birbirinin yerine kullanılmaz.

## 1. Tarama yöntemi

### 1.1 Soru

Yaz pikinde otel klima yükünün kısa süreli yönetiminde literatür hangi ölçütleri birlikte ele alır: olay sırasındaki güç düşüşü, geri dönüş yükü, kullanıcı konforu, odalar arası müdahale dağılımı ve trafo veya bina toplam yükü?

### 1.2 Kaynaklar

| Kaynak | Kullanım | Sınır |
|---|---|---|
| OpenAlex | İngilizce konu araması | Alaka sırası tam kapsama değildir |
| Crossref | DOI, yazar, yıl, dergi, cilt, sayfa | 429 yanıtlarında yeniden denendi |
| doi.org ve yayıncı sayfaları | Kimlik ve özet | Bazı IEEE tam metinleri kapalıdır |
| OSTI ve yazar PDF’leri | Otel saha raporu | Rapor ile dergi makalesi ayrı kayıtlardır |
| TR Dizin açık API | Türkçe yayın araması | Basit sorgular konu dışı kayıt da getirdi |
| DergiPark | Türkçe makale | Gelişmiş arama giriş ve bot denetimi istediği için kullanılmadı; web aramasıyla sayfa açıldı |
| YÖK tezleri | Türkçe tez | Resmî YÖK arama ekranı bu turda doğrudan taranmadı. Kayıtlar Yıldız Teknik Üniversitesi deposu, YÖK tez sayfası ve tezara üzerinden görüldü |
| Web araması | Yakın çalışma ve tez keşfi | Sıralı örneklem, tam liste değildir |

Paralel arama aracı ve beceri paketindeki kurulum betikleri çalıştırılmadı. DOI denetimi Crossref ve yayıncı kayıtlarıyla yapıldı.

### 1.3 Sorgular

OpenAlex, 2005 sonrası, her sorguda ilk 8 alaka sonucu:

- `hotel demand response air conditioning`
- `hotel HVAC load control demand response`
- `air conditioning demand response rebound effect`
- `HVAC rebound peak demand response`
- `fair comfort sharing inverter air conditioner`
- `thermostatically controlled loads fairness`
- `transformer loading demand response building`
- `hotel guest room occupancy climate control`
- `aggregated HVAC setpoint demand response comfort`
- `cold load pickup air conditioning diversity`

TR Dizin: `otel klima`, `talep tarafı yönetimi`, `iklimlendirme yük`, `trafo yük`, `termal esneklik`.

Ek web sorguları: otel döner rezerv saha denemesi, Birleşik Krallık otel chiller talep yanıtı, Brezilya otel HVAC talep yanıtı, rebound ölçümü, trafo yaşlanması ve HVAC, Türkçe otel ve talep yönetimi tezleri.

### 1.4 Eleme

Dahil etme: otel veya benzeri bina klima yükü; talep yanıtı veya yük kaydırma; rebound, konfor, adalet veya trafo yükü; proje yönteminin dayandığı ısıl model, iç kazanç, inverter davranışı veya bootstrap.

Dışlama: yalnız konut pazarlaması, yalnız enerji kimlik belgesi, otel hizmet kalitesi, konu dışı “transformer” sinir ağı makaleleri, tam künyesi doğrulanamayan kayıtlar.

OpenAlex sorguları on binlerce kayıt döndürdü. Bu sayılar taranmış çalışma sayısı değildir. Aşağıdaki sentez, künyesi doğrulanan ve proje sorusuyla doğrudan ilişkili kayıtlara dayanır.

## 2. Tematik sentez

### 2.1 Talep tarafı yönetimi ve termal esneklik

Talep tarafı yönetimi, tüketim tarafındaki verimlilik, tarife ve yük kontrolünü birlikte kapsar (Palensky ve Dietrich, 2011). Termostatik yüklerde kısa süreli yanıt, ayar sıcaklığının değiştirilmesiyle modellenebilir. Callaway (2009) özeti, fiziksel yük modelleriyle ayar değişiminin toplu güce etkisini ve ısıl zaman sabitini ele alır. Özette “1R1C” adı geçmez. Bashash ve Fathy (2011), Callaway’i kaynak göstererek tek yükü ısıl kapasite ve ısıl dirençle modeller ve toplu dinamiği birinci dereceden denklemlerle yazar. Bu, projedeki 1R1C sadeleştirmesinin aynı model ailesinden geldiğini dolaylı destekler. Projedeki `R` ve `C` sayılarını doğrulamaz.

Lu (2012), toplu HVAC yükünün saat içi dengeleme hizmeti verebileceğini ve iç sıcaklık sınırının korunması gerektiğini modellemiştir. Erişilen özette 1R1C veya eşdeğer ısıl parametre adı geçmez. Yöntem metnindeki “1R1C yaklaşımıyla aynı aile” ifadesi Callaway (2009) için dolaylı olarak desteklenir. Lu (2012) için bu aile atfı, bu turda tam metinden doğrulanmamıştır. `docs/02-literatur-ve-ozgunluk.md` ve `docs/12-kaynakca.md`, Callaway ve Lu’yu birlikte 1R1C kaynağı gibi yazar. Bu ifade, erişilen özetlerin ötesine geçer.

Hizmet sektöründe oteller, talep yanıtı için aday yapılardır; ancak esneklik bilgisi sanayiye göre daha sınırlıdır (Wohlfarth vd., 2019).

### 2.2 Otellerde klima yükü yönetimi

En yakın saha kaydı, Tennessee’deki 162 odalı bir otelde klima yükünün döner rezerv için kesilmesidir (Kirby vd., 2008; Kueck ve Kirby, 2008). Eylül 2008’deki dört testte otel yükü yüzde 22–37 düşmüştür. Rapor, sinyal ile yük düşüşü arasındaki gecikmenin gayriresmî gözlemle 12 saniyeden 60 saniyenin altına kadar olduğunu yazar. Her testte klima 15 dakika kesilmiş; yük beş blokta ve bloklar arasında 90 saniye beklenerek geri verilmiştir. On iki odada ortalama sıcaklık artışı 1,7 °F’tır. Bu yüzdeler bu projenin hedefi veya sonucu değildir. Deneme eylülde yapılmıştır; en yüksek yaz yükü değildir. Misafir izni, 15 dakikalık sabit pencere ortalaması ve trafo aşım enerjisi bu kayıtlarda projedeki tanımlarla ölçülmemiştir.

Birleşik Krallık’ta beş otelin chiller alt sayaçları, talep yanıtı potansiyelini profil yöntemiyle tahmin etmek için kullanılmıştır (Curtis vd., 2021). Çalışma oda termostatı, misafir konforu ve rebound ölçmez. Merkezi chiller yükü, projedeki bağımsız split klima varsayımından farklıdır.

Brezilya otel sektörü için HVAC talep yanıtı, konfor dikkate alınarak benzetilmiştir (Oliveira vd., 2019). Özet, tek otel katılımının ekonomik olmayabileceğini ve yük toplamanın gerektiğini bildirir. Tam metin bu turda okunmamıştır.

Türkiye’de Olgun (2009), Muğla turizm bölgesinde saatlik yükü ve talep yönetimi senaryolarını modellemiştir. Tez, iklimlendirmeyi sıcaklığa bağlı yük olarak ayırır. Oda düzeyinde izin, dinlenme kilidi, rebound ek piki ve trafo aşım enerjisini birlikte ölçmez. Tam metin bu turda satır satır incelenmemiştir; değerlendirme özete dayanır.

Türkçe dergi taramasında otel oda kliması, rebound ve trafo aşımını birlikte ölçen bir kayıt görülmemiştir. Çakmak ve Altaş (2020), İstanbul’da yük kaydırmaya dayalı talep tarafı yönetimine müşteri tutumunu anketle incelemiştir. Çalışma otel klima kontrolü değildir. Şahin Akıncı ve Eren (2022), hastane iklimlendirme yükünü rüzgâr, güneş ve batarya ile karşılamayı modellemiştir. Çalışma otel değildir ve ayar yükseltmesi deneyi değildir. DergiPark gelişmiş araması yapılmadığı için bu iki kayıt Türkçe literatürün tamamı değildir.

Kim ve Oldham (2020), gerçek otel odalarında sıcaklık ile nemin birlikte değiştiğini bir yıllık dakikalık veriyle göstermiştir. Bu kayıt, kuru modelin sınırlılığını destekler. Talep yanıtı deneyi değildir.

### 2.3 Rebound etkisi

Klima talep yanıtından sonra yükün yeniden yükselmesi literatürde ayrı bir ölçü olarak ele alınır. Wang vd. (2025), olayı yanıt ve toparlanma dönemine ayırmış; kümülatif rebound yükünü ve en yüksek rebound gücünü tanımlamıştır. Açık metin, otel ve ofis senaryolarını karşılaştırmıştır. Çevrimiçi yayın 18 Aralık 2024, basılı cilt yılı 2025’tir. Yöntem metni `Wang vd., 2024` kullanır. Bu, çevrimiçi yılla uyumludur; kaynakçada yıl seçimi tek biçimde yazılmalıdır.

Adhikari vd. (2018), toplu HVAC kontrolünden sonra durum çeşitliliğinin kaybıyla talep sıçraması oluştuğunu ve olay sonrası kontrolün bu sıçramayı azalttığını, buna karşılık sıcaklık toparlanmasının uzadığını göstermiştir. Çalışma konut simülasyonudur.

Agah vd. (2024), Atlanta’daki bir konut kümesinde su ısıtıcılarında senkronizasyon ve rebound görüldüğünü, incelenen HVAC sistemlerinde ise görülmediğini bildirmiştir. Yazarlar sıkı konfor kısıtının sonucu etkilemiş olabileceğini yazar. Bu sonuç otele doğrudan genellenemez.

Oh (2026), ticari binalarda yalnız olay içi brüt azaltım raporunun net etkiyi olduğundan büyük gösterebileceğini yazar. Çalışma, olay içi brüt azaltımı, olay sonrası rebound’u ve rebound düzeltilmiş net etkiyi birlikte raporlamayı önerir. Değerlendirme ComStock bina profillerine dayanır; saha oteli değildir.

Bu kayıtlar, dönüş ek pikinin olay içi güç düşüşünden ayrı yazılması gerektiğini destekler. Hiçbiri, projedeki üç ölçüyü aynı adla tanımlamaz: dönüş ek piki (`kW`), günlük 15 dakikalık otel tepesi (`kW`) ve trafo aşım enerjisi (`kWh`).

### 2.4 Konfor ve adil müdahale

Yu vd. (2024), inverter klima kümelerinde kullanıcıların farklı sıcaklık tercihleri varken konforun adil paylaşılmasını dağıtık kontrolle ele almıştır. Xu vd. (2024), heterojen inverter klimalarda adil konfor ve güç paylaşımını incelemiştir. Erdinc vd. (2017), konut HVAC toplulaştırmasında konfor ihlalini azaltmayı ve ihlalin kullanıcılar arasında dağılımını dikkate almıştır. Bu çalışmalar adalet kavramının literatürde bulunduğunu gösterir. Projedeki `P90−P10`, üst `%10` yük payı, `+1 °C` sınırı ve puan ağırlıklarını doğrulamaz.

Projenin kendi 2C kaydı, geçmiş yük teriminin kaldırılmasının 60 bloğun 43’ünde sonucu değiştirmediğini gösterir. Literatürdeki adalet yöntemleri bu olumsuz sonucu geçersiz kılmaz.

### 2.5 Trafo yükü

IEC 60076-7:2018, mineral yağlı trafolarda ortam sıcaklığı ve yükün trafo ömrüne etkisini ve ısıl yaşlanmayı ele alır. Standart, projedeki 500 kVA, `0,95` güç faktörü ve `%5` plan payını vermez.

Charan Teja S ve Yemula (2020), IIT Hyderabad kampüsündeki 1,6 MVA trafoda HVAC talep yanıtını uygulamıştır. Özet, 25–29 Şubat 2020’de 11 olay ve beş günde 15 saat trafo ömrü tasarrufu bildirir. Amaç trafo ömrüdür. Ölçü, projedeki anma aşım enerjisi değildir. Aynı yazarların 2018 konferans özeti MATLAB benzetimidir; saha sonucu olarak kullanılmaz.

Liao vd. (2026) ve Alwan vd. (2026) trafo ısıl davranışını inceler. Depo kaynakçası bu kayıtları trafo bağlamı için tutar. Yöntem metni bu iki kayda atıf yapmaz. Proje sıcak nokta hesabı yapmadığı için bu yayınlar model sonucu olarak kullanılamaz.

### 2.6 Model girdileri

Ahmed vd. (2017), otel için yazın kişi başı duyulur ısı kaybını taşınım `44,1 W` ve ışınım `38,7 W` olarak verir. Toplam `82,8 W`’tır. Bu, `0,15 kW` iç kazanç varsayımının mertebesini destekler; iki kişilik oda ve cihaz yükünü ölçmez.

Yurtseven vd. (2014), İstanbul’daki ofis saha testinde soğutma yükü inverterin anma gücünün altına inince cihazın aç-kapa rejimine geçtiğini bildirmiştir. Bu, mekanizmayı destekler. Projedeki `±0,50 °C` bant ve `0,60 kW` alt sınır bu kaynaktan alınmamıştır.

## 3. En yakın çalışmalar

| Yakınlık | Çalışma | Neden yakın | Projeden farkı |
|---|---|---|---|
| 1 | Kirby, Kueck, Laughner ve Morris, 2008 | Otelde klima yükünün sahada kesilmesi ve kademeli geri yükleme | Saha denemesi; misafir izni, 15 dk pencere, adalet ve trafo aşım enerjisi birlikte yok |
| 2 | Wang vd., 2025 | Klima talep yanıtında rebound’un ayrı ölçülmesi; otel binası senaryosu | Oda seçim kuralı ve misafir kısıtları projedeki gibi değil |
| 3 | Curtis, Smith ve Torriti, 2021 | Otel chiller verisiyle talep yanıtı potansiyeli | Merkezi chiller; konfor ve rebound yok |
| 4 | Oliveira vd., 2019 | Otel HVAC talep yanıtı ve konfor benzetimi | Ekonomik fizibilite; oda adaleti ve trafo aşımı yok |
| 5 | Yu vd., 2024 | İnverter klimada adil konfor paylaşımı | Otel misafir izni ve 15 dk otel gücü yok |
| 6 | Adhikari vd., 2018 | Olay sonrası talep sıçraması | Konut; otel değil |
| 7 | Charan Teja S ve Yemula, 2020 | HVAC talep yanıtı ile trafo ömrü | Kampüs trafosu; otel odası değil |
| 8 | Olgun, 2009 | Türkiye turizm yükü ve talep yönetimi | Bölgesel senaryo; oda kontrol deneyi değil |

## 4. Karşılaştırma tablosu

“Var” bu turda okunan özet veya tam metinde ilgili ölçünün ele alındığını gösterir. “Yok” o kayıtta görülmediği anlamına gelir; çalışmanın değersiz olduğu anlamına gelmez. “Kısmi” ölçünün benzer ama aynı tanımda olmadığını gösterir.

| Çalışma | Ortam | Yöntem | Olay gücü | Rebound | Konfor | Adalet | Trafo veya toplam yük | Saha |
|---|---|---|---|---|---|---|---|---|
| Kirby vd., 2008 | Otel odaları | Saha kesmesi | Var | Kısmi, geri yükleme rampası | Kısmi, sıcaklık ve nem | Yok | Bina toplam yükü | Var |
| Curtis vd., 2021 | Otel chiller | Sayaç profili | Var, potansiyel | Yok | Yok | Yok | Yok | Sayaç |
| Oliveira vd., 2019 | Otel HVAC | Benzetim | Var | Bu turda doğrulanmadı | Var | Yok | Yok | Yok |
| Wang vd., 2025 | Ofis ve otel | Benzetim | Var | Var | Kısmi | Yok | Yok | Yok |
| Yu vd., 2024 | İnverter klima kümesi | Dağıtık kontrol | Var | Bu turda doğrulanmadı | Var | Var | Yok | Yok |
| Xu vd., 2024 | Heterojen inverter klima | Dağıtık kontrol | Var | Bu turda doğrulanmadı | Var | Var | Yok | Yok |
| Erdinc vd., 2017 | Konut HVAC | Gün öncesi plan | Var | Kısmi | Var | Var | Yok | Yok |
| Adhikari vd., 2018 | Konut HVAC | Doğrudan yük kontrolü | Var | Var | Var | Yok | Yok | Yok |
| Agah vd., 2024 | Konut | Saha kümesi | Kısmi | Var | Kısmi | Yok | Mahalle yükü | Var |
| Charan Teja S ve Yemula, 2020 | Kampüs binaları | Saha talep yanıtı | Var | Bu turda doğrulanmadı | Bu turda doğrulanmadı | Yok | Var, trafo ömrü | Var |
| Olgun, 2009 | Turizm bölgesi | Senaryo modeli | Var, pik yük | Yok | Yok | Yok | Bölgesel yük | Veri |
| Bu proje | Sentetik otel odaları | Eşleştirilmiş simülasyon | Var, 15 dk pencere | Var, dönüş ek piki | Var, °C·dk | Var, P90−P10 ve üst %10 | Var, aşım enerjisi | Yok |

## 5. Araştırma boşluğu ve savunulabilir özgün değer

Taranan kayıtlarda otel klima yükünün talep yanıtına katılabileceği, rebound’un ayrıca ölçülmesi gerektiği, konfor ile paylaşımın birlikte ele alındığı ve HVAC kontrolünün trafo ısınmasıyla ilişkilendirildiği görülmüştür. Bu başlıkların her biri literatürde vardır.

Bu turda, aşağıdaki koşulları aynı eşleştirilmiş otel deneyinde birlikte ölçen bir çalışma görülmemiştir:

- misafir izni, azami müdahale süresi, dinlenme kilidi ve gerçek zamanlı konfor kesmesi;
- 15 dakikalık sabit pencerede toplam otel gücü;
- dönüş ek piki, günlük 15 dakikalık otel tepesi ve trafo aşım enerjisinin ayrı tutulması;
- geçmiş müdahale yükü ile kademeli dönüşün ablasyon kollarıyla ayrılması.

Bu boşluk, “dünyada ilk” iddiası değildir. Tarama tam değildir. Kapalı tam metinler ve YÖK ekranının doğrudan taranmaması boşluğu daraltabilir.

Savunulabilir özgün değer, yeni bir kontrol kuramı değildir. Depodaki özgünlük notuyla uyumlu olarak katkı şudur: otel odası kısıtlarını, eşleştirilmiş kolları ve birbirinden ayrılmış güç ölçülerini aynı sentetik düzenekte sınamak. Adil paylaşım ve kademeli geri yükleme literatürde bilinen yaklaşımlardır (Yu vd., 2024; Kirby vd., 2008).

Projenin kendi sonuçları bu özgünlüğü başarıya çevirmez. Kademeli dönüş günlük tepeyi düşürmemiştir. Geçmiş yük terimi belirgin fark üretmemiştir. `%10` azaltım hedefi ve trafo aşımının tam önlenmesi karşılanmamıştır. Literatür karşılaştırması bu olumsuz sonuçları gizlememelidir.

## 6. İddia ve kaynak eşlemesi

| İddia | Kaynak | Kanıt düzeyi | Desteklemediği nokta |
|---|---|---|---|
| Termostatik yükler ayar değişimiyle kısa süreli yönetilebilir | Callaway, 2009 | Özet ve künye | Özette 1R1C adı yok; proje R, C değerleri yok |
| HVAC toplu yükü saat içi dengelemede kullanılabilir; iç sıcaklık sınırı korunur | Lu, 2012 | Özet ve künye | 1R1C ifadesi bu turda tam metinden doğrulanmadı |
| Otel klima yükü sahada hızlı düşürülebilir; geri yükleme beş blokta yapılabilir | Kirby vd., 2008; Kueck ve Kirby, 2008 | ORNL rapor metni | Yüzde 22–37 bu projenin sonucu değildir |
| Otel chiller yükünden talep yanıtı potansiyeli tahmin edilebilir | Curtis vd., 2021 | Özet ve açık metin | Oda konforu ve rebound |
| Otel HVAC talep yanıtı konforla birlikte benzetilebilir | Oliveira vd., 2019 | Özet | Tam metin okunmadı |
| Rebound, yanıt döneminden ayrı ölçülmelidir | Wang vd., 2025 | Özet ve açık metin | Projedeki ek pik büyüklüğü |
| Olay sonrası HVAC talep sıçraması oluşabilir | Adhikari vd., 2018 | Açık metin | Otel sonucu |
| Rebound her yükte aynı şiddette görülmeyebilir | Agah vd., 2024 | Açık tam metin | Otele genelleme |
| Konfor ile adil paylaşım birlikte ele alınır | Yu vd., 2024; Xu vd., 2024; Erdinc vd., 2017 | Özet | Proje puan ağırlıkları |
| Trafo yükü ısıl yaşlanmayla birlikte düşünülür | IEC 60076-7:2018 | Standart kapsamı | 500 kVA ve plan eşiği |
| HVAC talep yanıtı trafo ömrünü uzatmak için kampüste uygulanmıştır | Charan Teja S ve Yemula, 2020 | Semantic Scholar özeti | Projedeki aşım enerjisi; otel sonucu |
| Otel yaz duyulur kazancı kişi başı 82,8 W mertebesindedir | Ahmed vd., 2017 | Açık tablo | 0,15 kW varsayımı |
| Düşük yükte inverter aç-kapa yapabilir | Yurtseven vd., 2014 | Özet ve kurum kaydı | Bant ve alt sınır sayıları |
| Otel odasında sıcaklık ve nem birlikte değişebilir | Kim ve Oldham, 2020 | Özet | Nem modelinin kurulduğu iddiası |
| Türkiye turizm yükünde iklimlendirme talep yönetimine adaydır | Olgun, 2009 | Tez özeti | Oda kontrol sonucu |

## 7. Yöntem atıflarının kontrolü

`proje.docx` Yöntem bölümündeki atıflar kontrol edildi. Kaynaklar bölümü boştur. Metin içi atıf vardır; APA listesi raporda henüz yoktur.

| Metindeki atıf | Künye durumu | İddia desteği | Düzeltme notu |
|---|---|---|---|
| Callaway, 2009 | Crossref: Duncan S. Callaway, 2009, DOI 10.1016/j.enconman.2008.12.012 | Fiziksel model ve ayar değişimi desteklenir | Özette 1R1C adı yoktur. Birinci derece atfı Bashash ve Fathy (2011) aktarımına dayanır |
| Lu, 2012 | Crossref: Ning Lu, 2012, DOI 10.1109/tsg.2012.2183649 | HVAC yük dengelemesi desteklenir | 1R1C atfı tam metinden doğrulanmadı |
| Kim ve Oldham, 2020 | Crossref: Hyojin Kim ve Emily Oldham, DOI 10.3390/en13071575 | Nem sınırlılığı desteklenir | Depo kaynakçasındaki “Kim, J.” adı Crossref ile uyuşmaz |
| Ahmed vd., 2017 | Crossref: Kaiser Ahmed, Jarek Kurnitski, Bjarne Olesen | 82,8 W mertebesi tabloyla desteklenir | 0,15 kW VARSAYIM kalır |
| Yurtseven vd., 2014 | Crossref beş yazar: Yurtseven, Erkin, Acuner, Mete, Onaygil | Aç-kapa mekanizması desteklenir | Depo kaynakçası Onaygil’i eksik bırakmış |
| Wang vd., 2024 | Crossref yazarları doğrulandı; çevrimiçi 2024, basılı 2025 | Rebound’un ayrıca ölçülmesi desteklenir | Kaynakçada yıl tek seçilmeli |
| Yu vd., 2024 | Crossref yılı 2024; altı yazar | Adalet bağlamı desteklenir | Depo kaynakçasındaki yazar adları Crossref ile uyuşmaz |
| IEC, 2018 | IEC 60076-7:2018 kapsamı doğrulandı | Isıl yaşlanma bağlamı desteklenir | Trafo sayılarını doğrulamaz |
| Kueck ve Kirby, 2008 | OSTI kaydı bu iki yazarı gösterir; dergi makalesi dört yazarlıdır | Saha ve kademeli geri yükleme desteklenir | Dergi künyesi kullanılacaksa dört yazar yazılmalı |
| Efron, 1979 | Crossref: B. Efron, DOI 10.1214/aos/1176344552 | Bootstrap yöntemi desteklenir | 10.000 tekrar ve tohum 2204 bu kaynaktan gelmez |

Yöntem metninde Xu vd. (2024), Agah vd. (2024), Alwan vd. (2026) ve Liao vd. (2026) atfı yoktur. Bu kayıtlar depo kaynakçasında durur. Yazar adları Crossref ile karşılaştırıldığında depo listesi hatalıdır:

- Xu, Weng ve Huang için depo baş harfleri Crossref ile uyuşmaz. Doğru adlar Shichao Xu, Shengxuan Weng ve Xinwei Huang’dır.
- Agah vd. için depo “Agah, S. M.” yazar. Crossref adı Nora Agah’tır. Yazarlar Nora Agah, Eve Tsybina, Viswadeep Lebakula, Justin Hill, Jeff Munk ve Helia Zandi’dir.
- Alwan vd. için depo baş harfleri eksiktir. Crossref adları Sabah Hasan Alwan, Naghi Rostami ve Mohammad Reza Feyzi’dir.
- Liao vd. için depo baş harfleri Crossref ile uyuşmaz. Doğru adlar Yuan Liao, Gaurav Yadav, Justin McCann ve Nate Kendall’dır.

Bu turda kontrol edilen DOI’lerde Crossref geri çekme kaydı görülmedi. Geri çekme denetimi yalnız Crossref `update-to` alanına bakılarak yapılmıştır.

## 8. Doğrulanamayan veya sınırlı noktalar

- Lu (2012) tam metni açılmadı. 1R1C atfı doğrulanmadı.
- Oliveira vd. (2019) ve Xu vd. (2024) için tam metin okunmadı; değerlendirme özete dayanır.
- Charan Teja S ve Yemula (2020) için yayıncı tam metni açılmadı. Sayılar Semantic Scholar’daki özetten alınmıştır.
- Oh (2026) için makale sayfası ve özet okundu; sayısal sonuçlar bu belgeye alınmadı.
- Olgun (2009) tezinin tam metni satır satır okunmadı. Tez numarası 268320 tezara kaydından alınmıştır; YÖK ekranından ayrıca doğrulanmamıştır.
- DergiPark gelişmiş araması yapılmadı. Web araması birkaç Türkçe kayıt gösterdi. “DergiPark’ta hiç yayın yok” sonucu çıkarılamaz.
- YÖK Ulusal Tez Merkezi’nin 2026 arama ekranı doğrudan taranmadı.
- Çakmak ve Altaş (2020) makalesinde ikinci yazar İsmail Hakkı Altaş’tır. Crossref kaydı “İsmail ALTAŞ” gösterir. APA listesinde makaledeki ad kullanılmıştır.
- IEC 60076-7 tam metni satın alınmadı; kapsam yayıncı özetinden okundu.
- Açık olmayan IEEE makalelerinde sayısal sonuç, özetin dışına taşınmadı.
- 2026 tarihli bazı kayıtlar yeni olduğu için atıf etkisi henüz oluşmamıştır. Bu, kaydın geçersiz olduğu anlamına gelmez.

## 9. APA kaynakça

Agah, N., Tsybina, E., Lebakula, V., Hill, J., Munk, J., & Zandi, H. (2024). Synchronization and rebound effects in residential loads. *IEEE Open Access Journal of Power and Energy, 11*, 676–689. https://doi.org/10.1109/OAJPE.2024.3432389

Adhikari, R., Pipattanasomporn, M., & Rahman, S. (2018). An algorithm for optimal management of aggregated HVAC power demand using smart thermostats. *Applied Energy, 217*, 166–177. https://doi.org/10.1016/j.apenergy.2018.02.085

Ahmed, K., Kurnitski, J., & Olesen, B. (2017). Data for occupancy internal heat gain calculation in main building categories. *Data in Brief, 15*, 1030–1034. https://doi.org/10.1016/j.dib.2017.10.036

Alwan, S. H., Rostami, N., & Feyzi, M. R. (2026). The investigation of thermal behaviour of distribution transformers under harsh environmental conditions and impact on loading process. *IET Electric Power Applications, 20*(1), e70224. https://doi.org/10.1049/elp2.70224

Bashash, S., & Fathy, H. K. (2011). Modeling and control insights into demand-side energy management through setpoint control of thermostatic loads. In *Proceedings of the 2011 American Control Conference* (pp. 4546–4553). IEEE. https://doi.org/10.1109/ACC.2011.5990939

Callaway, D. S. (2009). Tapping the energy storage potential in electric loads to deliver load following and regulation, with application to wind energy. *Energy Conversion and Management, 50*(5), 1389–1400. https://doi.org/10.1016/j.enconman.2008.12.012

Charan Teja S, & Yemula, P. K. (2020). Architecture for demand responsive HVAC in a commercial building for transformer lifetime improvement. *Electric Power Systems Research, 189*, 106599. https://doi.org/10.1016/j.epsr.2020.106599

Curtis, M., Smith, S. T., & Torriti, J. (2021). Development of a profile-based electricity demand response estimation method: An application based on UK hotel chillers. *Energy and Buildings, 246*, 111071. https://doi.org/10.1016/j.enbuild.2021.111071

Çakmak, R., & Altaş, İ. H. (2020). Türkiye’deki müşterilerin akıllı şebekelerde yük kaydırmaya dayalı talep tarafı yönetimine tepkileri. *Karadeniz Fen Bilimleri Dergisi, 10*(2), 395–416. https://doi.org/10.31466/kfbd.818410

Efron, B. (1979). Bootstrap methods: Another look at the jackknife. *The Annals of Statistics, 7*(1), 1–26. https://doi.org/10.1214/aos/1176344552

Erdinç, O., Taşcıkaraoğlu, A., Paterakis, N. G., Eren, Y., & Catalão, J. P. S. (2017). End-user comfort oriented day-ahead planning for responsive residential HVAC demand aggregation considering weather forecasts. *IEEE Transactions on Smart Grid, 8*(1), 362–372. https://doi.org/10.1109/TSG.2016.2556619

International Electrotechnical Commission. (2018). *Power transformers—Part 7: Loading guide for mineral-oil-immersed power transformers* (IEC 60076-7:2018).

Kim, H., & Oldham, E. (2020). Characterizing variations in the indoor temperature and humidity of guest rooms with an occupancy-based climate control technology. *Energies, 13*(7), 1575. https://doi.org/10.3390/en13071575

Kirby, B., Kueck, J., Laughner, T., & Morris, K. (2008). Spinning reserve from hotel load response. *The Electricity Journal, 21*(10), 59–66. https://doi.org/10.1016/j.tej.2008.11.004

Kueck, J. D., & Kirby, B. J. (2008). *Spinning reserve from hotel load response: Initial progress* (ORNL/TM-2008/217). Oak Ridge National Laboratory. https://www.osti.gov/biblio/941052

Liao, Y., Yadav, G., McCann, J., & Kendall, N. (2026). Distribution transformer thermal model verification, dynamic rating, and load modeling. In *2026 IEEE Rural Electric Power Conference (REPC)* (pp. 60–69). IEEE. https://doi.org/10.1109/REPC71040.2026.00017

Lu, N. (2012). An evaluation of the HVAC load potential for providing load balancing service. *IEEE Transactions on Smart Grid, 3*(3), 1263–1270. https://doi.org/10.1109/TSG.2012.2183649

Oh, E. (2026). A rebound-aware net-reduction accounting framework for sustainable demand response measurement and verification in grid-interactive commercial buildings. *Sustainability, 18*(14), 7154. https://doi.org/10.3390/su18147154

Olgun, B. (2009). *Turizm bölgelerinde elektrik enerji tüketimi ve talep tarafı yönetiminin modellenmesi* [Doktora tezi, Yıldız Teknik Üniversitesi]. Yıldız Teknik Üniversitesi Açık Arşivi. https://dspace.yildiz.edu.tr/entities/publication/bd9f36bf-d6d4-4e84-ab5b-b2215d5e870e

Oliveira, D. B. S. de, Rodrigues, J. H. da R., Leites, T. N., Pica, C. Q., Sanches, A. M., Camello, I., Souza, B. P. de, Glória, L. L., & Oliva, N. de A. (2019). Analysis of the feasibility of demand response on HVAC systems in Brazil: Application for the hotel sector. In *2019 IEEE PES Innovative Smart Grid Technologies Conference—Latin America (ISGT Latin America)* (pp. 1–6). IEEE. https://doi.org/10.1109/ISGT-LA.2019.8895487

Palensky, P., & Dietrich, D. (2011). Demand side management: Demand response, intelligent energy systems, and smart loads. *IEEE Transactions on Industrial Informatics, 7*(3), 381–388. https://doi.org/10.1109/TII.2011.2158841

Şahin Akıncı, G., & Eren, Y. (2022). Hibrit güç sistemi ile iklimlendirme yüklerinin optimal işletim modeli ve hastane iklimlendirme yükleri için talep cevabı uygulaması. *Mühendislik Bilimleri ve Tasarım Dergisi, 10*(2), 574–586. https://doi.org/10.21923/jesd.1060346

Wang, R., Xin, X., Liu, J., Lu, S., Sun, Y., & Zhao, W. (2025). Quantitative method and influencing factors analysis of demand response performance of air conditioning load with rebound effect. *Building Simulation, 18*(2), 295–320. https://doi.org/10.1007/s12273-024-1208-4

Wohlfarth, K., Klobasa, M., & Eßer, A. (2019). Setting course for demand response in the service sector. *Energy Efficiency, 12*(1), 327–341. https://doi.org/10.1007/s12053-018-9728-3

Xu, S., Weng, S., & Huang, X. (2024). Distributed regulation strategy for demand response considering fair comfort level and power sharing for heterogeneous inverter air conditioners. In *2024 43rd Chinese Control Conference (CCC)* (pp. 7136–7141). IEEE. https://doi.org/10.23919/CCC63176.2024.10661856

Yu, Z.-W., Ding, L., Kong, Z.-M., Liu, Z.-W., Hu, P., & Xiao, Y. (2024). A distributed coordinated framework with fair comfort level sharing for inverter air conditioner in auxiliary services. *IEEE Transactions on Smart Grid, 15*(3), 2776–2790. https://doi.org/10.1109/TSG.2023.3321654

Yurtseven, M. B., Erkin, E., Acuner, E., Mete, S., & Onaygil, S. (2014). An experimental investigation of energy saving potentials for room type variable-speed air conditioners in public offices: A case study from Istanbul. *Energy and Buildings, 68*, 165–171. https://doi.org/10.1016/j.enbuild.2013.09.020

Wang kaydı çevrimiçi olarak 2024’te yayımlanmıştır. APA listesinde basılı cilt yılı 2025 kullanılmıştır. Raporda tek yıl seçilmelidir.

## 10. Bu belgenin sınırı

Bu araştırma Giriş metni değildir. `proje.docx` içine aktarılmamıştır. Kaynaklar, öğrenci ve danışman tarafından tam metinden yeniden kontrol edilmeden rapora alınmamalıdır. ÜYZ aracı Grok 4.7, tarama, künye kontrolü ve bu belgenin taslağı için kullanılmıştır.
