# Sayısal parametreler

Bütün tabloların sütunları sembol, birim, değer, aralık veya duyarlılık ve kullanımdır. **HESAP olarak işaretlenen birim dönüşümleri ve türetilmiş örnekler dışında her satır VARSAYIM**. Bu etiket tasarım seçimlerini de kapsar. HESAP satırları girdi varsayımlarını doğrulamaz. Tire ayrı bir aralık verilmediğini gösterir.

## Oda ve inverter

| Sembol | Birim | Değer | Aralık | Kullanım |
|---|---|---|---|---|
| Model | yapı | 1R1C | — | Tek ısıl düğüm |
| Δt | dk | 1 | karşılaştırma 10 sn | Fizik adımı |
| R | K/kW | 25 | otelde ±%30 | Isıl direnç |
| C | kWh/K | 0,5 | tek oda 0,1 ve 1,5, otelde temel değerin ±%30’u | Isıl kapasite |
| Qᵢ | kW | 0,15 | — | İç kazanç |
| G | kW | 0,4 | 0–0,4 | Gündüz sinüs tepesi |
| Tₐ | °C | günlük sinüs | 27–37 ve 29–40 | Her iki profilin tepesi 15.00 |
| Q | kW ısıl | çalışırken 0,6–3,0 | kapalı 0 | Duyulur kapasite |
| COP | oran | 3 | 2,5 ve 4 | Sabit çalışma katsayısı |
| Pᵦ | kW | 0,01 | — | Bekleme |
| Kₚ | kW/K | 1 | — | PI oransal kazanç |
| Tᵢ | dk | 20 | — | İntegral süresi |
| τ | dk | 3 | — | Kapasite tepki zaman sabiti |
| b | °C | ±0,5 | — | Asgari kapasite aç-kapa bandı |
| tₐç, tₖₐₚ | dk | 3, 3 | — | Asgari çalışma ve durma |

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
| n | oda | 1 → 10 → 100 | — | Geliştirme sırası |
| Tₘ | °C | düzgün | 22–25 | Otelde tercih |
| d | % | 80 geliştirme | 60 ve 90 ana deney | Doluluk |
| p | % | 70 | — | Dolu odalarda izin |
| H | kW | 40 | ±%5 gürültü | Klima dışı yük |
| δₐ | °C | 0 tahmin | gerçek ±1 | Dış hava sapması |
| ΔTᵤ | °C | +1 | — | Tercihe göre konfor üst sınırı |
| m | °C | 0,3 | 0 ve 0,5 | Tahmin payı |
| O | saat | 14.00–16.00 | günde 1 olay | Bildirim 15 dk önce |
| tₘₐₓ, tᵣ | dk | 15, 15 | — | Azami müdahale ve asgari dinlenme |
| Δk, Δg | dk | 5, 1 | — | Seçim ve koruma |
| r | % | 5, 10, 15 | — | İstenen azaltım |
| wₚ, wᵧ, wₜ | oran | 0,5, 0,3, 0,2 | her girdi 0–1 | Güç, ters geçmiş yük, geçen süre |
| tₒ | saat | 16.00 | — | Ortak dönüş |
| tₛ | saat | 16.00, 16.05, 16.10 | 3 grup | Kademeli dönüş |
| tₑ | saat | 15.45, 15.50, 15.55 | tₛ − 15 dk (HESAP) | İlgili dönüş için en erken başlangıç |
| Çakışma | dk | 14.00–16.00 = 120 | 120 > 15 (HESAP) | Erken başlayan oda ortak bitişe kadar tutulamaz |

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
| a | % | 5 | 2 ve 10 | Plan payı |
| Bₜ | kW | 420 | tepe 15.00 | Otel dışı yük |
| Eski örnek | kW | 120 | 100 × 3 / 3 = 100 (HESAP) | Eski klima yükü temel COP ile tüm odalar açıkken bile üst kapasiteyi aşar |
| Yeni örnek | kW | 80 × 0,75 = 60 (HESAP) | 0,75 kW elektrik/çalışan cihaz VARSAYIM | Geliştirme doluluğu, boş cihazlar kapalı, gürültüsüz |
| Örnek toplam | kVA | (420 + 40 + 60) / 0,95 ≈ 547,37 (HESAP) | — | Yalnız aritmetik kontrol |
| Taban | kW | 420 + 40 = 460 (HESAP) | 500 × 0,95 × 0,95 = 451,25 (HESAP) | Tepede klima sıfır olsa bile plan açığı 8,75 kW. Hedef karşılanamaz durum olarak korunur. |
