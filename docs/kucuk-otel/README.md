# Aşama 2A · 25 odalı normal otel

Deney, 24 saatlik dengeleme ile başlayan ve 00.00–24.00 arasındaki ölçüm gününü kaydeden sentetik bir oteldir. Her koşuda 20 oda dolu ve izinli, 5 oda boştur. İki hava profili ve 1–10 tohumlarıyla 20 koşu çalıştırıldı. Her tohumun oda özellikleri ve klima dışı yükü iki profil arasında aynıdır. [Yöntem ve geçiş kontrolleri](../07-veri-ve-model-dogrulama.md#aşama-2a-normal-otel-kontrolleri) · [Parametre ve varsayımlar](../parametreler.md#aşama-2a-normal-küçük-otel)

## Sonuçlar

| Dış hava | Tohum | Tepe 15 dk ort. | Tepe penceresi | Günlük toplam | Klima | Klima dışı |
|---|---:|---:|---|---:|---:|---:|
| 27–37 °C | 1 | 17,17 kW | 13.30–13.45 | 342,11 kWh | 102,33 kWh (%29,91) | 239,77 kWh (%70,09) |
| 29–40 °C | 1 | 17,98 kW | 13.30–13.45 | 357,98 kWh | 118,21 kWh (%33,02) | 239,77 kWh (%66,98) |

On tohumun tamamında tepe 15 dakika ortalaması 27–37 °C profilinde **16,85–17,41 kW**, 29–40 °C profilinde **17,62–18,29 kW** aralığındadır. Günlük toplam sırasıyla **337,84–344,76 kWh** ve **352,44–362,10 kWh** aralığındadır. Bunlar geliştirme tohumlarındaki en küçük ve en büyük ölçümlerdir. Klima dışı tüketim ve paylar, 10 kW taban yük varsayımına bağlıdır. [20 koşunun özeti](ozet.csv) · [Oda başına günlük klima kWh](oda-enerjisi.csv)

25 odada kullanılan 10 kW (±%5) klima dışı sabit yük, gerçek otellerdeki gün içi değişkenlikten sadeleştirilmiş bir **VARSAYIM**dır. Bu yük günlük toplam enerjinin yaklaşık %67–%70’ini oluşturmaktadır. Aşama 2B’deki %5 / %10 / %15 azaltım hedefleri (~0,9 / 1,8 / 2,7 kW) bu güç ölçeğinde test edilecektir.

## Tohum 1 · dakika kayıtları

| Hava | 25 odanın özellikleri ve başlangıç durumu | 1.440 otel kaydı | 36.000 oda kaydı | 96 güç penceresi |
|---|---|---|---|---|
| 27–37 °C | [Özellikler CSV](27-37-tohum-1-ozellikler.csv) | [Otel CSV](27-37-tohum-1-otel.csv) | Yerelde üretilir (`python -m otel`) | [Pencereler CSV](27-37-tohum-1-pencereler.csv) |
| 29–40 °C | [Özellikler CSV](29-40-tohum-1-ozellikler.csv) | [Otel CSV](29-40-tohum-1-otel.csv) | Yerelde üretilir (`python -m otel`) | [Pencereler CSV](29-40-tohum-1-pencereler.csv) |

36.000 satırlık ham oda kayıtları (`27-37-tohum-1-odalar.csv.gz` ve `29-40-tohum-1-odalar.csv.gz`) depoda tutulmaz; `python -m otel` komutuyla yerel olarak üretilir (varsayılan çıktı klasörü `sonuclar/kucuk-otel`).

`time_s`, ölçüm günü 00.00’dan beri geçen saniye olup dakikanın başlangıcıdır. `temp_c` adım başı, `end_c` adım sonu sıcaklığıdır. Son satırlardaki `end_c` değerleri 24.00’a aittir. `power_kw` oda klimasının adım ortalaması, `instant_kw` o dakikadaki kontrol kararının hemen sonrasındaki gücüdür. `on` ilgili dakika boyunca geçerli kompresör durumudur. PI integrali, kapasite, çalışma/bekleme sayacı ve kümülatif enerji adım sonu değerleridir. Boş odada etkin ayar yoktur ve ilgili hücre boştur. Oda gücü ile enerji sıfır olarak yazılır. `start_s` ve `end_s` güç pencerelerinin başlangıç ve hariç bitişini gösterir.

## Grafikler

Isı haritaları dolu odaların sıcaklık salınımını görünür kılmak için `21,5–26,0 °C` ortak renk ölçeğini kullanır; `26 °C` üzerindeki boş odalar (`30,6–40,2 °C`) turuncu taşma rengiyle ayrıştırılmıştır. Klima enerjisi grafiğinde boş odalar sıfırda kalır. Tüm paneller aynı tabloların ölçümlerinden üretilmiştir.

Not: Güneş kazancının `12.00`'de, dış havanın `15.00`'te tepe yapması nedeniyle 20 koşunun tamamında 15 dakikalık otel güç zirvesi `12.15–13.45` arasında oluşmuştur. Bu bulguya göre otel müdahale olay penceresi `12.30–14.30` (bildirim `12.15`) olarak güncellenmiştir; ortak dönüş `14.30`, kademeli dönüşler `14.30, 14.35, 14.40` olacaktır.

![27–37 °C profilinde tohum 1. Toplam güç, yük bileşenleri, kompresör sayısı, oda sıcaklıkları ve günlük oda enerjisi.](27-37-tohum-1.png)

![29–40 °C profilinde tohum 1. Toplam güç, yük bileşenleri, kompresör sayısı, oda sıcaklıkları ve günlük oda enerjisi.](29-40-tohum-1.png)

[Tüm kayıtları yeniden üretme komutu](../../README.md#aşama-2a--25-odalı-normal-otel)
