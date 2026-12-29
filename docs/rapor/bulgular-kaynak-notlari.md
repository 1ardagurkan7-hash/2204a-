# Bulgular kaynak notları

Bu dosya `proje.docx` içindeki Bulgular sayılarının izini tutar. Word raporuna eklenmez. Simülasyon yeniden çalıştırılmadı. CSV dosyaları değiştirilmedi.

## Revizyon · 29 Aralık 2026

Bulgular metni, Tablo 5–7 başlıkları ve Şekil 5–9 yeniden düzenlendi. Sayılar aynı CSV hesaplarından korunmuştur. Şekil 8 artık yalnız günlük aşım enerjisini gösterir; F−A müdahale, dönüş ve günlük net farkı Şekil 9’dadır. `%10` hedefi için rapor cümlesi şudur: `%10 azaltım hedefi, incelenen 960 pencerenin hiçbirinde karşılanamadı`. Payda, değişken yükteki 120 F bloğunun 8’er penceresidir. `docs/trafo/ongorucu/kor.csv` içinde `grid=pik` ve `arm=F` için `hits` toplamı 0’dır.

Deney CSV’leri UTF-8, virgül ayraçlı ve ondalık noktalıdır. Brifingdeki noktalı virgül ve ondalık virgül varsayımı bu dosyalar için geçerli değildir. Tanımsız `top_share_pct` değerleri sıfıra çevrilmedi.

Şekil üretimi: `docs/rapor/sekiller/bulgular/uret.py`.

## Tek oda

| Alt başlık | Kaynak | Sütunlar | Filtre | Tohum | Karşılaştırma | Pay/payda | Yöntem | Yuvarlanmamış | Raporda | Şekil/tablo |
|---|---|---|---|---|---|---|---|---|---|---|
| Sayısal tutarlılık | `docs/tek-oda/ozet.csv` | `balance_pct`, `fine_balance_pct`, `max_temp_diff_c`, `common_energy_diff_pct` | 6 satır | yok | 1 dk ve ince adım | satırların en büyüğü | mutlak maksimum | denge 1,010505e-13; sıcaklık 0,000834; enerji %0,000680 | 1,02×10⁻¹³; 0,000834 °C; %0,000680 | metin |
| Analitik | `docs/tek-oda/analitik.csv` | `dt_s`, `max_abs_err_c`, `scenario` | 4 satır | yok | 60 s / 10 s | hata oranı | 60 s hata / 10 s hata | 0,003992; 0,002132; oran 6,00391 | 0,003992 °C; 0,002132 °C; 6,00 | metin |
| 15 dk müdahale | `docs/tek-oda/ozet.csv` | `mean_delta_kw`, `peak_extra_kw`, `comfort_violation_min`, `off_min` | `case=I` | yok | I − normal | iki profil | satır değeri | −0,339866; −0,380105; 0,217800; 0,244743 | 0,340 kW; 0,380 kW; 0,218 kW; 0,245 kW | Tablo 5, Şekil 5 |
| Korumasız stres | `docs/tek-oda/ozet.csv` | `comfort_violation_min`, `peak_extra_kw` | `case=tf` | yok | 60 dk stres | iki profil | satır değeri | 37; 38; 0,575196; 0,552175 | 37 dk; 38 dk; 0,575 kW; 0,552 kW | Tablo 5, Şekil 5 |
| Korumalı stres | `docs/tek-oda/korumali.csv` | `margin_c`, `actual_command_min`, `comfort_violation_min`, `peak_extra_kw` | pay 0,3 ve 0,0 | yok | korumalı 60 dk | iki profil | satır değeri | ihlal 0/0 ve 3/4; ek güç 0,296870; 0,303588; 0,413914; 0,419971 | 0; 3; 4 dk; 0,297; 0,304; 0,414; 0,420 kW | Tablo 5, Şekil 5 |

H1 kaydı CSV ile uyumludur: korumasız ihlal 37 ve 38 dk, pay 0,30 °C iken 0, pay 0 °C iken 3 ve 4 dk.

## 25 oda

| Alt başlık | Kaynak | Sütunlar | Filtre | Tohum | Karşılaştırma | Pay/payda | Yöntem | Yuvarlanmamış | Raporda | Şekil/tablo |
|---|---|---|---|---|---|---|---|---|---|---|
| Müdahalesiz tepe | `docs/kucuk-otel/ozet.csv` | `profile_c`, `peak_15min_kw`, `other_share_pct` | 20 satır | 1–10 | A | profil içi min–maks | aralık | 16,846183–17,409698; 17,624705–18,291638; pay %66,294–%70,958 | 16,846–17,410; 17,625–18,292 kW; %66,3–%71,0 | metin |
| Hedef ve gerçekleşen | `docs/kucuk-otel/2b/kosular.csv` | `rate_pct`, `hotel_pct`, `ac_pct`, `reduction_kw`, `hits`, `a_event_kw` | 60 satır, hedef başına 20 | 1–10 | D − A | hedef başına 20 koşu; isabet paydası 160 pencere | aritmetik ortalama; isabet toplamı | otel %3,487; %4,083; %3,868; klima %8,104; %9,502; %8,971; azaltım 0,612319; 0,716697; 0,680593; isabet 89; 46; 29; A olay 17,659069 | %3,49; %4,08; %3,87; %8,10; %9,50; %8,97; 0,612; 0,717; 0,681 kW; 89; 46; 29 / 160; 17,659 kW | Şekil 6 |
| Tepe ve enerji | `docs/kucuk-otel/2b/kosular.csv` | `d_event_kw`, `a_event_kw`, `d_day_kw`, `d_return_kw`, `d_kwh`, `a_kwh`, `d_violation_c_min` | 60 | 1–10 | D ve A | 60 gün | sayım, min–maks, ortalama fark | olay tepesi yüksek 57; gün tepesi 21,022542–22,061633; dönüş=gün 60; enerji farkı −0,007969; en büyük mutlak 0,213139; ihlal 0 | 57/60; 21,023–22,062 kW; −0,008 kWh; 0,213 kWh | metin |

Brifingdeki 21,30–21,81 kW aralığı grup ortalamalarına aittir. Gün düzeyindeki CSV aralığı 21,023–22,062 kW’tır. Raporda gün aralığı yazıldı.

## Bileşen deneyi

Kaynak: `docs/kucuk-otel/2c/kosular.csv`. Filtre: 360 satır, 60 blok. Tohum: 1–10. C kolu yoktur.

| Karşılaştırma | Sütunlar | Yöntem | Yuvarlanmamış | Raporda |
|---|---|---|---|---|
| D ve B-rastgele | `reduction_kw`, `hits`, `rebound_kw` | kol ortalaması; isabet toplamı / 480 | 0,669870 ve 0,691238; fark −0,021368; isabet 164 ve 168; ek pik 4,803892 ve 4,782900 | 0,670 ve 0,691 kW; −0,021 kW; 164/480 ve 168/480; 4,804 ve 4,783 kW |
| D ve D-adalet | `reduction_kw`, `rebound_kw`, `day_peak_15m_kw`, `p90_p10_c`, `hits` | aynı blokta üç ölçütün birlikte eşitliği; ortalama fark | aynı 43; P90 0,021325 ve 0,022442; fark +0,001117; isabet 164 ve 167 | 43/60; 0,0213 ve 0,0224 °C; 0,0011 °C; 164/480 ve 167/480 |
| D ve D-dönüş | `rebound_kw`, `day_peak_15m_kw` | eşleştirilmiş ortalama fark; D tepesi daha yüksek sayısı | ek pik farkı +0,022129; tepe yüksek 51; tepe farkı +0,243220 | +0,022 kW; 51/60; +0,243 kW |
| E ve D, E ve A | `rebound_kw`, `reduction_kw`, `overall_reduction_pct`, `hits`, `day_peak_15m_kw`, `p90_p10_c`, `top_share_pct`, `day_kwh` | ortalama; sayım | E ek pik 1,165585; azaltım 0,231527 ve %1,322; isabet 32, hepsi %5; E−A tepe +0,631710, 60/60; P90 0,010417; üst pay %40,634; en büyük olay azaltımı %4,901788; enerji 350,571–350,592 | 1,166 ve 4,804 kW; 0,232 kW; %1,32; 32/480; +0,632 kW; 0,0104 °C; %40,63; %4,90; 350,571–350,592 kWh |

## Ölçek testi

Kaynak: `docs/dogrulama/kosular.csv`, `group=test`. 810 satır = 10 tohum × 3 ölçek × 3 profil × 3 hedef × 3 sapma. Tohum: 101–110. Geliştirme satırları (`group=dev`, 90 satır) teste katılmadı.

Bootstrap: her tohumun satır ortalaması alındı, 10 tohum 10.000 kez, üreteç 2204 ile yeniden örneklendi. Aralık, ortalama farkın yüzde 2,5 ve 97,5 yüzdelikleridir.

| Ölçüt | Yuvarlanmamış | Raporda | Şekil/tablo |
|---|---|---|---|
| E ek pik < D | 810/810; ortalamalar 2,663448 ve 11,238663; fark −8,575215; aralık −8,6639 ile −8,4814 | 2,663 ve 11,239 kW; −8,575; −8,664 ile −8,481 | metin |
| E olay azaltımı | 810/810; 0,527567; aralık 0,5249–0,5303 | 0,528 kW; 0,525–0,530 | metin |
| E günlük tepe − A | 810/810 artış; 1,629769; aralık 1,5566–1,6978; gözlenen 0,147328–4,163538 | 1,630 kW; 1,557–1,698; 0,147–4,164 | Tablo 6, Şekil 7 |
| D günlük tepe − A | 9,239876; aralık 9,1203–9,3594 | 9,240 kW; 9,120–9,359 | metin |
| Ölçek yüzdeleri | D %3,655; %3,724; %3,633; E %1,291; %1,294; %1,314 | Tablo 6’daki üç ondalık | Tablo 6, Şekil 7 |
| İsabet | E 348/6480, tümü %5; D 2283/6480 | aynı | metin |
| Sapma ve E ek piki | −1 °C: 2,090346; +1 °C: 3,237154 | 2,090 ve 3,237 kW | metin |
| Konfor | en büyük ihlal 0 | sıfır | metin |

## Sabit trafo

Kaynak: `docs/trafo/kosular.csv`. Filtre: `period=gunluk`, `resolution=dakikalik`, `threshold=anma_475kw`. Tohum: 101–110. 20 profil-tohum koşusu. Bu küme ölçek testinde daha önce kullanılmıştır.

| Senaryo | Kol | Aşan koşu | Ortalama süre (dk) | Ortalama aşım (kWh) | Raporda |
|---|---|---:|---:|---:|---|
| 400 kW | A | 0/20 | 0 | 0 | 0/20 |
| 400 kW | D | 20/20 | 40,50 | 4,789 | 20/20; 40,5 dk; 4,789 kWh |
| 400 kW | E | 10/20 | 6,90 | 0,113 | 10/20; 6,90 dk; 0,113 kWh |
| 420 kW | A | 20/20 | 870,00 | 120,862 | 870 dk; 120,862 kWh |

Plan eşiği `plan_451_25kw` için 400 kW senaryosunda A, D ve E’nin her biri 20/20 koşuda aşmıştır.

## Değişken dış yük

Kaynak: `docs/trafo/ongorucu/kor.csv` ve aralık için aynı satırlardan yeniden hesap. Filtre: `grid=pik`, 120 blok. Tohum: 201–220. Diğer eşikler `400` ve `420` ayrı tutuldu. Geliştirme karşılaştırması `gelistirme.csv`, tohum 1–10, `grid=pik`, 60 blok.

| Ölçüt | Yuvarlanmamış | Raporda | Şekil/tablo |
|---|---|---|---|
| Günlük aşım A, D, E, F0, F | 2,735500; 9,544906; 3,883464; 2,976280; 2,782532 | 2,736; 9,545; 3,883; 2,976; 2,783 kWh | Tablo 7, Şekil 8 |
| F−A günlük aşım | +0,047032; aralık 0,031369–0,063284; düşük/eşit/yüksek 72/21/27 | +0,047 kWh; 0,031–0,063; 72/21/27 | Şekil 9 |
| Müdahale ve dönüş aşımı | −0,199747; +0,246778 | −0,200; +0,247 kWh | Şekil 9 |
| %10 pencere hedefi | F `hits` toplamı 0; 120 blok × 8 pencere | 0/960 | metin |
| Süre farkı | +4,025 dk | 4,025 dk | metin |
| Ek pik D ve F | 19,299207; 1,655891; F daha düşük 120/120; hedef 61/120 | 19,299; 1,656 kW; 120/120; 61/120 | Tablo 7 |
| F azaltım | 0,085945 kW; %0,121300; 2 kW ve %3 birlikte 0; %10 isabet 0 | 0,086 kW; %0,121; 0; 0/960 | metin |
| Üst %10 payı | komutlu 99 blok; 51,626659; eşik 2/99 | %51,627; 2/99 | Tablo 7 |
| Otel günlük tepe | A 70,573882; F 70,952843; 18/40/62 | 70,574; 70,953 kW | metin |
| Hava ayrımı | 27 ve sapma 0: 0,483752 ve 0,246657; 29 ve sapma +1: 7,244149 ve 7,943084 | 0,484 ve 0,247; 7,244 ve 7,943 kWh | metin |
| F−F0 | aşım −0,193748 kWh; süre +1,133333 dk; F0 azaltım −0,013 | 0,194 kWh; 1,133 dk; −0,013 kW | metin |
| 400 kW | A aşımı 9/120; F tamamen giderilen 0; yeni aşım 0 | 9/120; 0 | metin |
| 420 kW | F komut 1/120; aşım A ve F 121,461 | 1/120; 121,461 kWh | metin |
| Geliştirme F−A | +0,039424 kWh | +0,039 kWh | metin |
| Tam önleme | 0/120 | 0/120 | metin |
| Konfor | F ihlali 360/360 satırda 0 | 360/360 | metin |

Tam önleme, değişken yükte A’nın aştığı blokta F aşımının sıfırlanması olarak okunmuştur. Bu koşul hiçbir blokta sağlanmamıştır.

## Brifing ile CSV

- CSV ayıracı brifingdeki noktalı virgül varsayımından farklıdır; hesaplar dosyanın gerçek biçimiyle yapıldı.
- 2B günlük tepe için brifing aralığı grup ortalamasıdır; rapor gün aralığını kullanır.
- Diğer kritik H1, H2, H3 ve F sayıları yuvarlama farkı dışında CSV ile uyumludur. F günlük aşım ortalamaları üç ondalıkta 2,736 ve 2,783 kWh olur.
- 2A klima dışı enerji payı CSV’de %66,3–%71,0’dir. Brifingdeki %67–70 aralığı bu uçları tam kapsamaz; rapor CSV aralığını kullanır.
