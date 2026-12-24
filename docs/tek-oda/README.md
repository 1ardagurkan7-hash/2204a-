# İlk tek oda deneyinin sonuçları

Her profil için 24 saat normal dengelemenin ardından üç eşleştirilmiş 24 saatlik kol ölçüldü. Aşağıdaki sonuçlarda fizik adımı 1 dakikadır. Güç farkının işareti müdahaleli eksi normaldir. Dönüş gücü, 120 dakika içindeki en büyük pozitif adım ortalaması farkıdır. Ek kWh aynı pencerenin pozitif farkları üzerinden hesaplanır.

| Dış hava | Kol | Günlük kWh | 14.00 anlık ΔkW | Komut ort. ΔkW | Azalma süresi (dk) | Dönüş ek kW | Dönüş ek kWh | 24 °C’ye erişim (dk) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 27–37 °C | Normal | 5,170804 | — | — | — | — | — | — |
| 27–37 °C | I | 5,176946 | −0,341671 | −0,339866 | 15 | 0,217800 | 0,130003 | Erişilmedi |
| 27–37 °C | 60 dk | 5,266116 | −0,341671 | −0,223418 | 48 | 0,575196 | 0,402912 | 29,76 |
| 29–40 °C | Normal | 5,950799 | — | — | — | — | — | — |
| 29–40 °C | I | 5,952493 | −0,381690 | −0,380105 | 15 | 0,244743 | 0,145894 | Erişilmedi |
| 29–40 °C | 60 dk | 5,954882 | −0,381690 | −0,206522 | 43 | 0,552175 | 0,376947 | 26,54 |

15 dakikalık müdahale sırasında elektrik gücü iki profilde de azaldı. Günlük elektrik tüketimi sırasıyla yaklaşık 0,00614 ve 0,00169 kWh arttı. Bu ölçümler sentetik model koşularına aittir.

## Sayısal geçiş

| Ölçüt | Gözlenen en büyük değer | Eşik |
|---|---:|---:|
| Dengeleme bağımsızken εᵀ | 0,000834 °C | <0,05 °C |
| Dengeleme bağımsızken εᵂ | %0,000226 | <%1 |
| Ortak deney başlangıcında εᵀ | 0,000834 °C | <0,05 °C |
| Ortak deney başlangıcında εᵂ | %0,000680 | <%1 |
| Bağımsız koşularda εᴱ | %1,28×10⁻¹³ altında | <%0,1 |

Sayaç kontrolünde 12 kW × 0,25 saat = 3 kWh. İlk adım başı hava örneklemesinde 27–37 °C için εᵀ = 0,07288 °C bulundu. Küçük sıcaklık farkı gece termostat eşiğinin farklı dakikalarda aşılmasına yol açtı. Orta nokta örneklemesiyle üç kolda da yakınsama eşiği sağlandı. Cihaz parametreleri ve eşikler korundu. Geçiş ölçütleri sayısal tutarlılığı değerlendirir. Ölçülmüş cihaz ve oda verisiyle kalibrasyon yapılmadı. [Ölçüm yöntemi](../07-veri-ve-model-dogrulama.md) · [Ham özet CSV](ozet.csv)

Dikey çizgiler 14.00 komut başlangıcını ve 14.15 ile 15.00 bitişlerini gösterir.

![27–37 °C profilinde sıcaklık ve güç](27-37.png)

![29–40 °C profilinde sıcaklık ve güç](29-40.png)
