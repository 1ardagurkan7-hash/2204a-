# Geliştirme yol haritası

| Sıra | İş | Somut teslim ve geçiş ölçütü |
| --- | --- | --- |
| 1 | Tek oda ve tek cihaz | 24 saatlik sıcaklık/güç izi. Klima kapalı ısınma, normal ayar, kısa ayar değişimi ve dönüş. Birim, denge, adım ve çevrim kontrolleri geçer. |
| 2 | 10 odalı karar deneyi | Bir olayın karar günlüğü. İzin ve manuel iptal, konfor sınırı, süre, dinlenme ve komut kısıtları örnek senaryolarda doğrulanır. Bilerek uygulanamaz hedef açıklanır. |
| 3 | 100 oda ve geri dönüş | Farklı oda tipleri, klima dışı yük, sabit 15 dakika pencereleri. Aynı senaryonun tekrarında çıktı yeniden üretilebilir. Dönüş yükü iki saat izlenebilir. |
| 4 | Kontrollü ana deney | 6 kolun eşleştirilmiş blokları, kaynak ve varsayım kaydı. Ayar tohumlarından ayrı test tohumları. Başarısız durumlarla birlikte güç ve konfor dağılımı. |
| 5 | [Tek otel ve sanal trafo](13-trafo-ve-sebeke-modeli.md) | Aynı dış yükle normal, sabit ve dinamik yönetimi karşılaştır. Bir dakikalık anma ve plan aşımı, kalan açık, dönüş ve adaleti doğrula. [İkincil pik deneyinde](06-kontrollu-geri-donus.md) eş zamanlı, sabit aralıklı ve trafo yüküne göre dinamik dönüşleri karşılaştır. |
| 6 | Jüri paneli ve rapor | Hesaplanan sonuçlardan beslenen, veri kaynağını ve varsayımları gösteren değerlendirme ekranı. |
| 7 | Varış ve boş oda | Erken/geç varış, temizlik, hazır oda oranı, ön soğutma ve geri dönüşün ortak planlaması. Birinci araştırma sorularının ölçümü tamamlandığında ele alınır. |

İlk geliştirme oturumu için gerekli kararlar bir cihaz örneği ve model parametre aralıkları, ilk hava profili, aday ayar adımı, başlangıç konfor bandı ve başlangıç koşullarıdır. Belgeli sentetik değerlerle ilk hesap deneyi yapılabilir. Saha pilotu ayrı bir izin, arayüz ve veri işi olarak ele alınır.

İlk oturumun teslimi tek bir karşılaştırmadır. Aynı sıcak günde, normal ayar ve kısa bir ayar değişikliği için birer sıcaklık ve güç izi elde et. Değişikliğin kW ve konfor etkisini ve dönüşü dayandığı varsayımlarla açıkla. Bu planlama aşamasının ardından ilk kodlama oturumu kullanıcı yönlendirmesiyle başlar.
