# Tek oda modelinin birimleri

[Parametreler](docs/parametreler.md) ve [fizik denklemleri](docs/03-fiziksel-simulasyon-modeli.md) için birim sözlüğü. [Tarama kapsamı](DIMENSIONAL_SCOPE.json) yalnızca üretim kodunu kapsar. Öncelik, aritmetik örüntülerinin yoğunluğunu gösterir.

## Temel büyüklükler

| Gösterim | Anlam ve örnek |
|---|---|
| `{s}`, `{min}`, `{h}` | Saniye, dakika ve saat. Zaman alanları sırasıyla `_s`, `_min` ve `_h` ile biter. |
| `{°C}`, `{K}` | Oda, ayar ve dış hava sıcaklıkları °C cinsindendir. İki sıcaklığın farkı K cinsindendir. 1 °C değişim 1 K eder. |
| `{kW}` | Isıl akış veya elektrik gücü. Çalışırken soğutma kapasitesini COP'ye bölmek elektrik gücünü verir. |
| `{1}` | Boyutsuz katsayı, faz, süre oranı veya bağıl hata. |

## Türetilmiş birimler

| Gösterim | Kullanım |
|---|---|
| `{s/min}`, `{s/h}` | Bir dakikada 60, bir saatte 3 600 saniye bulunur. Saniyeyi ilgili katsayıya bölerek dakika veya saat elde edilir. |
| `{kWh}` | Ortalama güç ile saat cinsinden sürenin çarpımı. Isıl denge ve elektrik sayacı ayrı hesaplanır. |
| `{K/kW}`, `{kWh/K}` | Isıl direnç R ve ısıl kapasite C. Çarpımları saat cinsinden zaman sabitidir. |
| `{K·min}`, `{kW/K}` | PI hata integrali ve oransal kazanç. İntegralin dakika cinsinden Tᵢ'ye bölümü K verir. |

## Sayısal ölçek

Zaman sayacı tam saniye, fizik hesabı kayan noktalıdır. Sabit ondalık ölçek öneki yoktur. Raporun `_pct` sütunları, boyutsuz hata oranının 100 ile çarpılmış hâlidir.
