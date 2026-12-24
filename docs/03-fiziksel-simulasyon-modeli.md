# Oda ve inverter modeli

[Isıl ve elektriksel parametreler](parametreler.md#oda-ve-inverter)

Oda havası ve ısıl kütle aynı sıcaklıkla temsil edilir. Isı akışları kW, zaman adımı saat cinsinden kullanılır.

**Tᵧₑₙᵢ = T + (Δt/C) × [(Tₐ − T)/R + Qᵢ + güneş − Q]**

Dış hava her profilin orta değeri çevresinde, yarı açıklığı kadar genlikle ve belirtilen tepe saatine kaydırılmış günlük sinüstür. Güneş gündüz pozitif yarım sinüs, gece sıfırdır. Kuru modelde duyulur soğutma toplam soğutmaya eşittir.

PI hatası oda sıcaklığı eksi etkin ayardır. Soğutma isteği Kₚ × (hata + birikmiş hata / Tᵢ) ile hesaplanır. İntegral ve Tᵢ aynı zaman birimini kullanır. Doygunlukta integrali daha fazla doygunluğa sürükleyen birikimi önle (anti-windup). Kapasite isteğini cihaz sınırlarına göre uygula, tepkiyi τ ile geciktir. Asgari kapasitede üst bantta aç, alt bantta kapat. Kompresörün asgari çalışma ve durma sürelerini koru.

Çalışan cihazın elektrik gücü Q/COP, beklemedeki cihazın gücü Pᵦ’dir. Sıcaklık komutu anında sabit bir elektrik azalması sağlamaz.
