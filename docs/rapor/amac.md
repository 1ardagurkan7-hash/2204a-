# Amaç

Bu proje, otellerde klima ayarlarını geçici olarak değiştirerek toplam elektrik gücünün ne ölçüde azaltılabileceğini araştırır. Ana performans ölçütü, otelin sabit 15 dakikalık pencerelerdeki ortalama toplam elektrik gücüdür. Bu amaçla, misafir izni bulunan dolu odalarda klima sıcaklık ayarını geçici olarak 1 °C yükselten bir yönetim algoritması geliştirilmiştir. Algoritma, oda seçiminde sıcaklığa dayalı konfor sınırını ve geçmiş müdahale yükünü gözeterek müdahalelerin az sayıda odada birikmesini sınırlamayı hedefler.

Sentetik simülasyonlarda güç değişimi müdahalesiz koşuya göre ölçülür. Konfor ihlali ve müdahale yükünün odalar arasındaki dağılımı da izlenir. Ayarlar eski değerlerine döndüğünde soğutma yükü yeniden artabileceği için ikincil güç piki de incelenir. Günlük elektrik enerjisi tüketimindeki değişim ayrıca değerlendirilir. Tamamlayıcı sanal trafo deneylerinde, trafo yüküne duyarlı öngörücü oda seçimi de dâhil olmak üzere yönetim yaklaşımlarının anma aşımının süresine ve enerjisine etkisi incelenir.

## Cümlelerin bilimsel işlevi

| Cümle | İşlev |
|---|---|
| 1 | Klima yönetimiyle toplam otel gücünün azaltılabilirliğini ana araştırma sorusu olarak kurar. |
| 2 | Birincil ölçütü ve sabit 15 dakikalık ölçüm penceresini tanımlar. |
| 3 | Ar-Ge çıktısını, müdahalenin büyüklüğünü ve hangi odalara uygulanabildiğini belirtir. |
| 4 | Oda seçiminin çözmeye çalıştığı sorunu, konfor sınırı altında müdahale yükünün birkaç odada birikmesi olarak açıklar. |
| 5 | Güç değişimi için müdahalesiz koşuyu referans alır ve çıkarımı sentetik simülasyonla sınırlar. |
| 6 | Konfor ihlalini ve müdahale yükünün odalar arasındaki dağılımını ayrı değerlendirme ölçütleri olarak verir. |
| 7 | Ayarlar geri alındığında soğutma yükü artabileceği için dönüş ek pikinin izlenmesini gerekçelendirir. |
| 8 | Günlük tüketim değişimini ayrı bir enerji ölçütü olarak tanımlar. |
| 9 | Sanal trafoyu tamamlayıcı deney olarak konumlandırır ve aşımın süresini ve enerjisini belirtir. |

## V3’e göre revizyon

V3’ün uzun açılışı iki cümleye bölündü. İlk cümle araştırma sorusunu, ikinci cümle ana performans ölçütünü veriyor. Algoritma geliştirme ayrı bir Ar-Ge hedefi olarak görünür hâle getirildi ve oda seçiminin konfor sınırı ile geçmiş müdahale yükünü nasıl dikkate aldığı açıklandı. Geri dönüşte soğutma yükünün yeniden artabilmesi, ek pik ölçümünün gerekçesi olarak eklendi. Oda sayıları, yüzdelik güç hedefleri ve alt deney ayrıntıları Yöntem’e bırakıldı.

Güç değişimi kW ile değerlendirilir. Günlük tüketim farkı gün boyunca harcanan toplam elektrik enerjisine, trafo aşım enerjisi ise anma sınırı üzerindeki güç fazlasının zaman toplamına karşılık gelir. Her iki enerji ölçütü kWh ile ifade edilir.

## Jüri değerlendirmesi

Metin, şablonun istediği problem, somut hedef ve Ar-Ge içeriğini doğrudan veriyor. Jürinin en çok açıklama isteyebileceği kavramlar konfor ve adalet. Konfor, modelde sıcaklık sınırının aşılmasıyla değerlendirilir. Adalet değerlendirmesi, geçmiş müdahale yükünün odalar arasındaki dağılımına dayanır. Bu ölçütlerin hesabı ve karşılaştırma kolları Yöntem’de açıklanır. Bulgularla bağlantı kurulurken, adalet hipotezinin Kol C olmadan kısmen sınandığı ve sanal trafo deneyindeki öngörücü oda seçiminin kademeli geri dönüş sınamasından ayrı olduğu korunmalıdır.

[2026–2027 TÜBİTAK şablonu](../sablonlar/TUBITAK-2204-A-Proje-Yazma-Sablonu-2026-2027.docx) · [Proje raporu](../../proje.docx) · [Rapor brifingi](../../RAPOR_BRIFING.md) · [Araştırma soruları ve hipotezler](../02-literatur-ve-ozgunluk.md)
