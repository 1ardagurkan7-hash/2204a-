# İlk fizik deneyi ve doğrulama düzeyleri

[Tek oda takvimi ve eşikler](parametreler.md#fizik-deneyi-ve-geçiş) · [Model](03-fiziksel-simulasyon-modeli.md) · [Deney kaydı](tek-oda/README.md)

Aynı başlangıç ve hava koşullarında normal `Tₛ` ile `I` (15 dk) boyunca `Δu` eklenmiş ayarı karşılaştır. Ayrı fizik stres testinde `Δu` komutunu `tᶠ` (60 dk) boyunca uygula. Buna ek olarak, gerçek konfor üst sınırına (`Tₛ + ΔTᵤ = 24 °C`) güvenlik payı `m` kadar yaklaşıldığında komutu erken kesen **konfor korumalı senaryoyu** (`m = 0,3 °C` ve `m = 0,0 °C`) aynı başlangıç koşulundan çalıştır.

## Doğrulama düzeylerinin ayrımı

Bilimsel şeffaflık gereği üç farklı kontrol düzeyi birbirinden kesin olarak ayrılır:

1. **Temel birim testi:** `Ptest × W = 12 kW × 0,25 saat = 3 kWh` kontrolü bir fiziksel doğrulama değil, yalnızca enerji toplayıcı fonksiyonun (`energy`) birim dönüşümüne ilişkin temel birim testidir.
2. **Analitik doğrulama (bağımsız matematiksel referans):** Sabit dış hava (`Tₐ`), sabit güneş (`Qₛ`) ve sabit soğutma (`Q`) altında 1R1C diferansiyel denkleminin kapalı biçimli analitik çözümü SymPy ile bağımsız olarak türetilir:
   `T(t) = T∞ + (T₀ − T∞) exp(−t / (R·C))`, `T∞ = Tₐ + R (Qᵢ + Qₛ − Q)`.
   İleri Euler adımının bu analitik çözüme göre hatası hem `1 dk` hem `10 sn` adımlarında ölçülür; adım 6 kat küçüldüğünde hatanın `~6` kat azalması (`O(Δt)` yakınsama) sayısal çözücünün doğruluğunu gösterir.
3. **Sayısal tutarlılık (geçiş şartları):**
   - Depolanan ısı değişimi `C × (Tₛₒₙ − Tᵢₗₖ)` ile net ısı akışının zaman toplamı arasındaki bağıl hata `εᴱ < %0,1` olmalıdır. Bu kontrol kodun kendi ayrık denklemini yeniden topladığı için *sayısal tutarlılık* sağlar, fiziksel model doğrulaması değildir.
   - Aynı girişler `1 dk` ve `10 sn` fizik adımlarıyla çalıştırıldığında eşleşen zamanlardaki maksimum sıcaklık farkı `εᵀ < 0,05 °C` ve günlük elektrik enerjisi farkı `εᵂ < %1` olmalıdır.
4. **Gerçek saha doğrulaması (henüz yapılmadı):** Gerçek bir odadan sıcaklık kaydedici ve enerji ölçerle toplanmış veriye göre `R`, `C` ve `COP` kalibrasyonu yapılmadığı sürece model "sahada doğrulanmış" sayılmaz.

## Tek oda ölçüm yöntemi

[Sayısal kabuller](parametreler.md#tek-oda-başlangıcı-ve-ölçüm-kararları) · [Pytest kontrolleri](../tests/)

- **VARSAYIM** · Her profil ve fizik adımı için önceki gün normal ayarda 24 saat dengeleme yapılır; son durum tüm kollara aynen aktarılır.
- **VARSAYIM** · İşaretli güç farkı `ΔP = P_müdahaleli − P_normal`'dir. Müdahale sırasında **ortalama güç farkı (kW)** ile **ertelenen net enerji (kWh)** birlikte kaydedilir.
- **VARSAYIM** · Komut bitiminden (veya erken kesilme anından) itibaren `tₚ = 120 dk` boyunca hem **en büyük pozitif ek güç (kW)**, hem **pozitif ek tüketim (kWh)**, hem de aynı penceredeki **net enerji farkı (kWh)** (düşük güç çekilen anlar dahil) yan yana raporlanır. Günlük toplam enerji farkı ayrıca verilir.
- **VARSAYIM** · Komut süresince kompresör rejimleri (tam kapalı, kapasite kısılı, değişmeyen, normalden yüksek) dakika bazında ayrıştırılır. Konfor korumalı senaryoda komut kaldırıldıktan sonra oluşan ek sıcaklık artışı (`post_release_overshoot_c`) ve `24 °C` üstü konfor ihlal süresi ayrıca ölçülür.
- **VARSAYIM** · Isıl hata `|C(Tₛₒₙ − Tᵢₗₖ) − Σ[(Tₐ − T)/R + Qᵢ + güneş − Q] Δt| / Eₚ` ile hesaplanır; paydada her akışın mutlak değeri ayrı toplanır.

## Aşama 2A normal otel kontrolleri

[Normal otel parametreleri](parametreler.md#aşama-2a-normal-küçük-otel) · [Sonuçlar](kucuk-otel/README.md) · [Testler](../tests/test_hotel.py)

- Aynı tohum oda, misafir ve yük kayıtlarını birebir üretir. Bir odanın C değerini değiştirince diğer odanın tüm serisi aynı kalır.
- Aynı R, C, tercih, cihaz ve hava girdileriyle bir dolu odanın dengeleme durumu ve ölçüm serisi tek oda normal motoruyla birebir eşleşir.
- 25 odada 20 dolu ve izinli, 5 boş kayıt vardır. Boş odada klima enerjisi sıfırdır. Oda sıcaklığı güneş ve iletim ile evrilir.
- 24 saat dengelemenin son durumu ölçüme aktarılır. Ölçüm 00.00 dahil, 24.00 hariç 1.440 adet dakika başlangıcı ve son adımda 24.00 sıcaklığını içerir. Sayaç ölçüm gününün ilk adımında başlar.
- Her dakikanın ortalama gücü kW olarak kayıt edilir. Oda klimalarının toplamı ile klima dışı yük, otel gücünü verir. Sayaç her adımda güç × 1/60 saat kadar artar. 96 pencere 00.00’dan itibaren ardışıktır. 12 kW sabit yük, 15 dakikada 3 kWh ve 12 kW ortalama verir.
