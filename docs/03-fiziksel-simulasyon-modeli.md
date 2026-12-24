# Oda ve inverter modeli

[Isıl ve elektriksel parametreler](parametreler.md#oda-ve-inverter)

Oda havası ve ısıl kütle aynı sıcaklıkla temsil edilir. Isı akışları kW, zaman adımı saat cinsinden kullanılır.

**Tᵧₑₙᵢ = T + (Δt/C) × [(Tₐ − T)/R + Qᵢ + güneş − Q]**

Dış hava her profilin orta değeri çevresinde, yarı açıklığı kadar genlikle ve belirtilen tepe saatine kaydırılmış günlük sinüstür. Güneş gündüz pozitif yarım sinüs, gece sıfırdır. Kuru modelde duyulur soğutma toplam soğutmaya eşittir.

PI hatası oda sıcaklığı eksi etkin ayardır. Soğutma isteği Kₚ × (hata + birikmiş hata / Tᵢ) ile hesaplanır. İntegral ve Tᵢ aynı zaman birimini kullanır. Doygunlukta integrali daha fazla doygunluğa sürükleyen birikimi önle (anti-windup). Kapasite isteğini cihaz sınırlarına göre uygula, tepkiyi τ ile geciktir. Asgari kapasitede üst bantta aç, alt bantta kapat. Kompresörün asgari çalışma ve durma sürelerini koru.

Çalışan cihazın elektrik gücü Q/COP, beklemedeki cihazın gücü Pᵦ’dir. Sıcaklık komutu anında sabit bir elektrik azalması sağlamaz.

## Tek odada uygulama sırası

[Başlangıç ve saatler](parametreler.md#tek-oda-başlangıcı-ve-ölçüm-kararları) · [Motor](../src/tek_oda/)

- **VARSAYIM** · Dengeleme başında sıcaklık tercihe eşit, integral sıfır ve kompresör durma kilidini tamamlamış durumda. Gündüz öğleye göre simetrik. Dış hava ve güneşin adım ortalaması, aralığın orta noktasında örneklenerek yaklaşık hesaplanır. İletimde oda sıcaklığının adım başı değeri kullanılır.
- **VARSAYIM** · Termostat ve PI, fizik adımından bağımsız sabit Δtₖ aralıklarında çalışır. Önce eski integralden talep hesaplanır. Kapalı cihaz üst banda ulaşınca ve durma kilidi dolunca açılır. Açık cihazın kapanması için talebin asgari kapasiteye veya altına inmesi, alt banda ulaşılması ve çalışma kilidinin dolması birlikte gerekir. Bant eşitlikleri dahildir.
- **VARSAYIM** · Cihaz kapalıyken integral korunur. Açıkken talep üst sınırda veya üzerindeyse pozitif hata, alt sınırda veya altındaysa negatif hata birikmez. Diğer durumlarda sonraki karar için integrale hata × Δtₖ (K·dk) eklenir.
- **VARSAYIM** · Açılışta kapasite doğrudan asgari değere, kapanışta sıfıra geçer. Böylece yasak aralıkta çalışma olmaz. Açıkken sınırlanmış hedef H sabit tutulur. x = Δt/τ aynı zaman birimlerinde hesaplanır. Q₀ adım başındaki kapasitedir.

**Qₛₒₙ = H + (Q₀ − H) exp(−x)**

**Qₒᵣₜ = H + (Q₀ − H) (1 − exp(−x)) / x**

Isı denkleminde Qₒᵣₜ kullanılır. Çalışan cihazın elektrik sayacına Qₒᵣₜ/COP gücü girer. Sonraki adım Qₛₒₙ ile başlar. Kapalı cihazda soğutma yoktur ve yalnız Pᵦ tüketilir.
