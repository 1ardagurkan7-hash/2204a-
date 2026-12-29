# TÜBİTAK 2204-A · Sonuç ve Tartışma Hazırlık Dosyası

Bu belge, **Otel Klima Yükü Yönetimi** projesinin **Sonuç ve Tartışma** bölümünü yazmadan önce tüm deney kayıtlarını derinlemesine çözümlemek için hazırlanmış teknik çalışma notudur. Rapor metninin kendisi değildir; her yorum ilgili deney kaydına (CSV, kod veya araştırma belgesi) bağlanmış ve **deneysel olarak gösterilen mekanizmalar** ile **olası açıklamalar** açıkça ayrılmıştır.

- **Kapsam ve kaynak tabanı:** Depo `main` dalı (`ff59a4f` / rapor brifingi tabanı `90309f4`), [`RAPOR_BRIFING.md`](RAPOR_BRIFING.md), [`proje.docx`](proje.docx), [`docs/sablonlar/TUBITAK-2204-A-Proje-Yazma-Sablonu-2026-2027.docx`](docs/sablonlar/TUBITAK-2204-A-Proje-Yazma-Sablonu-2026-2027.docx), [`docs/parametreler.md`](docs/parametreler.md), [`docs/02-literatur-ve-ozgunluk.md`](docs/02-literatur-ve-ozgunluk.md), [`docs/11-riskler-ve-sinirliliklar.md`](docs/11-riskler-ve-sinirliliklar.md), tüm deney README’leri, `src/tek_oda/` ve `src/otel/` kaynak kodları ile kayıtlı CSV dosyaları.
- **Uygulanan bilimsel analiz çerçevesi:** `scientific-critical-thinking` (kanıt–yorum ayrımı ve karıştırıcı denetimi), `claim-stress-test` (iddiaların karşı örneklerle sınırlandırılması), `scientific-writing-nature` (bulgu–hipotez–sınırlılık–öneri zinciri) ve `academic-turkish` (ölçülü bilimsel dil ve birim/sayı tutarlılığı).
- **Değişmez ilke:** Tüm bulgular sentetik simülasyon çıktısıdır. Gerçek otel ölçümü, trafo ısıl ömrü veya elektrik kesintisinin önlendiği iddia edilmez.

---

## 1. Her Deney Aşamasının Bilimsel Anlamı

Proje, tek bir odanın ısıl-elektriksel davranışından başlayıp 100 odalı bir otelin 500 kVA sanal trafoya yansımasına uzanan yedi ardışık deney katmanından oluşur. Her aşama, bir sonraki aşamanın varsayım veya darboğazını ortaya çıkaran basamaklı bir bilimsel sorgulama kurar:

| Aşama | Kaynak Kayıt | Örneklem / Birim | Bilimsel İşlevi ve Temel Anlamı |
|---|---|---|---|
| **1. Tek Oda ve Duyarlılık** | [`docs/tek-oda/ozet.csv`](docs/tek-oda/ozet.csv), [`korumali.csv`](docs/tek-oda/korumali.csv), [`analitik.csv`](docs/tek-oda/analitik.csv), [`duyarlilik.csv`](docs/tek-oda/duyarlilik.csv) | 2 hava profili, deterministik (tohum yok) | 1R1C + PI inverter modelinin sayısal tutarlılığını (`60 s / 10 s` yakınsama oranı `6,00`, enerji dengesi hatası `< %1,28×10⁻¹³`) doğrular. `+1 °C` komutun gerçekte **aç-kapa kesintisi** (`15/15 dk` kapalı) ürettiğini, geri dönüşün `~59–61 dk` sürdüğünü, `m = 0,30 °C` güvenlik payının atalet kaynaklı ihlali sıfırladığını ve ikincil pikin hem `C` hem PI ayarlarına (`Kₚ`, `Tᵢ`) güçlü biçimde bağlı olduğunu gösterir. |
| **2. Aşama 2A · 25 Oda Normal (A)** | [`docs/kucuk-otel/ozet.csv`](docs/kucuk-otel/ozet.csv), [`docs/kucuk-otel/README.md`](docs/kucuk-otel/README.md) | 20 koşu (2 profil × 10 geliştirme tohumu `1–10`) | Müdahalesiz otelin günlük yük tabanını kurar. Klima dışı sabit yükün (`10 kW ±%5`, VARSAYIM) günlük enerjinin `%66,3–%71,0`’ini oluşturduğunu ve 20 koşunun tamamında 15 dakikalık güç tepesinin `12.15–13.45` arasında oluştuğunu göstererek `12.30–14.30` olay penceresini gerekçelendirir. |
| **3. Aşama 2B · 25 Odada A vs D** | [`docs/kucuk-otel/2b/kosular.csv`](docs/kucuk-otel/2b/kosular.csv), [`pencereler.csv`](docs/kucuk-otel/2b/pencereler.csv), [`hava-sapmasi.csv`](docs/kucuk-otel/2b/hava-sapmasi.csv) | 60 eşleştirilmiş A/D günü + 60 sapma günü (10 geliştirme tohumu) | Klasik puanlı yönetimin (D) otel ölçeğindeki temel ödünleşimini açığa çıkarır: D olay ortalamasını düşürür ve `±1 °C` dış hava sapmasında bile konfor ihlalini `0 °C·dk` tutar; ancak 60 günün 57’sinde olay içi tepe A’yı geçer ve 60 günün tamamında günlük 15 dk tepe dönüşte yükselir (`21,023–22,062 kW`). Ayrıca `%5/%10/%15` hedeflerinin yalnızca ilk pencerelerde tutabildiğini, olay içi toparlanma birikimi nedeniyle sürdürülemediğini gösterir. |
| **4. Aşama 2C · Altı Kollu Ablasyon** | [`docs/kucuk-otel/2c/kosular.csv`](docs/kucuk-otel/2c/kosular.csv), [`farklar.csv`](docs/kucuk-otel/2c/farklar.csv) | 60 blok × 6 kol = 360 satır (10 geliştirme tohumu) | D içindeki hangi bileşenin gerçekten işe yaradığını ayrıştırır. Birleşik sıralamanın rastgele seçimi (`B-rastgele`) geçmediğini, geçmiş yük teriminin (`D-adalet`) yüksek hedeflerde zorunlu 15 dk dinlenme nedeniyle neredeyse etkisiz kaldığını, `14.30–14.40` kademeli dönüşünün ortak `14.30` bitişinden daha yüksek günlük tepe verdiğini ve E paketinin dönüş pikini sertçe kırarken olay azaltımını ve yük yayılımını feda ettiğini kanıtlar. |
| **5. A/D/E Ölçek Doğrulaması** | [`docs/dogrulama/kosular.csv`](docs/dogrulama/kosular.csv), [`ozet.csv`](docs/dogrulama/ozet.csv) | 810 test karşılaştırması (10 benzersiz tohum `101–110`, 3 ölçek × 3 profil × 3 hedef × 3 sapma) | 25 odada kalibre edilen E kuralının 50 ve 100 odaya, Antalya sentetik profiline ve `−1/0/+1 °C` sapmalara genellenebilirliğini sınar. Oransal performansın ölçekten neredeyse bağımsız (D `~%3,7`, E `~%1,3`), mutlak kW büyüklüklerinin ise oda sayısıyla doğrusal büyüdüğünü; E’nin dönüş ek pikini `810/810` düşürmesine karşın günlük 15 dk tepeyi `810/810` A’nın üzerinde bıraktığını gösterir. |
| **6. Sabit Dış Yüklü Sanal Trafo** | [`docs/trafo/kosular.csv`](docs/trafo/kosular.csv), [`docs/trafo/README.md`](docs/trafo/README.md) | 60 otel serisi × 2 dış yük = 120 değerlendirme (`101–110`, yeni bağımsız küme değil) | Otel düzeyindeki dönüş pikinin şebeke tarafına nasıl yansıdığını test eder. `400 kW` ana senaryoda müdahalesiz A’nın `475 kW` anma sınırını hiç aşmadığını (`0/20`), buna karşılık D’nin dönüş pikiyle `20/20` koşuda **yeni anma aşımı** (`4,789 kWh`, `40,50 dk`) yarattığını; E’nin bunu sertçe azalttığını (`0,113 kWh`, `6,90 dk`) ancak sıfırlamadığını (`10/20`) gösterir. `420 kW` stresinde plan tavanının klima sıfır olsa da aşıldığını belgeler. |
| **7. F ve F0 · Öngörücü Trafo Bütçesi** | [`docs/trafo/ongorucu/kor.csv`](docs/trafo/ongorucu/kor.csv), [`kor_fark.csv`](docs/trafo/ongorucu/kor_fark.csv), [`gelistirme.csv`](docs/trafo/ongorucu/gelistirme.csv) | 360 blok × 5 kol = 1.800 satır (20 ayrılmış tohum `201–220`; `pik` 120 blok) | Trafo anma sınırını doğrudan karar fonksiyonuna katmanın (F: 60 dk ufuk, F0: 5 dk ufuk) değişken dış yükte aşımı önleyip önleyemediğini sınar. F’nin D’ye göre ek piki `120/120` düşürdüğünü (`19,299 → 1,656 kW`), ancak A’ya göre tam önlemeyi `0/120` bıraktığını, günlük anma aşımını ortalama `+0,047 kWh` artırdığını ve sıcak sapmada (`29–40 °C, +1 °C`) dönüş aşımının yönetim kazancını aştığını gösterir. |

---

## 2. H1, H2 ve H3 Hipotezlerinin Deney Sonuçlarıyla İlişkilendirilmesi

Hipotezlerin kaynak tanımı [`docs/02-literatur-ve-ozgunluk.md`](docs/02-literatur-ve-ozgunluk.md) ve [`RAPOR_BRIFING.md`](RAPOR_BRIFING.md) §6’dadır. Aşağıda her hipotezin sınanma durumu, sayısal kanıtları ve raporda kullanılabilecek iddia sınırı yer almaktadır.

### H1 — Konfor Koruması ve Erken Sonlandırma

- **Hipotez özeti:** `+1 °C` müdahalede termostat üst bandı (`+0,50 °C`) konfor sınırının (`tercih + 1 °C`) aşılmasına izin verir; `m = 0,30 °C` güvenlik payıyla erken sonlandırma, komut sonrası sıcaklık artışına rağmen konfor ihlalini sıfıra indirir.
- **Sınanma durumu:** **Model içi koşullarda desteklendi** (Aşama 1 tek oda + otel aşamalarında doğrulayıcı tutarlılık).
- **Kanıt kayıtları:**
  - [`docs/tek-oda/ozet.csv`](docs/tek-oda/ozet.csv): Korumasız 60 dk stres koşusunda oda sıcaklığı `24,53–24,54 °C`’ye çıkarak `27–37 °C`’de `37 dk`, `29–40 °C`’de `38 dk` ihlal üretti.
  - [`docs/tek-oda/korumali.csv`](docs/tek-oda/korumali.csv): `m = 0,0 °C` erken kesmede komut kaldırıldıktan sonra kompresör tepki gecikmesi (`τ = 3 dk`) nedeniyle sıcaklık `+0,006` ile `+0,009 °C` daha artarak `3 dk` ve `4 dk` ihlal oluşturdu. `m = 0,30 °C` payıyla komut `21 dk` ve `19 dk`’da kesildi, ihlal her iki profilde **0 dk** oldu ve dönüş ek gücü yaklaşık yarıya indi (`0,575 → 0,297 kW`; `0,552 → 0,304 kW`).
  - [`docs/kucuk-otel/2b/kosular.csv`](docs/kucuk-otel/2b/kosular.csv), [`hava-sapmasi.csv`](docs/kucuk-otel/2b/hava-sapmasi.csv), [`docs/kucuk-otel/2c/kosular.csv`](docs/kucuk-otel/2c/kosular.csv), [`docs/dogrulama/kosular.csv`](docs/dogrulama/kosular.csv), [`docs/trafo/ongorucu/kor.csv`](docs/trafo/ongorucu/kor.csv): Tamamlanan tüm otel koşularında (`2B`, `2C`, `810` ölçek testi, `360` F bloğu) konfor ihlali **0,000 °C·dk** kaldı.
- **Kapsam sınırı ve karşı örnek (claim-stress-test):**
  - [`docs/tek-oda/duyarlilik.csv`](docs/tek-oda/duyarlilik.csv) gösterir ki çok hafif odada (`C = 0,10 kWh/K`) oda `5,87 dk`’da `24 °C`’ye ulaşır ve korumasız 15 dk müdahalede bile `12 dk` ihlal doğar. Dolayısıyla sıfır ihlal sonucu, incelenen `R`/`C` aralığı ve `m = 0,30 °C` kuralı için geçerli **model içi** bir bulgudur; nemi ve öznel misafir memnuniyetini kapsamaz.

### H2 — Adil Oda Seçimi (Geçmiş Yük Teriminin Etkisi)

- **Hipotez özeti:** Birleşik puanlı seçim (`D`), yalnızca güç öncelikli seçime (`Kol C` ve `D-adalet`) göre hedef başarısında `≤ 2` yüzde puan fark içinde kalarak `P90−P10` geçmiş yük dağılımını azaltır.
- **Sınanma durumu:** **Yazıldığı hâliyle tam sınanmadı; sınanan alt karşılaştırmada (`D` vs `D-adalet`) desteklenmedi.**
- **Kanıt kayıtları:**
  - `Kol C` (yalnız en yüksek tahmini kW katkısı) çalıştırılmadı ([`RAPOR_BRIFING.md`](RAPOR_BRIFING.md) §3, §6).
  - [`docs/kucuk-otel/2c/kosular.csv`](docs/kucuk-otel/2c/kosular.csv) ve [`farklar.csv`](docs/kucuk-otel/2c/farklar.csv): 25 odada 10 geliştirme tohumuyla yapılan `D − (D-adalet)` karşılaştırmasında 60 bloğun **43’ünde** (`%10`’da `17/20`, `%15`’te `19/20`) olay azaltımı, dönüş ek piki ve günlük tepe birebir aynı çıktı. Ortalama `P90−P10` farkı yalnızca `−0,0011 °C` (`0,0213` vs `0,0224 °C`), pencere isabeti `D`’de `164/480` (`%34,2`), `D-adalet`’te `167/480` (`%34,8`) oldu.
  - Ayrıca `D − B-rastgele` karşılaştırmasında bile `D`, rastgele seçimden daha yüksek azaltım üretmedi (`−0,021 kW`, `39/60` blokta daha düşük azaltım).
- **Bilimsel yorum sınırı:** Rapor, H2’nin desteklendiğini **yazamaz**. Bunun yerine, yüksek hedeflerde zorunlu 15 dk dinlenme kuralının yük dağılımını zaten baskın biçimde eşitlediği, geçmiş yük teriminin yalnızca `%5` gibi gevşek hedefte çok küçük (`−0,0034 °C`) ek iyileşme sağladığı ve `Kol C` ile ayrılmış test tohumlarının eksik kaldığı açıkça belirtilmelidir.

### H3 — Kademeli Geri Dönüş

- **Hipotez özeti:** Kademeli geri dönüş (`D`: `14.30 / 14.35 / 14.40`), aynı seçim kuralıyla ortak dönüşe (`D-dönüş`: `14.30`) göre olay sonrası 120 dakikalık penceredeki en yüksek ek güç zirvesini azaltır.
- **Sınanma durumu:** **2C deneyinde sınandı ve desteklenmedi (ters yönde sonuç verdi).**
- **Kanıt kayıtları:**
  - [`docs/kucuk-otel/2c/farklar.csv`](docs/kucuk-otel/2c/farklar.csv): `D − (D-dönüş)` ortalama dönüş ek piki farkı **`+0,022 kW`** (`26` blok iyileşti, `3` eşit, `31` kötüleşti).
  - Günlük 15 dk otel tepesinde `D`, 60 bloğun **51’inde** ortak `14.30` bitişli `D-dönüş`’ten daha yüksek tepe üretti (`+0,243 kW`; `21,542` vs `21,299 kW`) ve 40/60 blokta daha az olay azaltımı sağladı (`−0,040 kW`; isabet `164/480` vs `175/480`).
  - AS3 içindeki “trafo yüküne duyarlı dinamik dönüş” ayrı bir kontrollü alt deney olarak koşulmadı. `F` kolu yönetim sırasında trafo bütçesine göre oda seçer; ortak bitişe karşı dinamik dönüş karşılaştırmasının yerine geçmez ([`docs/06-kontrollu-geri-donus.md`](docs/06-kontrollu-geri-donus.md)).

---

## 3. Altı Temel Sorunun Fiziksel ve Algoritmik Çözümlemesi

Aşağıdaki her soruda, doğrudan kod ve CSV kayıtlarıyla gösterilen mekanizmalar **[Deneysel olarak gösterilen mekanizma]** etiketiyle; deneysel olarak ayrı ablasyonla ayrıştırılmamış yorumlar ise **[Olası açıklama]** etiketiyle verilmiştir.

### 3.1 Müdahale Sonrasında Neden İkincil Pik Oluşuyor?

- **[Deneysel olarak gösterilen mekanizma]**
  1. **Tam kompresör kesintisi ve depolanan ısının geri ödenmesi:** [`src/tek_oda/controller.py`](src/tek_oda/controller.py#L20-L36) ve [`docs/tek-oda/ozet.csv`](docs/tek-oda/ozet.csv) gösterir ki `+1 °C` ayar artışı `−0,50 °C` termostat alt bandını aştığı için 15 dakikalık müdahalede kompresör **15/15 dk tamamen kapanır**. Bu süre boyunca dış iletim, güneş ve iç kazanç odayı ısıtmaya devam eder (`+0,517` ile `+0,568 °C`). Ayar normale döndüğünde oda sıcaklığı tercihin üzerinde olduğundan klima yüksek kapasiteyle devreye girer ve ertelenen ısıyı (`0,085–0,095 kWh`) geri çekmek için normalin üzerinde güç çeker (`+0,218` ile `+0,245 kW` ek tepe).
  2. **Uzun PI toparlanma kuyruğu ve kontrolcü ayarına güçlü bağımlılık:** [`docs/tek-oda/duyarlilik.csv`](docs/tek-oda/duyarlilik.csv) temel tek oda koşusunda (`I`, 15 dk) normalin üzerinde güç çekilen sürenin **`59 dk`** (`recovery_elevated_min`), normale dönüşün **`61 dk`** (`return_to_normal_min`) sürdüğünü kaydeder. Üstelik ertelenen enerji neredeyse sabit (`~0,085 kWh`) kalırken oransal kazanç `Kₚ` `0,5 → 2,0 kW/K` yapıldığında dönüş zirvesi `0,141 → 0,354 kW` (**2,5 kat**), integral süresi `Tᵢ` `60 → 10 dk` düşürüldüğünde `0,170 → 0,303 kW` (**+%78**) artar. Yani ikincil pik yalnızca fiziksel ısı birikiminden değil, **PI kontrolcünün agresif tepkisinden** de büyür.
  3. **Otel düzeyinde eşzamanlılaşma (senkronizasyon):** Müdahalesiz `A` kolunda odaların aç-kapa döngüleri zamana dağınıktır. `D` kolunda ise olay sonunda ortalama `11,0` oda (25 odalı otelde dolu odaların `%55`’i) aynı dar dönüş aralığında normal ayara geri döner ([`docs/kucuk-otel/2c/README.md`](docs/kucuk-otel/2c/README.md)). Bu odaların `~60 dk` süren toparlanma kuyrukları üst üste bindiğinde 25 odada ortalama `4,804 kW`, 100 odada `19,211 kW` dönüş ek piki oluşur ([`docs/dogrulama/kosular.csv`](docs/dogrulama/kosular.csv)).
  4. **Doygunluk sonrası integral saklama:** [`src/tek_oda/controller.py`](src/tek_oda/controller.py#L28) uyarınca kompresör kapanırken PI integrali sıfırlanmaz, saklanır; yeniden açılışta alt kapasiteden (`0,60 kW`) başlayıp `τ = 3 dk` zaman sabitiyle yükselir ve biriken hatayla birlikte hedef kapasiteyi hızla tırmandırır.
- **[Olası açıklama]**
  - Gerçek split klimalarda üreticiye özgü yumuşak kalkış (soft-start) rampaları veya sıcaklığa bağlı değişken `COP` (sıcak öğleden sonra daha düşük `COP` ⇒ aynı ısıl soğutma için daha fazla elektrik gücü) ikincil pik profilini bu modeldekinden farklılaştırabilir; ancak bu etkenler modelde bulunmadığı için büyüklükleri bu verilerden çıkarılamaz.

### 3.2 Kademeli Dönüş Neden Beklenen Başarıyı Sağlayamadı?

- **[Deneysel olarak gösterilen mekanizma]**
  1. **Zaman ölçeği uyuşmazlığı (`10 dk` yayılım vs `~59 dk` toparlanma kuyruğu):** [`docs/tek-oda/duyarlilik.csv`](docs/tek-oda/duyarlilik.csv) temel odada toparlanma süresinin `59–61 dk` olduğunu gösterir. Buna karşılık `D` kolunun kademeli dönüşü yalnızca `14.30`, `14.35` ve `14.40` saatlerini (toplam **`10 dakikalık`** açıklık) kullanır ([`src/otel/dispatch.py`](src/otel/dispatch.py#L15)). Beşer dakikalık aralıklar `~60 dakikalık` toparlanma kuyruklarını ayıramaz; üç grubun toparlanma gücü aynı `[14.30, 14.45)` ve `[14.45, 15.00)` pencerelerinde üst üste biner.
  2. **Komutların çoğunun zaten `14.30` öncesi bitmesi:** [`docs/kucuk-otel/2c/kosular.csv`](docs/kucuk-otel/2c/kosular.csv) kayıtlarına göre `D` kolundaki ortalama `64,95` komutun **`53,95`’i (`%83,1`)** `14.30`’dan önce 15 dk azami süre sınırıyla sonlanır. Yalnızca son `11,0` aktif oda (`5,73` oda `14.30`, `3,47` oda `14.35`, `1,80` oda `14.40`) kademeli dönüşe girer. `14.15–14.25` arasında biten önceki komutların toparlanma yükü zaten `14.30` sonrası döneme sarkmaktadır.
  3. **Son pencerede açığın bölünmesinin beklenmeyen yan etkisi:** [`src/otel/dispatch.py`](src/otel/dispatch.py#L184-L190) içinde `D` kolu son pencerede (`14.15 / 14.20 / 14.25`) kalan açığın `1/3`, `1/2` ve `1`’ini hedefler; `D-dönüş` bu kademeyi kaldırıp tüm son komutları `14.30`’da keser ([`src/otel/ablation.py`](src/otel/ablation.py)). 2C sonuçlarında `D-dönüş` daha az toplam oda-dakika (`934,0` vs `958,4`) üretmiş ve 51/60 blokta daha düşük günlük 15 dk tepe vermiştir (`21,299` vs `21,542 kW`).
- **[Olası açıklama]**
  - `D` kolunda `14.20` ve `14.25`’te başlatılan komutların `14.35` ve `14.40`’a kadar uzaması (`D-dönüş`’te `14.30`’da kesilip 5–10 dk kısa kalmalarına karşılık), bu odalarda ek ısıl enerji biriktirerek `14.35–14.50` aralığında daha yüksek geri dönüş gücü çekilmesine ve `14.30–14.45` penceresinin ortalamasını yukarı çekmesine yol açıyor olabilir. Bu mekanizma komut süresi ile bitiş fazı birlikte değiştiği için 2C’de birbirinden tam ayrıştırılmamıştır.

### 3.3 F Algoritması Dönüş Pikini Azaltırken Neden Günlük Trafo Aşım Enerjisini Azaltamadı?

- **[Deneysel olarak gösterilen mekanizma]**
  1. **Yönetim kazancının dönüş artışından küçük kalması:** [`docs/trafo/ongorucu/kor_fark.csv`](docs/trafo/ongorucu/kor_fark.csv) değişken yük (`pik`, 120 blok) ortalamasında `F − A` farkının müdahale döneminde **`−0,200 kWh`**, dönüş döneminde **`+0,247 kWh`** olduğunu ve günlük net farkın **`+0,047 kWh`** (`%95` aralık `0,031–0,063 kWh`) çıktığını gösterir. Günlük aşım süresi de ortalama `+4,025 dk` uzamıştır.
  2. **Tek bir sıcak sapma hücresinin tüm ortalamayı tersine çevirmesi:** [`docs/trafo/ongorucu/kor.csv`](docs/trafo/ongorucu/kor.csv) (`grid=pik`) alt grup çözümlemesi kritik bir asimetriyi ortaya koyar:
     - `27–37 °C, −1 °C`: `F − A = −0,008 kWh` (`19/20` azaldı, `0` arttı; ort. `1,50` komut)
     - `27–37 °C, 0 °C`: `F − A = −0,237 kWh` (`20/20` azaldı, `0` arttı; ort. `27,60` komut)
     - `27–37 °C, +1 °C`: `F − A = −0,162 kWh` (`20/20` azaldı, `0` arttı; ort. `39,95` komut)
     - `29–40 °C, −1 °C`: `F − A = 0,000 kWh` (`20/20` aynı; ort. **`0,00` komut**)
     - `29–40 °C, 0 °C`: `F − A = −0,010 kWh` (`13/20` azaldı, `7/20` arttı; ort. `11,25` komut)
     - **`29–40 °C, +1 °C`: `F − A = +0,699 kWh` (`0/20` azaldı, `20/20` arttı; müdahale `−0,432 kWh`, dönüş `+1,131 kWh`; ort. `31,45` komut)**
     Yani `F`, 120 bloğun **72’sinde** günlük aşımı azaltmış (`27–37 °C`’de `59/60` blokta başarılı), ancak yalnızca `29–40 °C, +1 °C` hücresindeki `+0,699 kWh`’lik artış (`20/120` ağırlıkla tek başına `+0,117 kWh` katkı) diğer 5 hücrenin toplam kazanımını aşmıştır.
  3. **Maliyet fonksiyonunun karesel yapısı ve 60 dk ufkun sınırı:** [`src/otel/predictive.py`](src/otel/predictive.py#L44-L49) içinde `F`, bütçe aşımının **karesini** (`kW²`) ve `14.30` sonrasında `1,5` ağırlığını kullanır. Karesel ceza yüksek anlık piki (ek pik `19,299 → 1,656 kW`, `120/120` düşüş) sertçe bastırır; ancak düşük genlikli fakat daha uzun süreli aşım kuyruklarını (`+4,025 dk`) aynı şiddette cezalandırmaz. Ayrıca `F` yalnızca `60 dk` ileriye bakar; `14.25`’te verilen komutun dönüş kuyruğu `15.25`’e uzanırken dış yük `14.30–15.30` boyunca `404 kW` platosunda kalır ([`src/otel/grid_profile.py`](src/otel/grid_profile.py#L21-L22)).
  4. **Yönetim dışı saatlerdeki aşım ve tahmin hatası:** `29–40 °C, +1 °C` koşulunda müdahalesiz `A` kolu zaten `12.30–16.30` dışında da ortalama `0,222 kWh` ve dönüş döneminde `0,546 kWh` aşım üretir (`kor.csv`). `F`, karar anında `0 °C` hava tahmini kullandığı için gerçekleşen `+1 °C` daha sıcak havada dönüş döneminin ne kadar dolu olduğunu göremez; bu nedenle güvenli sandığı `31,45` komutun dönüş yükü halihazırda `475 kW` sınırındaki trafonun üstüne biner.
  5. **Öngörünün (`F` vs `F0`) gerçek etkisi:** `F`, `5 dk` ufuklu `F0`’a göre günlük aşımı ortalama `−0,194 kWh` (`81/120` blokta daha iyi) ve ek piki `−0,297 kW` düşürmüş, ancak süreyi `+1,133 dk` uzatmıştır. Yani 60 dk öngörü, kısa ufka göre aşım enerjisini iyileştirmiş fakat dış hava sapması ve plato dış yükü karşısında A’nın altına inmeye yetmemiştir.
- **[Olası açıklama]**
  - `F`’nin `29–40 °C, −1 °C` koşulunda `0,00` komut verip `29–40 °C, +1 °C` koşulunda `31,45` komut vermesi, gerçekleşen sıcaklığın tahmin sıcaklığından sapmasıyla birleşen `expected <= goal` ve `loss(plan + delta) < loss(plan)` eşik etkileşiminden kaynaklanıyor olabilir: gerçek hava tahminden soğukken (`−1 °C`) anlık ölçülen güç düşük kalır, ancak `0 °C` tahminli 60 dk projeksiyon dönüşte bütçeyi dolu gösterdiği için adaylar elenir; sıcak sapmada (`+1 °C`) ise tersi olur. Bu mekanizmanın kesin ayrıştırılması için `F`’nin karar günlüklerinin (`decisions`) sapma bazlı incelenmesi gerekir.

### 3.4 %10 Güç Azaltım Hedefine Neden Ulaşılamadı?

- **[Deneysel olarak gösterilen mekanizma]**
  1. **Klima dışı sabit taban yükün payı (payda etkisi):** [`docs/kucuk-otel/ozet.csv`](docs/kucuk-otel/ozet.csv) ve [`docs/parametreler.md`](docs/parametreler.md) kayıtlarında klima dışı yük toplam otel enerjisinin `%66,3–%71,0`’ini (25 odada `10 kW ±%5`, 100 odada `40 kW ±%5`) oluşturur. Öğleden sonra 25 odalı otelin toplam gücü `~17,5 kW` iken bunun yalnızca `~7,5 kW`’ı (`~%43`) kontrol edilebilir klima yüküdür. Dolayısıyla toplam otelde `%10` azaltım (`~1,75 kW`), klima yükünde **`~%23`**, `%15` azaltım (`~2,63 kW`) ise klima yükünde **`~%35`** sürekli kesinti gerektirir.
  2. **İlk penceredeki başarıya karşın olay içi toparlanma birikimi (2B pencere analizi):** [`docs/kucuk-otel/2b/pencereler.csv`](docs/kucuk-otel/2b/pencereler.csv) verisi çarpıcı bir zamansal mekanizma gösterir:
     - İlk pencerede (`12.30–12.45`), henüz hiçbir oda toparlanma rejiminde değilken `D` kolu `%5`, `%10` ve hatta **`%15`** hedeflerinin tümünde **`%100` pencere isabeti** elde etmiştir (sırasıyla `%6,72`, `%11,39` ve `%16,12` toplam otel azaltımı; `%15` hedefte klima azaltımı `%37,50`!).
     - Ancak `12.30`’da kapatılan odalar `12.45`’ten itibaren `~59 dk` süren yüksek güçlü toparlanma kuyruğuna girer. Bu nedenle `13.15–14.15` pencerelerinde yeni kapatılan odaların kazancı, önceki pencerelerden dönen odaların ek gücüyle **birbirini götürür**. Örneğin `%10` hedefte azaltım `12.30`’da `%11,39`’dan `13.15`’te `%0,78`’e, `13.45`’te **`−%2,65`**’e (A’dan daha yüksek güç!) düşer. `%15` hedefte ise başlangıçta daha çok oda kapatıldığı için `13.45`’te **`−%7,32`** ters sıçrama oluşur; bu yüzden `%15` hedefinin ortalama azaltımı (`%3,87`), `%10` hedefinin (`%4,08`) **gerisinde kalır**.
  3. **Zorunlu görev döngüsü (15 dk müdahale / 15 dk dinlenme) ve kısıtlar:** Bir oda en fazla 15 dk kesilip en az 15 dk dinlenmek zorunda olduğundan herhangi bir anda en fazla dolu odaların yarısı eşzamanlı kesilebilir; buna `m = 0,30 °C` konfor elemesi ve kompresör kilitleri eklendiğinde 2 saat boyunca sürdürülebilir ortalama azaltım 2C’de hiçbir blokta `%4,90`’ı geçememiştir ([`docs/kucuk-otel/2c/kosular.csv`](docs/kucuk-otel/2c/kosular.csv)).
  4. **E ve F kollarında dönüş korumasının müdahaleyi kısması:** Dönüş pikini engellemek için konulan pencere tavanı (`E`) ve trafo bütçe kaybı (`F`), komut sayısını sertçe azaltmıştır (2C’de `D` `64,95` vs `E` `5,00` komut; 100 odada `D` `256,66`, `E` `20,23`, `F` `18,62` komut). Sonuç olarak `%10` pencere isabeti `E`’de `0/2.160` (ölçek testinde `%10` dilimi) ve `F`’de `0/960` olmuştur.
- **[Olası açıklama]**
  - Klima dışı yük payının daha düşük olduğu (ör. yüksek klima yoğunluklu veya daha yüksek doluluklu `%90` otellerde) ya da soğutma talebinin daha yüksek olduğu tesislerde aynı `+1 °C` kuralının yüzde bazlı otel azaltımı daha büyük çıkabilir; ancak bu senaryolar mevcut matriste koşulmadığı için sayısal etki belirsizdir.

### 3.5 Konfor Korunurken Adalet Hedefi Neden Sağlanamadı?

- **[Deneysel olarak gösterilen mekanizma]**
  1. **Konfor ve adaletin farklı mekanizmalarla yönetilmesi:** Konfor ihlali (`0,000 °C·dk`), her dakika çalışan sert bir güvenlik kesicisi (`tercih + 1 °C` veya `+0,70 °C` erken kesme + `m = 0,30 °C` aday elemesi) ile **bireysel oda düzeyinde** zorunlu tutulur. Adalet ise (`P90−P10` ve üst `%10` yük payı) toplam komut sayısının izinli odalar arasında nasıl bölüşüldüğüne bağlı **kolektif** bir sonuçtur.
  2. **Az sayıda odaya müdahale edildiğinde ortaya çıkan ölçüt paradoksu (`P90−P10` vs üst `%10` payı):**
     - `E` kolu 25 odada ortalama yalnızca `5,00` farklı odaya (20 izinli odanın `%25`’ine) komut vermiştir ([`docs/kucuk-otel/2c/kosular.csv`](docs/kucuk-otel/2c/kosular.csv)). Odaların `%75`’i sıfır yük aldığı için `P90−P10` `0,0104 °C` ile küçük görünür; buna karşılık en çok yük alan 2 oda (`%10` grup) toplam yükün **`%40,63`’ünü** taşır.
     - `F` kolu 100 odada (80 izinli oda) müdahale verdiği 99 blokta ortalama yalnızca `22,58` farklı odaya (aralık `1–41`) komut vermiştir ([`docs/trafo/ongorucu/kor.csv`](docs/trafo/ongorucu/kor.csv)). `F` oda başına günde en fazla 1 komut kuralı koymasına rağmen üst `%10` payı (`8` oda) ortalama **`%51,627`** olmuş ve `≤ %20` eşiği yalnızca `2/99` blokta sağlanabilmiştir. Matematiksel olarak eşit süreli komutlarda 8 odanın payının `%20`’yi aşmaması için en az `8 / 0,20 = 40` farklı odaya komut verilmesi gerekir ([`docs/trafo/ongorucu/README.md`](docs/trafo/ongorucu/README.md)); oysa `F`’nin adım başına en fazla 2 komut sınırı (24 adımda teorik tavan 48 oda) ve sıkı bütçe kaybı elemesi oda sayısını çoğu günde 40’ın çok altında tutmuştur.
  3. **Yüksek hedeflerde `D` ile `D-adalet` arasındaki farkın silinmesi:** `D` kolunda (`2C`), zorunlu 15 dk dinlenme kuralı yüksek hedeflerde (`%10`, `%15`) 20 izinli odanın neredeyse tamamını (`19,95/20`) zaten döngüye soktuğu için üst `%10` payı `%12,67`’de kalmıştır; ancak geçmiş yük terimi kaldırıldığında (`D-adalet`) da üst `%10` payı `%12,72` ve 60 bloğun 43’ü birebir aynı olmuştur.
- **[Olası açıklama]**
  - Çok kısıtlı sayıda komut verebilen dönüş-korumalı kontrolcülerde (`E`, `F`), tek günlük bir olayda üst `%10` payını `%20` altında tutmak yapısal olarak güçtür; adaletin bu rejimde tek gün yerine **çok günlük (haftalık) döngü** üzerinden veya daha kısa komutlarla daha geniş oda havuzuna yayılarak ölçülmesi gerekebilir. Bu yaklaşım henüz denenmemiştir.

### 3.6 Dış Sıcaklık ve Otel Ölçeği Sonuçları Nasıl Etkiliyor?

- **[Deneysel olarak gösterilen mekanizma]**
  1. **Otel ölçeğinin (25 / 50 / 100 oda) doğrusal ölçeklenmesi:** [`docs/dogrulama/kosular.csv`](docs/dogrulama/kosular.csv) (`group=test`, 810 karşılaştırma) net bir ölçek değişmezliği gösterir:
     - Olay azaltım yüzdesi 25 / 50 / 100 odada `D` için `%3,66 / %3,72 / %3,63`, `E` için `%1,29 / %1,29 / %1,31` olarak neredeyse sabittir.
     - Dönüş ek piki oda başına `D`’de `0,192 / 0,194 / 0,192 kW/oda` (`4,807 / 9,697 / 19,211 kW`), `E`’de `0,046 / 0,045 / 0,046 kW/oda` (`1,150 / 2,272 / 4,569 kW`) ile **oda sayısıyla neredeyse birebir doğrusal** büyür. Günlük 15 dk tepe farkı da (`D−A`: `3,917 / 7,997 / 15,806 kW`; `E−A`: `0,698 / 1,403 / 2,789 kW`) 2× ve 4× ölçeklenir.
     - Bunun nedeni modelde her odanın bağımsız 1R1C birimi olması, klima dışı yükün doğrusal ölçeklenmesi (`10 / 20 / 40 kW`) ve oda parametrelerinin aynı dağılımlardan çekilmesidir. Dolayısıyla büyük otelde rastgele çeşitlilik (diversity) eşzamanlı talep yanıtı dönüş pikini sönümlememiş, tersine mutlak pik 4 katına çıkarak 500 kVA trafoda yeni anma aşımına yol açmıştır.
  2. **Hava profili ve dış sıcaklık sapmasının (`−1 / 0 / +1 °C`) etkisi:**
     - **Ölçek testinde (`dogrulama/kosular.csv`):** Sapma `−1 °C → 0 °C → +1 °C` arttıkça ortalama otel yükü `39,70 → 40,35 → 40,99 kW` yükselir; hedefe uyan pencere sayısı hem `D`’de (`913 → 750 → 620`, 270’er koşuda) hem `E`’de (`155 → 122 → 71`) düşer. Özellikle `E`’nin dönüş ek piki `2,090 → 2,663 → 3,237 kW` (`+%55`) ve günlük tepe farkı `1,145 → 1,661 → 2,083 kW` (`+%82`) artar; çünkü `E` `0 °C` tahminle plan kurarken gerçekte `+1 °C` sıcak havada toparlanma yükü tavanı aşar.
     - **Trafo bütçesinde (`kor.csv`, `pik`):** Sıcaklık ve sapma artışı doğrusal olmayan bir eşik etkisi üretir. `27–37 °C`’de `F` her üç sapmada da A’dan daha az aşım üretirken (`−0,008`, `−0,237`, `−0,162 kWh`), `29–40 °C` ve `+1 °C` sapmada dönüş dönemindeki aşım sıçrayarak (`+1,131 kWh`) günlük net farkı `+0,699 kWh`’e çıkarır.
     - **Profiller arası fark:** Daha ılıman `Antalya` sentetik profili (`39,36 kW`) ve `27–37 °C` (`39,88 kW`) ile daha sıcak `29–40 °C` (`41,80 kW`) arasında yüzdelik azaltım dar bir bantta kalırken (`D`: `%3,62–%3,77`; `E`: `%1,29–%1,31`), sıcak profilde hedef isabeti düşer ve `2B`’de tek odada da gözlendiği gibi koruma kesmesi daha erken tetiklenir (`21 dk → 19 dk`).
- **[Olası açıklama]**
  - Gerçek otellerde dış sıcaklık yükseldikçe inverter klimaların `COP` değeri de düşer; sabit `COP = 3` kullanan bu modelde bile `+1 °C` sıcak sapma `F`’nin aşımını belirgin biçimde büyüttüğüne göre, dinamik `COP` altında sıcak gün performansının daha da zorlaşması beklenebilir. Ancak bu etki mevcut deneylerde modellenmemiştir.

---

## 4. Olumlu, Olumsuz ve Beklenmedik Sonuçların Ayrımı

| Kategori | Bulgu | Dayandığı Kayıt | Birlikte Verilmesi Gereken Karşı Ağırlık / Sınır |
|---|---|---|---|
| **Olumlu** | Tüm otel deneylerinde (`2B`, `2C`, `810` ölçek, `360` F bloğu) ve korumalı tek odada (`m = 0,30 °C`) konfor ihlali **0,000 °C·dk** kaldı (`±1 °C` hava sapması dâhil). | `tek-oda/korumali.csv`, `2b/hava-sapmasi.csv`, `2c/kosular.csv`, `dogrulama/kosular.csv`, `trafo/ongorucu/kor.csv` | Model içi `tercih + 1 °C` sınırıdır; nem ve öznel misafir memnuniyeti ölçülmemiştir. |
| **Olumlu** | `E` ve `F` kolları, `D`’nin yarattığı yüksek dönüş ek pikini her blokta sertçe düşürdü (`E`: `11,239 → 2,663 kW`, `810/810`; `F`: `19,299 → 1,656 kW`, `120/120`). | `dogrulama/kosular.csv`, `trafo/ongorucu/kor.csv` | `E` ve `F` bunu çok az komut vererek yaptı; olay azaltımı (`E %1,3`, `F %0,12`) ve yük yayılımı sertçe geriledi. |
| **Olumlu** | Tek oda modeli analitik çözüme `O(Δt)` (`6,00` oran) yakınsadı, ısı dengesi hatası `< %1,28×10⁻¹³` kaldı; tüm deneyler tohumlu ve eşleştirilmiş olarak yeniden üretilebilir kuruldu. | `tek-oda/analitik.csv`, `tek-oda/ozet.csv`, `src/otel/` | Yazılımın sayısal tutarlılığıdır; gerçek saha kalibrasyonu yerine geçmez. |
| **Olumlu** | Değişken dış yükte `F`, 120 bloğun **72’sinde** (ve `27–37 °C`’de `59/60` blokta) günlük trafo aşım enerjisini `A`’nın altına indirdi; `F0`’a göre de günlük aşımı `−0,194 kWh` azalttı. | `trafo/ongorucu/kor.csv`, `kor_fark.csv` | 120 blokluk ortalama `F − A = +0,047 kWh` artıştır; tam önleme `0/120`’dir. |
| **Olumsuz** | `%10` ve `%15` toplam otel azaltım hedefleri 2 saat boyunca tutturulamadı (2C’de maks. `%4,90`; `E` ve `F`’de `%10` isabeti `0`). | `2b/kosular.csv`, `2c/kosular.csv`, `dogrulama/kosular.csv`, `kor.csv` | İlk 15 dk pencerede (`12.30`) `D` `%15`’i bile tutturabilmiş, ancak sonraki pencerelerde olay içi toparlanma kazancı silmiştir. |
| **Olumsuz** | `D` ve `E` kolları tüm ölçek testlerinde (`810/810`) günlük 15 dk otel tepesini `A`’nın üzerine çıkardı (`D +9,240 kW`, `E +1,630 kW`); `400 kW` sabit trafoda `D` `20/20` koşuda yeni anma aşımı yarattı. | `dogrulama/kosular.csv`, `trafo/kosular.csv` | Müdahale enerji tasarrufu değil yük kaydırmasıdır; günlük enerji farkı `D−A = −0,008 kWh` düzeyindedir. |
| **Olumsuz** | `F` değişken yükte günlük anma aşımını `A`’ya göre önleyemedi (`0/120` tam önleme, ortalama `+0,047 kWh`, süre `+4,025 dk`) ve adalet hedefini (`üst %10 ≤ %20`) kaçırdı (`%51,627`, `2/99`). | `trafo/ongorucu/kor.csv`, `kor_fark.csv` | Artışın ana kaynağı `29–40 °C, +1 °C` sapma hücresidir (`+0,699 kWh`). |
| **Olumsuz** | `H3` desteklenmedi (`D` kademeli dönüşü `51/60` blokta `D-dönüş`’ten yüksek günlük tepe verdi); `H2` tam sınanamadı (`Kol C` yok, `D` ile `D-adalet` `43/60` blokta aynı). | `docs/kucuk-otel/2c/farklar.csv`, `docs/02-literatur-ve-ozgunluk.md` | Yöntem kusurunu saklamadan raporlamak projenin bilimsel güvenilirliğini artırır. |
| **Beklenmedik** | **%15 hedefinin %10 hedefinden daha az azaltım üretmesi (`%3,87` vs `%4,08`, 2B):** Başlangıçta daha çok oda kapatmak `13.45`’te `−%7,32`’lik olay içi geri tepme dalgası oluşturdu. | `docs/kucuk-otel/2b/pencereler.csv`, `2b/kosular.csv` | Kısa vadeli açgözlü yük kısmanın çok pencereli olaylarda kendini baltalayabildiğini gösterir. |
| **Beklenmedik** | **Ortak `14.30` bitişinin (`D-dönüş`) `14.30–14.40` kademeli dönüşünü (`D`) geçmesi (`−0,243 kW` günlük tepe, `51/60`):** Dar 10 dk yayılım `~60 dk` kuyruğu bölemediği gibi faz çakışması yarattı. | `docs/kucuk-otel/2c/farklar.csv` | Kademeli dönüşün otomatik olarak pik düşüreceği varsayımına güçlü bir karşı örnektir. |
| **Beklenmedik** | **Birleşik sıralamanın (`D`) rastgele seçimi (`B-rastgele`) geçememesi (`−0,021 kW`, `39/60` geride):** Zorunlu 15 dk dinlenme yüksek hedeflerde havuzu zaten tükettiği için puanlama sırasının etkisi silindi. | `docs/kucuk-otel/2c/farklar.csv` | Ablasyon deneyi olmasaydı D’nin sıralama puanına hak etmediği bir nedensel katkı atfedilebilirdi. |
| **Beklenmedik** | **Düşük `P90−P10` ile yüksek üst `%10` payının birlikte çıkması (`E`: `0,0104 °C` / `%40,63`; `F`: `≤0,0035 °C` / `%51,627`):** Az odaya komut verilmesi `P90−P10`’u yapay olarak küçülttü. | `2c/kosular.csv`, `trafo/ongorucu/kor.csv` | Tek başına `P90−P10` ölçütünün adalet değerlendirmesinde yanıltıcı olabileceğini gösterir. |

---

## 5. Bilimsel Katkılar, Sınırlılıklar ve Gelecek Deneyler

### 5.1 Projenin Bilimsel Katkıları (Ölçülü ve Kanıtlı Kapsam)

1. **Çok katmanlı ve şeffaf bir sentetik kıyaslama düzeneği:** Tek oda 1R1C+PI fiziğinden 25/50/100 odalı otele ve 500 kVA sanal trafoya uzanan, tüm kolların aynı başlangıç durumu ve dış koşullarla eşleştirildiği, ayrık tohumlu (`1–10`, `101–110`, `201–220`) ve tekrar üretilebilir bir deney mimarisi kurulmuştur.
2. **Negatif ve beklenmedik mekanizmaların ablasyonla ortaya çıkarılması:** Kısa süreli kademeli dönüşün (`10 dk` yayılım) `~60 dk` PI toparlanma kuyruğu karşısında yetersiz kaldığı, açgözlü yük kısmanın olay içi geri tepme oluşturduğu ve düşük `P90−P10` değerinin yüksek yük yoğunlaşmasını (`üst %10 payı > %40–%50`) gizleyebildiği ampirik olarak gösterilmiştir.
3. **Konfor–pik–adalet–trafo dörtlü ödünleşiminin nicel haritalanması:** Konfor ihlalini sıfır tutmanın tek başına yeterli olmadığı; dönüş pikini düşüren kuralların (`E`, `F`) olay azaltımını ve yük dağılımını daralttığı, sıcak hava tahmin sapmasının (`+1 °C`) ise öngörücü trafo kontrolünde dönüş aşımını tersine çevirebildiği sayısallaştırılmıştır.

### 5.2 Sınırlılıklar

Kaynak: [`docs/11-riskler-ve-sinirliliklar.md`](docs/11-riskler-ve-sinirliliklar.md), [`RAPOR_BRIFING.md`](RAPOR_BRIFING.md) §10.

1. **Fiziksel model sadeleştirmeleri:** Kuru 1R1C tek düğüm modeli nemi/gizli ısıyı ve odalar arası ısı transferini içermez; sabit `COP = 3` sıcaklığa bağlı verim düşüşünü yansıtmaz; bağımsız split klima varsayımı büyük tatil otellerindeki merkezi chiller/fan-coil veya VRF sistemlerini doğrudan temsil etmez.
2. **Parametre ve veri kökeni:** `R`, `C`, `COP`, `Kₚ`, `Tᵢ`, `τ`, `b`, klima dışı taban yük (`10/20/40 kW ±%5`), değişken dış yük profili ve `Antalya` dizisi `VARSAYIM`’dır; gerçek saha ölçümü veya gerçek Antalya TMYx EPW meteoroloji verisiyle kalibrasyon yapılmamıştır.
3. **Deney kapsamı boşlukları:** Tamamlanan otel deneyleri `%80` doluluk ve dolu odalarda `%100` izinle sınırlıdır (`%60`/`%90` doluluk ve `%70` izin koşulmadı). `Kol C` ve trafo yüküne duyarlı dinamik dönüş alt deneyi çalıştırılmadı. İptal, izin kaybı ve eksik veri yalnızca birim testlerinde sınandı, ana deney matrisine stokastik olarak eklenmedi.
4. **Trafo ve şebeke sınırı:** Sabit `PF = 0,95` nedeniyle `kVA` ek bilgi taşımaz; trafo sıcak noktası, yağ/sargı yaşlanması (IEC 60076-7), gerilim düşümü ve kesinti olasılığı modellenmemiştir. `F` deneyinde dış yük tahmini hatasız varsayılmıştır.
5. **İstatistiksel ve örneklem sınırı:** `810` ölçek testi `10` benzersiz tohumdan (`101–110`), `1.800` F değerlendirmesi `20` benzersiz tohumdan (`201–220`) türetilmiştir; `%95` bootstrap aralıkları yalnızca sentetik tohum değişkenliğini yansıtır. Her iki küme artık **görülmüş veridir**; yeni bir kontrol kuralının kör sınaması için yeni tohum kümeleri gerekecektir.

### 5.3 Gelecekte Yapılabilecek Deneyler ve İyileştirmeler

1. **Sıcak sapmaya dayanıklı (gürbüz) öngörücü kontrol ve çoklu tohum kör testi:** `F` kolunun `29–40 °C, +1 °C` sapmada verdiği `+0,699 kWh`’lik dönüş aşımını çözmek için, hava tahmin belirsizliğini (`+1 °C` en kötü durum tamponu) ve `60 dk`’dan uzun ufku (ör. `90–120 dk`) içeren yeni bir kuralın **yeni kör tohumlarla** (ör. `301–330`) sınanması.
2. **Geniş aralıklı veya dinamik geri dönüş alt deneyi:** `~60 dk` PI toparlanma kuyruğunu gerçekten ayırabilecek genişlikte (`30–60 dk` yayılımlı) veya yumuşak ayar rampalı (`+1,0 → +0,5 → 0 °C`) dönüşün ortak bitişle eşleştirilmiş olarak karşılaştırılması.
3. **Adalet ve kapsam boşluklarının kapatılması:** `Kol C`’nin eklenerek H2’nin tam sınanması; `%60` ve `%90` doluluk ile `%70` izin senaryolarının koşulması; tek gün yerine **çok günlük (ör. 7 günlük) yük dengesi** ile üst `%10` payının incelenmesi.
4. **Fiziksel gerçekçilik ve saha doğrulaması:** Sıcaklığa bağlı dinamik `COP(Tₐ)`, nem içeren 2R2C oda modeli, gerçek Antalya TMYx EPW hava verisi, dış yük tahmin hatası ve gerçek bir otel odasından alınan sıcaklık–güç kayıtlarıyla `R`, `C`, `COP` kalibrasyonu.

---

## 6. Sonuç ve Tartışma Bölümü İçin Mantıksal Akış Önerisi

Resmî TÜBİTAK 2204-A şablonunun sayfa sınırı **20 sayfa**dır ve mevcut [`proje.docx`](proje.docx) 16 sayfadır (Özet, Amaç, Giriş, İş-Zaman Çizelgesi, Sonuç ve Tartışma, Öneriler ve Kaynaklar eklendiğinde toplam 20 sayfaya sığması için **Sonuç ve Tartışma** bölümünün yaklaşık **1,5–2 sayfa**, yoğun ama akıcı 6–7 paragraf olması uygundur).

### Önerilen Alt Başlık / Paragraf Sırası

1. **Genel Sentez (1 kısa paragraf — üç olgu birlikte):**
   - [`RAPOR_BRIFING.md`](RAPOR_BRIFING.md) §12 gereği tek paragrafta üç temel sonucu dengeyle ver: (i) incelenen tüm otel koşularında model içi konfor ihlali `0` kaldı, (ii) dönüş ek piki `E` ve `F` ile `D`’ye göre sertçe düşürülebildi, (iii) buna karşın sürdürülebilir `%10`/`%15` güç hedefleri, günlük 15 dk otel tepesinin `A`’nın altında kalması, değişken yükte günlük trafo aşımının önlenmesi ve üst `%10` yük dağılımı hedefleri tutmadı.
2. **Hipotezlerin Değerlendirilmesi (1–2 paragraf):**
   - **H1** (desteklendi; `m = 0,30 °C` payı ve `C = 0,10` duyarlılık sınırı), **H2** (tam sınanmadı / `D` vs `D-adalet` desteklemedi; `Kol C` yok ve 15 dk dinlenme baskın) ve **H3** (desteklenmedi; `14.30–14.40` kademeli dönüşü `51/60` blokta günlük tepeyi artırdı) sırayla ve net karar cümleleriyle değerlendirilir.
3. **Temel Fiziksel ve Algoritmik Mekanizmaların Tartışması (2–3 paragraf):**
   - *Paragraf A (İkincil pik, kademeli dönüş ve `%10` hedef tavanı):* `15/15 dk` kompresör kapanmasının `~59–61 dk` PI toparlanma kuyruğu doğurduğu; bu kuyruğun hem `10 dk`’lık kademeli dönüşü etkisizleştirdiği hem de 2 saatlik olay içinde `13.15–14.15` pencerelerinde kendi azaltımını sildiği (`%15` hedefin `%10`’un altında kalması); ayrıca `%66–%71` klima dışı sabit yük payının toplam otel yüzdesini sınırladığı açıklanır.
   - *Paragraf B (Trafo bütçesi, sıcak hava sapması ve ölçeklenme):* Ölçek büyüdükçe (25→100 oda) oransal azaltımın sabit kalıp mutlak dönüş pikinin 4 kat büyüdüğü; `F`’nin `27–37 °C`’de aşımı düşürürken `29–40 °C, +1 °C` sıcak sapmada dönüş aşımının yönetim kazancını aşmasıyla günlük net farkı `+0,047 kWh`’e taşıdığı açıklanır.
   - *Paragraf C (Konfor–adalet ödünleşimi ve ölçüt paradoksu):* Sert güvenlik kesicisiyle korunan konforun aksine, `E` ve `F`’nin az odaya komut vermesi yüzünden `P90−P10`’un küçük görünmesine karşın üst `%10` payının `%40,63` ve `%51,627`’ye çıktığı vurgulanır.
4. **Literatürle Karşılaştırma ve Özgün Katkı (1 kısa paragraf):**
   - Yöntemde atıf yapılan kaynaklarla (Wang vd., 2024: geri dönüşün ayrı ölçülmesi; Yu vd., 2024: konfor–adalet birlikteliği; Kueck ve Kirby, 2008: otel talep yanıtı; Kim ve Oldham, 2020: kuru model sınırı; IEC, 2018: trafo ısıl yaşlanma ayrımı) nitel bağ kurulur; bu çalışmanın katkısının "her hedefi tutturan bir algoritma" değil, bu kısıtlar altında **hangi mekanizmaların neden başarısız olduğunu** ablasyon ve ayrılmış tohumlarla ortaya koymak olduğu belirtilir.
5. **Sınırlılıklar ve Önerilere Geçiş (1 kısa paragraf):**
   - Kuru 1R1C, sabit `COP = 3`, bağımsız split klima, sentetik hava/dış yük, `%80/%100` kurulum, saha kalibrasyonu eksikliği ve görülmüş tohumlar (`101–110`, `201–220`) özetlenerek **Öneriler** bölümüne köprü kurulur.

### Yazım Öncesi Kırmızı Çizgiler Kontrol Listesi ([`RAPOR_BRIFING.md`](RAPOR_BRIFING.md) §8–§9)

- **Yazılmayacak ifadeler:** "Trafo aşımı/kesinti önlendi", "E veya F günlük tepeyi A’nın altına indirdi", "`%10` hedefi tutuldu", "`810` bağımsız test / `360` bağımsız gün", "gerçek otel / gerçek Antalya TMYx / trafo sıcaklığı", "H2 veya H3 doğrulandı", "Kol C koşuldu", "enerji tasarrufu sağlandı".
- **Birlikte yazılacak çiftler:** `E` (ek pik düştü + olay azaltımı düştü + günlük tepe A üstünde + üst `%10` yükseldi); `F` (D’ye göre ek pik düştü + A’ya göre günlük aşım ortalama arttı + azaltım `0,086 kW` + üst `%10` `%51,627`); `D` (olay ortalaması düştü + dönüşte günlük tepe yükseldi ve 400 kW trafoda yeni anma aşımı yarattı).
