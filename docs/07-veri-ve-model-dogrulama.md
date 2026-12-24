# İlk fizik deneyi ve geçiş

[Tek oda takvimi ve eşikler](parametreler.md#fizik-deneyi-ve-geçiş) · [Model](03-fiziksel-simulasyon-modeli.md)

Aynı başlangıç ve hava koşullarında normal Tₛ ile I boyunca Δu eklenmiş ayarı karşılaştır. Ayrı fizik testinde Δu komutunu tᶠ boyunca uygula. Bu test otel olayının süre ve dinlenme kurallarından muaftır.

Sıcaklık ve elektrik gücü grafiklerini, günlük kWh değerini, normale göre azalan kW ve süresini, ısınma süresini, dönüşteki ek kW ile kWh değerlerini kaydet. Güç farkını aynı andaki normal çalışmaya göre al. Enerji için gücü saat üzerinden biriktir.

## Geçiş şartları

- Depolanan ısı değişimi C × (son sıcaklık − ilk sıcaklık) ile net ısı akışının zaman toplamını karşılaştır. Bağıl hata εᴱ şartını sağlamalı.
- Aynı girişleri farklı fizik adımlarıyla çalıştır. Eşleşen zamanlardaki sıcaklık farkı εᵀ ve ince adıma göre günlük elektrik enerjisi farkı εᵂ koşullarını sağlamalı.
- Ptest × W hesabı Etest değerini vermeli.

Geçiş için tüm kontrolleri belgelemek gerekir. Bunlar sayısal tutarlılık kontrolleridir. [Açık tanımlar](../PROJECT_STATE.md)
