# Sayısal parametreler

Bütün tabloların sütunları sembol, birim, değer, aralık veya duyarlılık ve kullanımdır. **HESAP olarak işaretlenen birim dönüşümleri ve türetilmiş örnekler dışında her satır VARSAYIM**. Bu etiket tasarım seçimlerini de kapsar. HESAP satırları girdi varsayımlarını doğrulamaz. Tire ayrı bir aralık verilmediğini gösterir.

## Oda ve inverter

| Sembol | Birim | Değer | Aralık | Kullanım |
|---|---|---|---|---|
| Model | yapı | 1R1C | — | Tek ısıl düğüm ([Callaway 2009; Lu 2012](12-kaynakca.md)) |
| Δt | dk | 1 | karşılaştırma 10 sn | Fizik adımı |
| R | K/kW | 25 | 17,5–32,5 (±%30) | Isıl direnç (VARSAYIM) |
| C | kWh/K | 0,5 | tek oda 0,1 ve 1,5; otel 0,35–0,65 (±%30) | Isıl kapasite (VARSAYIM) |
| Qᵢ | kW | 0,15 | — | İç kazanç (mertebe: [Ahmed vd. 2017](12-kaynakca.md), 82,8 W/kişi duyulur) |
| G | kW | 0,4 | 0–0,4 | Gündüz sinüs tepesi (VARSAYIM) |
| Tₐ | °C | günlük sinüs | 27–37 ve 29–40 | Her iki profilin tepesi 15.00 (VARSAYIM) |
| Q | kW ısıl | çalışırken 0,6–3,0 | kapalı 0 | Duyulur kapasite (2,5 kW sınıfı 1,0–3,0 kW: [MHI SRK25ZS-S](12-kaynakca.md); 0,6 kW VARSAYIM) |
| COP | oran | 3 | 2,5 ve 4 | Sabit katsayı (nominal EER 4,03 @35 °C: [MHI SRK25ZS-S](12-kaynakca.md); sabitlik VARSAYIM) |
| Pᵦ | kW | 0,01 | — | Bekleme (VARSAYIM) |
| Kₚ | kW/K | 1 | 0,5 ve 2,0 (duyarlılık) | PI oransal kazanç (VARSAYIM) |
| Tᵢ | dk | 20 | 10, 40 ve 60 (duyarlılık) | İntegral süresi (VARSAYIM) |
| τ | dk | 3 | — | Kapasite tepki zaman sabiti (VARSAYIM) |
| b | °C | ±0,5 | ±0,25 ve ±0,75 (duyarlılık) | Asgari kapasite aç-kapa bandı (VARSAYIM) |
| tₐç, tₖₐₚ | dk | 3, 3 | — | Asgari çalışma ve durma (VARSAYIM) |

## Fizik deneyi ve geçiş

| Sembol | Birim | Değer | Aralık | Kullanım |
|---|---|---|---|---|
| D | saat | 24 | — | Tek oda koşusu ve günlük periyot |
| Tₛ | °C | 23 | — | Tek oda tercihi |
| Δu | °C | +1 | — | Tek oda ve otel komutu |
| I | saat | 14.00–14.15 | — | Tek oda geçici komutu |
| tᶠ | dk | 60 | — | Ayrı fizik testi |
| εᴱ | % | <0,1 | — | Isıl enerji dengesi bağıl hatası |
| εᵀ | °C | <0,05 | — | Adım kıyasında sıcaklık farkı |
| εᵂ | % | <1 | — | Adım kıyasında günlük elektrik enerjisi farkı |
| W | dk | 15 | 0,25 saat (HESAP) | Otel ortalaması ve sayaç kontrolü |
| Ptest | kW | 12 | — | Sabit yük |
| Etest | kWh | 3 | 12 × 0,25 (HESAP) | Sayaç kontrolü |

## Tek oda başlangıcı ve ölçüm kararları

| Sembol | Birim | Değer | Aralık | Kullanım |
|---|---|---|---|---|
| D₀ | saat | D = 24 | — | VARSAYIM · Önceki gün 00.00’dan itibaren Tₛ ile dengeleme |
| T₀ | °C | Tₛ = 23 | — | VARSAYIM · Dengeleme başında oda tercihte |
| A₀ | K·dk | 0 | — | VARSAYIM · Önceden birikmiş PI hatası yok |
| Başlangıç | durum | kapalı, Q = 0, tₖₐₚ dolmuş | — | VARSAYIM · Yapay ilk kilit yok |
| Gündüz | saat | 06.00–18.00 | — | VARSAYIM · Öğle çevresinde simetrik yarım gün |
| Δtₖ | dk | 1 | — | VARSAYIM · Her iki fizik adımında aynı PI ve termostat örneklemesi |
| tᶠ başlangıcı | saat | I başlangıcı = 14.00 | — | VARSAYIM · İki komut aynı koşulda başlar |
| Tₕ | °C | Tₛ + Δu = 24 | — | VARSAYIM · Komut süresinde yeni ayara ilk erişim |
| Eₚ | kWh ısıl | Σ(\|Tₐ−T\|/R + \|Qᵢ\| + \|güneş\| + \|Q\|) Δt | — | VARSAYIM · Brüt ısıl alışveriş, Δt saat |
| Dönüş gözlemi | dk | tₚ = 120 | — | VARSAYIM · Her komutun kendi bitişinden itibaren |

## Otel ve kontrol

| Sembol | Birim | Değer | Aralık | Kullanım |
|---|---|---|---|---|
| n | oda | 1 → 25 → 100 | — | Geliştirme sırası |
| Tₘ | °C | düzgün | 22–25 | Otelde tercih |
| d | % | 80 geliştirme | 60 ve 90 ana deney | Doluluk |
| p | % | 70 | — | Dolu odalarda izin |
| H | kW | 40 | ±%5 gürültü | Klima dışı yük |
| δₐ | °C | 0 tahmin | gerçek ±1 | Dış hava sapması |
| ΔTᵤ | °C | +1 | — | Tercihe göre konfor üst sınırı |
| m | °C | 0,3 | 0 ve 0,5 | Tahmin payı |
| O | saat | 12.30–14.30 | günde 1 olay | Bildirim 12.15 (15 dk önce) |
| tₘₐₓ, tᵣ | dk | 15, 15 | — | Azami müdahale ve asgari dinlenme |
| Δk, Δg | dk | 5, 1 | — | Seçim ve koruma |
| r | % | 5, 10, 15 | — | İstenen azaltım |
| wₚ, wᵧ, wₜ | oran | 0,5, 0,3, 0,2 | her girdi 0–1 | Güç, ters geçmiş yük, geçen süre |
| tₒ | saat | 14.30 | — | Ortak dönüş |
| tₛ | saat | 14.30, 14.35, 14.40 | 3 grup | Kademeli dönüş |
| tₑ | saat | 14.15, 14.20, 14.25 | tₛ − 15 dk (HESAP) | İlgili dönüş için en erken başlangıç |
| Çakışma | dk | 12.30–14.30 = 120 | 120 > 15 (HESAP) | Erken başlayan oda ortak bitişe kadar tutulamaz |

## Aşama 2A normal küçük otel

| Sembol | Birim | Değer | Aralık | Kullanım |
|---|---|---|---|---|
| n₂ₐ | oda | 25 | Yapılandırılabilir | Kullanıcı onaylı geliştirme büyüklüğü |
| d₂ₐ | % | 80 | — | 20 dolu ve 5 boş oda (HESAP) |
| p₂ₐ | % | 100 | Yapılandırılabilir | Yalnız dolu odaların izin alanı. 20 izinli oda (HESAP) |
| D₀, D | saat | 24, 24 | — | Dengeleme ve ölçüm. Ölçümde 1.440 adet 1 dk aralığı (HESAP) |
| W | dk | 15 | — | 00.00’dan itibaren ardışık, örtüşmesiz ortalamalar |
| H₂ₐ | kW | 10 | ±%5 | VARSAYIM · Trafo örneğinde kullanılan 40 kW değerinin 100 odaya ait olduğu varsayılır ve oda sayısıyla doğrusal ölçeklenir. 40 × 25/100 = 10 kW (HESAP) |
| Gürültü | oran | U(−%5, +%5) | her dakika | VARSAYIM · Ayrı tohum akışıyla bağımsız, iki hava profilinde aynı tohum için eşleştirilmiş |
| T₀ | °C | Dolu Tₘ, boş Tₛ = 23 | — | VARSAYIM · Dengeleme başında. Klima kapalı ve durma kilidi tamamlanmış, PI integrali sıfır |
| Qᵢ (boş) | kW ısıl | 0 | — | VARSAYIM · Boş odada iç kazanç ihmal edilir. İletim ve güneş sürer |
| P (boş) | kW elektrik | 0 | — | VARSAYIM · Boş oda klimasının beslemesi kapalı. Dolu odanın bekleme gücü Pᵦ |
| Dolu ve izinli oda sayısı | oda | ⌊oran × uygun oda + 0,5⌋ | — | VARSAYIM · En yakın tam sayı, yarım yukarı. Tohumlu permütasyonla dağıtım |

**VARSAYIM** · Normal 2A koşusu iki belgelenmiş sinüs profili için ayrı dış hava hatası eklemeden yürütülür. Aynı tohum, iki profilde de aynı oda/misafir özelliklerini ve aynı klima dışı yükü üretir. R, C ve Tₘ belgelenmiş aralıklarından düzgün çekilir. Her sabit koşuda doluluk, izin ve özellikler gün boyunca korunur.

## Deney ve değerlendirme

| Sembol | Birim | Değer | Aralık | Kullanım |
|---|---|---|---|---|
| s | tohum | geliştirme 1–10 | test 101–110 | Ayrık kümeler |
| B | blok | 120 | 2 hava × 2 doluluk × 3 hedef × 10 tohum (HESAP) | Ana deney |
| M | koşu | 720 | 120 × 6 kol (HESAP) | Ek referans hariç |
| J | yüzdelik | P90−P10 | üst %10 payı | Adalet |
| tₚ | dk | 120 | — | Olay bitiminden itibaren ek tepe |
| α | % | 95 | — | Blok bootstrap güven düzeyi |
| δ | yüzde puan | ≤2 | — | Hedef başarısında mutlak fark |

## Sanal trafo ve örnek denetimi

| Sembol | Birim | Değer | Aralık | Kullanım |
|---|---|---|---|---|
| N | kVA | 500 | 450, 500, 630 | Anma gücü |
| f | oran | 0,95 | — | Sabit ortak güç faktörü |
| a | % | 5 | 2 ve 10 | Plan payı · Aktif tavan = 500 × 0,95 × 0,95 = 451,25 kW (HESAP) |
| Pₖₗᵢₘₐ,ₒ𝒹ₐ | kW | 0,35 | 0,33 (27–37 °C) · 0,37 (29–40 °C) | Tek oda modelinin 14.00–16.00 normal ortalaması (HESAP; eski 0,75 kW/oda varsayımı ~2,1 kat yüksek olduğu için düzeltildi) |
| Klima yükü | kW | 80 × 0,35 = 28,0 (HESAP) | 26,4–29,6 kW | Geliştirme doluluğu (%80), boş cihazlar kapalı, gürültüsüz |
| Bₜ (ulaşılabilir) | kW | 400 | tepe 15.00 | Ana hedef senaryosu: taban 400 + 40 = 440 kW; toplam 468 kW (492,63 kVA); tavan aşımı 16,75 kW ≤ 28 kW klima esnekliği (HESAP) |
| Bₜ (stres) | kW | 420 | tepe 15.00 | Fiziksel olarak ulaşılamayan stres senaryosu: taban 420 + 40 = 460 kW > 451,25 kW; klima sıfır olsa bile 8,75 kW açık kalır (HESAP) |

## Aşama 2B · 25 odada A ve D

2A doluluk, izin, dış hava, taban yük, adım ve tohumlarını koru. [Otel zamanlaması ve ağırlıkları](#otel-ve-kontrol) geçerli. Bildirimde ilk pencere tahmin edilir. Gerçekleşen yükte ±%5 gürültü, tahminde 10 kW sabit taban kullanılır.

- **VARSAYIM** · Her atama turunda (`selection_step`) uygun adaylar için pencere katkısı ve geçmiş °C·dk ayrı ayrı min–maks ölçeklenir; geçmiş puanı ters çevrilir ve eşit değerlerde 1 olur. Hiç seçilmeyenler (`None`) süre puanında 1 alır; aynı havuzda daha önce seçilmiş odalar varsa bu odalar `[min(elapsed, tᵣ), max(elapsed) + tᵣ]` aralığında ölçeklenir (yeni dinlenmeden çıkan oda `0` puan alır ve hiç seçilmemiş odanın önüne geçemez). Eşit toplamda küçük oda numarası önce gelir.
- **VARSAYIM** · Konfor tahmini komutun bitiminden sonra da bir tam dinlenme süresi (15 dk, 5τ) sürer. Bu süre birinci dereceden kapasite geçişinin yaklaşık %99,3’ünü ve ilk yeniden seçim anını kapsar. Gerçek sıcaklık gün sonuna kadar izlenir.
- **VARSAYIM** · Son 15 dk pencerede (`14.15`, `14.20`, `14.25`) üç kademeli dönüş grubuna (`14.30`, `14.35`, `14.40`) pay ayırmak için mevcut açığın sırasıyla `1/3`, kalanın `1/2` ve tamamı hedeflenir. Süre ve konfora uyan gruplardan en az dolu olanı, eşitlikte erken saat seçilir.
- **VARSAYIM** · Herhangi bir dolu oda eksik veri (`missing`) veya sonlu olmayan sıcaklık bildirirse o dakikada otel güç tahmini yapılmaz (`gap_kw = None`).
- **VARSAYIM** · Dış hava sapması alt deneyinde (`hava-sapmasi.csv`) her tohum için bağımsız akışla (`spawn_key=(3,)`) sabit günlük `δₐ ~ U(−1, +1) °C` sapması gerçekleşen A ve D koşularına ortak uygulanır; tahmin ve kontrolcü `δₐ = 0` görür.
- **VARSAYIM** · Gerçek mutlak sıcaklık sapması ve üst sınır aşımı dakika sonlarında toplanır. Komut sonrası artış fiilî bitiş sıcaklığına göre ilk 15 dakikadaki en yüksek pozitif artıştır. Yüzdelikler doğrusal ara değerle hesaplanır.

## A, D ve E ölçek doğrulaması

**VARSAYIM** · Bu karşılaştırma 2A ve 2B'nin %80 doluluk, dolularda %100 izin, doğrusal 40 kW / 100 oda, dakikalık ±%5 yük gürültüsü ve yarım yukarı yuvarlama kurallarını kullanır. Otel 1–100 oda kabul eder. Geliştirme 25 odada 1–10, bağımsız sınama 25, 50 ve 100 odada 101–110 tohumlarıyladır. İki sinüs ve Antalya, %5, %10 ve %15 hedeflerinde çalışır. Geliştirmede sapma 0 °C, bağımsız sınamada ölçüm günü sapması −1, 0 ve +1 °C'dir. Panel, sapma açıkken [2B'nin tohumlu sürekli dağılımını](#aşama-2b--25-odada-a-ve-d) korur.

**VARSAYIM** · E her 5 dakikada `D` ile aynı aday bitiş kümesini (`possible_ends(start)`) ve zorunlu azami müdahale süresi `tₘₐₓ = 15 dk` sınırını (`start < e ≤ start + 15`) kullanır; aday kazancı yalnız olay pencereleri (`12.30–14.30`) üzerinden hesaplanır. Aday ve aktif komutların tahmin ufku, içinde bulunulan sabit pencerenin sonundan itibaren 4 pencere daha sürer. Böylece bitişten sonra en az 45 dakika kapsanır. Sıcaklık tepesinin tercih + 0,7 °C'ye ulaşması adayı eler. E ölçümde de bu değere ulaşınca erken keser. İhlal hesabı tercih + 1 °C üzerinden yapılır.

**VARSAYIM** · Gürültüsüz normal tahminin günlük maksimumu P, pencere tahmini Nᵢ olsun. İlk seçimde (`12.30`) güncel durumdan hesaplanan komutsuz ilk pencere gücü ile N₁ arasındaki fark b'dir. E'nin pencere tavanı `14.30` öncesi pencerelerde **b + Nᵢ − 0,015 P** (`event_margin = −0,015`), `14.30` ve sonrasında **b + Nᵢ + 0,06 P** (`post_margin = 0,06`) olarak kalibre edilmiştir; uygun bitiş varyantları **kazanç − 0,8 · dönüş_ek_gücü − 2,0 · aynı_bitiş_sayısı** puanıyla seçilir (`ReboundParameters(0.06, 0.8, 2.0, -0.015)`). Tavan gerçekleşen günlük tepeyi garanti etmez. Olay hedefi tüm kollarda (1 − r) Nᵢ olarak kalır.

**VARSAYIM** · Antalya, çalışma için oluşturulan çevrimdışı bir yaz günü örneğidir. Aşağıdaki değerler saha verisi, meteorolojik normal veya TMYx kaydı değildir. Her dizi 00.00'dan 24.00'a kadar saat başlarını kapsar. Dakika ortasına doğrusal ara değerleme uygulanır. Güneş çarpanı, odaya giren tepe ısıl kazançla çarpılır. Işınım ölçümü olarak yorumlanmaz.

| Girdi | 00.00–12.00 | 13.00–24.00 |
|---|---|---|
| Dış sıcaklık (°C) | 29, 28, 28, 27, 27, 26, 26, 27, 28, 30, 32, 33, 34 | 35, 36, 36, 35, 34, 33, 32, 31, 30, 30, 29, 29 |
| Güneş çarpanı (%) | 0, 0, 0, 0, 0, 0, 0, 10, 32, 53, 72, 88, 97 | 100, 92, 78, 56, 33, 14, 3, 0, 0, 0, 0, 0 |

**VARSAYIM** · Hücre başına 10.000 eşleştirilmiş bootstrap örneği, rastgele sayı üreteci tohumu 2204. [Ölçütler](08-deney-tasarimi-ve-metrikler.md) ve [sonuçlar](dogrulama/README.md).

## F ve F0 · Trafo bütçesi deneyi

**VARSAYIM** · [Deney](trafo/ongorucu/README.md) için 100 oda, 80 dolu, dolularda tam izin,
40 kW taban ve bağımsız ±%5 gürültü kullanılır. Hedef %10. İki sinüs profili
(27–37 ve 29–40 °C), gerçekleşen hava sapması −1, 0 ve +1 °C. Geliştirme 1–10,
kör sınama 201–220. Her tohumda tüm profiller, sapmalar, dış yükler ve kollar
eşleşir. %95 aralıklar için yukarıdaki 10.000 tekrar ve 2204 tohumu kullanılır.

**VARSAYIM** · 400 ve 420 kW sabit yüklerin yanında aşağıdaki dış yük dakika
başlarında doğrusal enterpolasyonla hesaplanır. Profil önceden bilinen bir tarife
gibi tüm kollarda aynıdır. Dış yük tahmin hatası bu deneyde sıfırdır.

| Saat | 00.00 | 08.00 | 11.30 | 12.30 | 13.00 | 14.30 | 15.00 | 15.30 | 16.30 | 20.00 | 24.00 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dış yük (kW) | 330 | 370 | 395 | 404 | 407 | 404 | 404 | 404 | 400 | 380 | 330 |

**VARSAYIM** · Dakika bütçesi 475 kW eksi dış yük eksi 2 kW (40 kW × %5)
gürültü payıdır. Her 5 dakikada mevcut sabit pencere için kalan dakikaların
ortalama bütçesi ile otel hedefinin büyüğü karar eşiğidir. Karşılaştırmada hedef
hâlâ normal tahminin %90’ıdır. 12.15 yalnız bildirim, 12.30–14.25 karar zamanlarıdır.
İzinli ve uygun odalardan günlük komut almamış olanları oda numarası eksi karar
dakikasının oda sayısına göre kalanı artacak şekilde sırala. İlk 15 adayı dene,
adım başına en fazla 2 odayı başlat. Komut +1 °C ve 5 dk sürer. 14.25’te başlayanların
süresine oda numarasının 3 ile bölümünden kalan × 5 dk eklenir. Oda başına
tek komut, 15 dk üst sınırı, 15 dk dinlenme, 3 dk kilit, +0,7 °C tahmin ve
erken kesme sınırı geçerlidir. Oda tahmini her iki kolda 60 dk sürer.

**VARSAYIM** · Öngörülen otel gücünün dakika bütçesi üzerindeki pozitif farkının
karesini her dakika için topla. F0 ilk 5 dakikayı, F tüm 60 dakikayı hesaba katar.
14.30 itibarıyla ağırlık 1’den 1,5’e çıkar. Adayın hem bu toplamı hem mevcut
15 dk pencere ortalamasını düşürmesi gerekir. Kabulden sonra toplam güç
tahminine adayın değişimini ekle. 14.30 sonrası yeni komut verilmez.

**VARSAYIM** · Değişken pikte A’nın anmayı aştığı günlerin en az %90’ında tam
önleme hedeflenir. Günlük aşım enerjisi ve süresi, olay ve dönüş bileşenleri,
0 °C·dk ihlal, D’ye göre ek pik düşüşü, P90−P10 ≤ 0,025 °C ve üst %10 payı
≤ %20 birlikte incelenir. Müdahalesiz günlerde pay tanımsızdır. İkincil ölçüler
olay azaltımı ≥ 2 kW ve ≥ %3, ek pik ≤ 2 kW ve D’ye göre ≥ %75 düşüş,
günlük 15 dk otel tepesi ≤ A. Tam önlemede eşik üstü dakika ve kWh sıfırdır.
