# İlk fizik deneyi ve geçiş

[Tek oda takvimi ve eşikler](parametreler.md#fizik-deneyi-ve-geçiş) · [Model](03-fiziksel-simulasyon-modeli.md)

Aynı başlangıç ve hava koşullarında normal Tₛ ile I boyunca Δu eklenmiş ayarı karşılaştır. Ayrı fizik testinde Δu komutunu tᶠ boyunca uygula. Bu test otel olayının süre ve dinlenme kurallarından muaftır.

Sıcaklık ve elektrik gücü grafiklerini, günlük kWh değerini, normale göre azalan kW ve süresini, ısınma süresini, dönüşteki ek kW ile kWh değerlerini kaydet. Güç farkını aynı andaki normal çalışmaya göre al. Enerji için gücü saat üzerinden biriktir.

## Geçiş şartları

- Depolanan ısı değişimi C × (son sıcaklık − ilk sıcaklık) ile net ısı akışının zaman toplamını karşılaştır. Bağıl hata εᴱ şartını sağlamalı.
- Aynı girişleri farklı fizik adımlarıyla çalıştır. Eşleşen zamanlardaki sıcaklık farkı εᵀ ve ince adıma göre günlük elektrik enerjisi farkı εᵂ koşullarını sağlamalı.
- Ptest × W hesabı Etest değerini vermeli.

Geçiş için tüm kontrolleri belgelemek gerekir. Bunlar sayısal tutarlılık kontrolleridir. [Deney kaydı](tek-oda/README.md)

## Tek oda ölçüm yöntemi

[Sayısal kabuller](parametreler.md#tek-oda-başlangıcı-ve-ölçüm-kararları) · [Pytest kontrolleri](../tests/)

**VARSAYIM** · Her profil ve fizik adımı için önceki gün normal ayarda dengeleme yapılır. Sıcaklık, integral, kapasite, hedef, kompresör durumu ve son geçişten beri geçen süre üç kola aynen aktarılır. Sayaç yalnız sonraki günü kapsar. Dengeleme süresi periyodik kararlı duruma ulaşıldığını garanti etmez.

**VARSAYIM** · Komutlar I başlangıcında başlar, bitiş anında normal ayara dönülür. ΔP aynı anda müdahaleli güç eksi normal güçtür. Anlık fark, anahtarlama sonrası ilk güçten hesaplanır. İlk adım farkı ve komut ortalaması ayrıca kaydedilir. En büyük azalma max(0, −min ΔP), azalma süresi yalnız komut içindeki negatif farkların toplam süresidir. Isınma süresi komut başından Tₕ’ye ilk erişime kadar geçen süredir. Adım içinde doğrusal ara değer alınır. Hedef başlangıçta sağlanmışsa süre sıfırdır. Bitişe kadar sağlanmazsa değer boş bırakılır.

**VARSAYIM** · Her komutun bitişiyle başlayan tₚ boyunca aynı andaki pozitif farkın en büyüğü ek kW, pozitif farkların saat üzerinden toplamı brüt ek kWh verir. Daha düşük güç çekilen anlar bu toplamdan düşülmez. Günlük net değişim ayrı yorumlanır.

**VARSAYIM** · Isıl hata = |C(Tₛₒₙ − Tᵢₗₖ) − Σ[(Tₐ − T)/R + Qᵢ + güneş − Q] Δt| / Eₚ. Paydada her akışın mutlak değeri ayrı toplanır. Böylece birbirini dengeleyen kazanç ve soğutma paydada birbirini götürmez. Tüm akışlar sıfırsa oran tanımsızdır ve hesap hata verir.

**VARSAYIM** · Aynı başlangıçla iki kıyas yapılır. İlkinde dengeleme başlangıcı aynıdır ve her adım kendi dengelemesini yürütür. İkincisinde iki çözüm de temel adımın dengeleme sonundan başlar. Tüm ortak zamanlardaki (gün sonu dahil) en büyük mutlak sıcaklık farkı ve |E(kaba) − E(ince)| / E(ince) kullanılır. Kontrol örnekleme süresi sabittir. Kıyas fizik adımına duyarlılığı ölçer.
