# Rapor yazacak ajanlar için proje brifingi

Bu dosya, TÜBİTAK 2204-A raporunu birden fazla ajanın aynı kaynaktan yazması için hazırlanmıştır. Sayılar depodaki CSV ve deney belgelerinden alınmıştır. Çalıştırılmamış deney sonucu yoktur. Bulgular sentetik simülasyondur.

Kaynak commit: `main` üzerindeki `90309f4`. Bu brifing o kaydı özetler. Bir sayı ile kaynak belge çelişirse kaynak belge ve CSV geçerlidir; çelişkiyi rapora taşıma, `PROJECT_STATE.md` içine yaz.

## 1. Okuma sırası

1. [AGENTS.md](AGENTS.md)
2. [PROJECT_STATE.md](PROJECT_STATE.md)
3. Bu dosya
4. Yazacağın bölümün kaynak belgesi (aşağıdaki tablo)
5. Sayı için ilgili CSV

Tüm `docs/` ve `src/` dosyalarını baştan tarama. Parametre için yalnız [docs/parametreler.md](docs/parametreler.md) kullan. Kaynaksız değeri `VARSAYIM` diye işaretle.

| Rapor işi | Önce oku | Sayı kaynağı |
|---|---|---|
| Amaç, soru, hipotez | [docs/02-literatur-ve-ozgunluk.md](docs/02-literatur-ve-ozgunluk.md) | aynı belge |
| Parametre ve eşik | [docs/parametreler.md](docs/parametreler.md) | aynı belge |
| Tek oda | [docs/tek-oda/README.md](docs/tek-oda/README.md) | `docs/tek-oda/*.csv` |
| 25 oda müdahalesiz | [docs/kucuk-otel/README.md](docs/kucuk-otel/README.md) | `docs/kucuk-otel/ozet.csv` |
| A ve D | [docs/kucuk-otel/2b/README.md](docs/kucuk-otel/2b/README.md) | `docs/kucuk-otel/2b/` |
| 2C ablasyon | [docs/kucuk-otel/2c/README.md](docs/kucuk-otel/2c/README.md) | `docs/kucuk-otel/2c/*.csv` |
| A/D/E ölçek | [docs/dogrulama/README.md](docs/dogrulama/README.md) | `docs/dogrulama/kosular.csv` |
| Sabit yüklü trafo | [docs/trafo/README.md](docs/trafo/README.md) | `docs/trafo/*.csv` |
| F ve F0 | [docs/trafo/ongorucu/README.md](docs/trafo/ongorucu/README.md) | `docs/trafo/ongorucu/*.csv` |
| Sınırlılık | [docs/11-riskler-ve-sinirliliklar.md](docs/11-riskler-ve-sinirliliklar.md) | aynı belge |
| Kaynakça | [docs/12-kaynakca.md](docs/12-kaynakca.md) | aynı belge |
| Panel | [README.md](README.md#jüri-paneli) | panel kodu `app/` |

## 2. Proje nedir

Proje, dolu otel odalarında geçici `+1 °C` klima ayarının otel elektrik gücünü ne kadar değiştirdiğini sentetik simülasyonla ölçer.

Ana ölçüt, toplam otel gücünün sabit 15 dakikalık pencerelerdeki ortalamasıdır (`kW`). İkincil ölçütler: dönüş ek piki, günlük 15 dk tepe, konfor ihlali (`°C·dk`), adalet (`P90−P10` ve üst `%10` yük payı), trafo anma aşımı (`kWh` ve dakika). Enerji tasarrufu ikincil ölçüttür.

Zorunlu kısıtlar: misafir izni, tercih `+1 °C` konfor sınırı, `0,3 °C` planlama payı, 15 dk azami müdahale, 15 dk dinlenme, kompresör kilidi.

Depo: `https://github.com/1ardagurkan7-hash/2204a-`. Motor: `src/tek_oda/`, `src/otel/`. Panel: `app/streamlit_app.py`.

## 3. Kollar

| Kol | Ne yapar | Nerede koşuldu |
|---|---|---|
| A | Müdahalesiz normal termostat | 2A, 2B, 2C, doğrulama, trafo, F deneyi |
| B (eski plan) | Oda numarasına göre döngüsel sıra | Koşulmadı |
| B-rastgele | D kuralları, tohumlu rastgele seçim sırası | Yalnız 2C |
| C | En yüksek tahmini kW azaltımı önce | Koşulmadı |
| D | Birleşik puan, kademeli dönüş | 2B, 2C, doğrulama, trafo, F deneyi |
| D-adalet | D, geçmiş yük terimi yok | Yalnız 2C |
| D-dönüş | D puanı, ortak 14.30 bitişi | Yalnız 2C |
| E | Dönüş yükünü hesaba katan yöntem paketi | 2C, doğrulama, trafo, F deneyi |
| F0 | Trafo bütçesi, 5 dk öngörü | Yalnız F toplu deneyi |
| F | Trafo bütçesi, 60 dk öngörü | F toplu deneyi ve 100 odalı panel |

E tek bir kural değişikliği değildir. Kısa komut, erken kesme ve dönüş tavanı birlikte değişir. `E − D` farkını tek bileşen etkisi diye yazma.

F ile F0 arasındaki fark, 60 dk öngörünün 5 dk öngörüye göre etkisidir. F, D veya E'nin yerine geçmiş “nihai başarılı yöntem” değildir.

## 4. Ortak deney düzeni

Saatler 24 saat biçimindedir.

- Bildirim `12.15`. Yönetim `12.30–14.30`. Dönüş gözlemi `14.30–16.30`.
- Komut `+1 °C`. Azami süre 15 dk. Dinlenme 15 dk. Seçim 5 dk, koruma 1 dk.
- Fizik adımı 1 dk. Ana güç penceresi 15 dk.
- Konfor ihlali: ölçülen sıcaklığın tercih `+1 °C` üzerindeki pozitif farkının süre toplamı. Planlama payı ihlal hesabına girmez.
- Dönüş ek piki: `14.30–16.30` arasında yönetilen otel gücü ile aynı dakikadaki A gücü arasındaki en büyük pozitif fark. Pozitif fark yoksa sıfır.
- Günlük 15 dk tepe: 96 sabit pencere ortalamasının en büyüğü.
- Yüzde: sıfır paydada tanımsızdır. Komutsuz günde üst `%10` payı tanımsızdır; “müdahale yok” yaz.

İki ayrı otel ölçeği vardır. Bunları karıştırma.

| Kurulum | Oda | Dolu / izinli | Klima dışı yük | Kullanıldığı yer |
|---|---|---|---|---|
| 2A, 2B, 2C | 25 | 20 / 20 | 10 kW ±%5 | küçük otel |
| Doğrulama 25/50/100 ve trafo | 25, 50, 100 | %80 doluluk, dolularda %100 izin | 100 odada 40 kW ±%5, diğer ölçeklerde doğrusal | `docs/dogrulama/`, `docs/trafo/` |

[docs/parametreler.md](docs/parametreler.md) içindeki genel otel tablosu izin için `%70`, ana deney için `%60` ve `%90` doluluk yazar. Tamamlanan otel deneyleri dolu odalarda `%100` izin ve `%80` doluluk kullanmıştır. Rapor, koşulan kurulumu yazmalıdır.

Hava: sinüs profilleri `27–37 °C` ve `29–40 °C`. Antalya dizisi **VARSAYIM**dır; TMYx veya saha kaydı değildir. 1 odalı panel Antalya seçmez.

## 5. Tohumlar ve bağımsızlık

| Küme | Tohum | Durum |
|---|---|---|
| Geliştirme | 1–10 | Kural seçiminde kullanıldı |
| E ölçek testi | 101–110 | Sonuçlar görüldü. Yeni kural için kör küme değildir |
| F kör sınama | 201–220 | Sonuçlar görüldü. Yeni kural için kör küme değildir |

Koşu sayısını bağımsız örneklem gibi yazma.

- 2C: 60 blok = `2 profil × 10 tohum × 3 hedef`. 10 benzersiz tohum.
- E doğrulaması: 810 karşılaştırma = `10 tohum × 3 ölçek × 3 profil × 3 hedef × 3 sapma`. 10 benzersiz tohum. “810 bağımsız test” yazma.
- Sabit yüklü trafo: 60 otel serisi, iki dış yükle 120 değerlendirme. Tohumlar `101–110`; bu deney yeni bağımsız doğrulama değildir.
- F kör sınama: 360 blok = `20 tohum × 2 profil × 3 sapma × 3 dış yük`. Her blokta 5 kol, 1.800 satır. 20 benzersiz tohum.
- F geliştirme: 10 tohum, 900 satır.

`%95` aralıklar sentetik tohum değişkenliği için yüzdelik bootstrap'tır. Saha belirsizliği değildir. E doğrulamasında 10 tohumla aralıklar keşifseldir.

## 6. Hipotezlerin mevcut durumu

Kaynak: [docs/02-literatur-ve-ozgunluk.md](docs/02-literatur-ve-ozgunluk.md).

**H1.** Aşama 1'de sınandı. 60 dk stres, korumasız koşuda `37–38 dk` konfor ihlali üretti. `m = 0,3 °C` ile ihlal `0` oldu. `m = 0,0 °C` ile `3–4 dk` ihlal kaldı. Bu sonuç tek oda modelinedir.

**H2.** Yazıldığı haliyle tam sınanmadı. Kol C koşulmadı. 2C, D ile D-adalet'i 25 odada ve yalnız geliştirme tohumlarıyla karşılaştırdı. 60 bloğun 43'ünde sonuç aynıdır. `P90−P10` farkı ortalama `−0,0011 °C`. Hedef isabeti D `164/480`, D-adalet `167/480`. Bu kayıt H2'yi destekleyen bir sonuç olarak yazılamaz.

**H3.** 2C'de sınandı ve desteklenmedi. D'nin `14.30–14.40` kademeli dönüşü, ortak 14.30 bitişine göre dönüş ek pikini düşürmedi. Ortalama fark `D − (D-dönüş)` ek pikte `+0,022 kW` (`26/3/31`). Günlük 15 dk tepe `51/60` blokta daha yüksekti (`+0,243 kW`).

AS3 içindeki “trafo yüküne duyarlı geri dönüş” ayrı bir dinamik dönüş alt deneyi olarak koşulmadı. F, yönetim sırasında trafo bütçesine göre oda seçer; H3'ün ortak bitiş karşılaştırmasının yerine geçmez.

## 7. Aşama aşama sonuçlar

Aşağıdaki sayılar ilgili README ile CSV'den alınmıştır. Rapor cümlesinde birimi, paydayı ve tohum kümesini birlikte yaz.

### 7.1 Tek oda

Kaynak: [docs/tek-oda/README.md](docs/tek-oda/README.md).

- 15 dk `+1 °C` komutta kompresör `15/15 dk` kapandı. Bu rejim aç-kapa kesintisidir.
- 15 dk kolda komut sırasındaki ortalama güç farkı `27–37 °C` için `−0,3399 kW`, `29–40 °C` için `−0,3801 kW`. Konfor ihlali 0.
- 60 dk stres: konfor ihlali `37` ve `38 dk`. Dönüş zirve ek güç `0,5752` ve `0,5522 kW`.
- Korumalı `m = 0,3 °C`: ihlal 0. Dönüş zirvesi strese göre yaklaşık yarıya indi (`0,575 → 0,297 kW`, `27–37 °C`).
- Analitik kıyas: 60 s / 10 s yakınsama oranı `6,00`. Bu, sayısal tutarlılıktır; saha doğrulaması değildir.
- Duyarlılık: en büyük fiziksel etki `C`. `Kₚ` `0,5 → 2,0` ile dönüş zirvesi `2,5` katına çıktı.

### 7.2 Aşama 2A · 25 oda müdahalesiz

Kaynak: [docs/kucuk-otel/README.md](docs/kucuk-otel/README.md). 20 koşu, tohum 1–10.

- 15 dk tepe: `27–37 °C` için `16,85–17,41 kW`, `29–40 °C` için `17,62–18,29 kW`.
- Klima dışı yük günlük enerjinin yaklaşık `%67–%70`'i. Bu pay 10 kW **VARSAYIM**ına bağlıdır.
- 20 koşunun tamamında 15 dk güç zirvesi `12.15–13.45` arasında oluştu. Olay penceresi buna göre `12.30–14.30` seçildi.

### 7.3 Aşama 2B · A ve D

Kaynak: [docs/kucuk-otel/2b/README.md](docs/kucuk-otel/2b/README.md). Geliştirme tohumları.

- D, olay ortalamasını düşürdü. 60 D gününün 57'sinde olay içi zirve A'dan yüksekti.
- Her D gününde en yüksek sabit 15 dk ortalaması dönüş döneminde görüldü (`21,30–21,81 kW`).
- Konfor ihlali `0 °C·dk`.
- 5 dk kademelendirme, yaklaşık 40–50 dk süren toparlanma kuyruğunu ayırmaya yetmedi.
- `δₐ = ±1 °C` altında da konfor ihlali 0 kaldı. Bu alt deney geliştirme tohumlarındadır.

### 7.4 Aşama 2C · bileşen analizi

Kaynak: [docs/kucuk-otel/2c/README.md](docs/kucuk-otel/2c/README.md). 360 satır, 10 geliştirme tohumu.

| Kol | Olay azaltımı (kW) | İsabet /480 | Dönüş ek piki (kW) | Günlük 15 dk tepe (kW) | Üst %10 payı (%) |
|---|---:|---:|---:|---:|---:|
| A | 0,000 | 0 | 0,000 | 17,659 | müdahale yok |
| B-rastgele | 0,691 | 168 | 4,783 | 21,473 | 12,62 |
| D-adalet | 0,679 | 167 | 4,784 | 21,525 | 12,72 |
| D-dönüş | 0,710 | 175 | 4,782 | 21,299 | 12,99 |
| D | 0,670 | 164 | 4,804 | 21,542 | 12,67 |
| E | 0,232 | 32 | 1,166 | 18,291 | 40,63 |

- D, B-rastgele'den daha fazla azaltım yapmadı (`−0,021 kW`).
- E, 60/60 blokta dönüş ek pikini ve günlük tepeyi D'ye göre düşürdü. Ortalama 5,00 komut verdi. `%10` ve `%15` hedeflerinde isabet `0/320`.
- E'nin daha düşük `P90−P10` değeri adalet üstünlüğü değildir. Az odaya müdahale edildiği için üst `%10` payı yükseldi.
- E'nin günlük tepesi 60/60 blokta A'dan yüksektir (`+0,632 kW`).
- Hiçbir kol hiçbir blokta `%4,90` üzerinde olay azaltımına ulaşmadı. `%10` ve `%15` toplam otel hedefleri bu 25 odalık kurulumda, `+1 °C` ve 15 dk dinlenme altında ulaşılamadı.

### 7.5 A/D/E ölçek doğrulaması

Kaynak: [docs/dogrulama/README.md](docs/dogrulama/README.md), `docs/dogrulama/kosular.csv`. Kalibre E, PR #6 sonrası.

810 test karşılaştırmasında, 10 benzersiz tohum:

- E, D'nin dönüş ek pikini 810/810 düşürdü. Ortalama ek pik D `11,239 kW`, E `2,663 kW`.
- E'nin olay gücü A'dan 810/810 düşüktü. Ortalama azaltım `0,528 kW`.
- E'nin günlük 15 dk tepesi A'dan 810/810 yüksekti. Ortalama fark `+1,630 kW`, aralık `0,147–4,164 kW`.
- Hedefe uyan pencere E `348/6480`, hepsi `%5` hedefinde. `%10` ve `%15` için E isabeti 0. D isabeti `2283/6480`.
- En yüksek konfor ihlali A/D/E için `0,000 °C·dk`.

Kalibrasyon yalnız 25 odalı 60 geliştirme koşulunda yapıldı. Hedefe ulaşan adayların hiçbiri iki tepe sınırını birlikte karşılamadı.

### 7.6 Sabit dış yüklü sanal trafo

Kaynak: [docs/trafo/README.md](docs/trafo/README.md). 100 oda, A/D/E, tohum 101–110, `%10` hedef, sapma 0. 500 kVA, `PF = 0,95`, anma `475 kW`, plan tavanı `451,25 kW`.

- `400 kW`: A anma sınırını aşmadı (`0/20`). D dönüş pikiyle 20/20 koşuda yeni anma aşımı yarattı. E bunu D'ye göre azalttı, A'ya göre sıfırlamadı.
- `420 kW`: plan tavanı tüm gün aşıldı. Klima sıfır olsa bile taban tavanı aşar. Bu senaryo ana başarı ölçütüne karıştırılmaz.
- Sabit `PF` nedeniyle kVA, kW'tan ayrı bilgi taşımaz.
- Bu deney F'den öncedir. F sonuçlarıyla aynı tabloya, aynı tohummuş gibi birleştirme.

### 7.7 F ve F0 · değişken dış yük

Kaynak: [docs/trafo/ongorucu/README.md](docs/trafo/ongorucu/README.md). Kör küme 201–220. Hedef `%10`. Dış yükler: değişken pik, sabit 400 kW, sabit 420 kW.

Kabul hedefi parametre tablosunda yazılıdır: değişken pikte A'nın aştığı günlerin en az `%90`'ında tam önleme. Kör sonuç: tam önleme `0/120`.

Değişken yük, 120 blok ortalaması:

| Kol | Günlük aşım (kWh) | Günlük aşım (dk) | Ek pik (kW) | Olay azaltımı (kW) | Üst %10 payı (%) |
|---|---:|---:|---:|---:|---:|
| A | 2,736 | 79,125 | 0,000 | 0,000 | müdahale yok |
| D | 9,545 | 89,250 | 19,299 | 2,713 | 12,761 |
| E | 3,883 | 96,250 | 4,692 | 0,922 | 41,652 |
| F0 | 2,976 | 82,017 | 1,953 | −0,013 | 21,714 |
| F | 2,783 | 83,150 | 1,656 | 0,086 | 51,627 |

F ile A, değişken yük, kör küme:

- Günlük aşım enerjisi F−A ortalama `+0,047 kWh` (`%95` aralık `0,031–0,063`). Düşüş / aynı / artış: `72 / 21 / 27`.
- Yönetimde aşım `0,200 kWh` azaldı, dönüşte `0,247 kWh` arttı.
- Aşım süresi ortalama `4,025 dk` uzadı.
- F, D'nin ek pikini 120/120 blokta düşürdü (`19,299 → 1,656 kW`).
- Ek pik `≤ 2 kW` ve D'ye göre en az `%75` düşük olan blok: 61/120.
- Olay azaltımı ortalama `0,086 kW` (`%0,121`). `2 kW` ve `%3` koşulunu birlikte sağlayan blok yok. `%10` pencere hedefi `0/960`.
- Konfor ihlali tüm dış yüklerde 360/360 blokta 0.
- `P90−P10 ≤ 0,025 °C` 120/120. Bu ölçü tek başına adalet başarısı değildir.
- Müdahale edilen 99 blokta üst `%10` payı ortalama `%51,627`. `%20` eşiği 2/99.
- F raporundaki “günlük otel tepesi” otel gücünün 15 dk tepesidir (`A 70,574 kW`, `F 70,953 kW`). Düşüş / aynı / artış: `18 / 40 / 62`. Trafo tarafındaki günlük toplam güç tepesi yaklaşık `477 kW` mertebesindedir. Bu iki ölçüyü aynı cümlede kullanma.

Hava ayrımı, değişken yük:

- `27–37 °C` ve sapma `0`: A `0,484 kWh`, F `0,247 kWh`.
- `29–40 °C` ve sapma `+1 °C`: A `7,244 kWh`, F `7,943 kWh`.

F ile F0, değişken yük: F günlük aşımı ortalama `0,194 kWh` düşürdü. Aşım süresi `1,133 dk` uzadı. Öngörünün yararı ölçüte bağlıdır.

- `400 kW`: A 9/120 blokta dakikalık aşım gördü. F bunların hiçbirini tamamen gidermedi. 15 dk aşım A ve F'de 0.
- `420 kW`: F 120 bloğun 1'inde komut verdi. Düşük ek pik büyük ölçüde hareketsizliktendir. Aşım enerjisi hiçbir blokta A'dan düşük çıkmadı. Günlük aşım A ve F için `121,461 kWh`.

Geliştirme kümesinde de değişken yükte F−A günlük aşım farkı `+0,039 kWh` idi. Kör sonuç geliştirme yönüyle aynıdır.

Dış yük tahmini bu deneyde hatasızdır. Profil **VARSAYIM**dır. Ulaşılabilecek en iyi azaltım için fiziksel üst sınır hesaplanmadı.

## 8. Raporda yazılmaması gereken cümleler

- Yöntem trafo aşımını veya kesintiyi önledi.
- E veya F günlük tepeyi müdahalesiz günün altına indirdi. E için 810/810 karşılaştırmada günlük 15 dk tepe A'nın üzerindedir. F için değişken yükte günlük anma aşımı A'ya göre ortalama artmıştır.
- `%10` veya `%15` otel hedefi tutuldu.
- 810 bağımsız test veya 360 bağımsız gün.
- Saha ölçümü, gerçek otel, gerçek Antalya TMYx, kesinti olasılığı, trafo sıcaklığı.
- H2 veya H3 doğrulandı.
- Kol C koşuldu.
- Enerji tasarrufu ana sonuçtur.
- Panel tek bir koşuyu toplu deneyin yerine koyar.

Konfor ihlalinin 0 kalması yazılabilir. Bu, model içi bir sonuçtur.

## 9. Raporda birlikte durması gereken sonuçlar

Bir yöntem için yalnız olumlu ölçüyü yazma. En az şu çiftleri birlikte ver:

- E: dönüş ek piki D'ye göre düştü; olay azaltımı ve hedef isabeti düştü; günlük tepe A'nın üzerinde kaldı; üst `%10` payı yükseldi.
- F: D'ye göre ek pik düştü; A'ya göre günlük aşım enerjisi ortalama arttı; olay azaltımı `0,086 kW` kaldı; yük birkaç odada toplandı.
- D: olay ortalaması düştü; dönüşte günlük tepe yükseldi.
- 2C: kademeli dönüş günlük tepeyi düşürmedi.

## 10. Açık işler

Bunlar raporun sınırlılık bölümüne yazılır. Yeni deney yapılmadan sonuç uydurulmaz.

- Kol C koşulmadı.
- `%60` ve `%90` doluluk ana deney matrisi koşulmadı.
- Gerçek Antalya TMYx EPW eklenmedi.
- Saha kalibrasyonu yok.
- Fiziksel tablet ve Streamlit Community Cloud son denetimi kayıtlı değil.
- Sıcak dış hava sapmasında dönüş yükünün nasıl değiştiği ve daha çok odaya daha dengeli görev verilip verilemeyeceği açık araştırma sorusudur.
- Yeni kural denenirse `101–110` ve `201–220` görülmüş veridir.

## 11. Biçim

- Görünen metin Türkçe.
- Ondalık ayırıcı virgül. Binlik ayırıcı kullanılıyorsa nokta.
- Birimler: `kW`, `kWh`, `°C`, `°C·dk`, `kVA`.
- Saat 24 saat.
- CSV: UTF-8 BOM, `;`, `,`.
- Her kural kendi belgesinde durur; başka yerden bağlantı verilir.

## 12. Ajanlar arası iş bölümü

Aynı sayıyı iki ajan farklı yuvarlamasın. Bir ajan bir bölüm yazdıysa diğer ajan o bölümdeki sayıyı CSV ile kontrol etmeden değiştirmesin.

Önerilen bölümler:

1. Amaç, sorular, hipotezler: bu dosyanın 2. ve 6. bölümü + `docs/02`.
2. Yöntem: 3., 4. ve 5. bölüm + `docs/parametreler.md` + ilgili yöntem belgeleri.
3. Tek oda ve 2A/2B bulguları: 7.1–7.3.
4. 2C, E doğrulaması, trafo ve F: 7.4–7.7.
5. Sınırlılık ve sonuç: 8., 9. ve 10. bölüm + `docs/11`.

Sonuç paragrafı şu üç olguyu birlikte taşımalıdır: konfor ihlali incelenen otel koşularında 0 kaldı; dönüş ek piki D'ye göre düşürülebildi; günlük aşım, güç hedefi ve yük dağılımı hedefleri tutmadı.
