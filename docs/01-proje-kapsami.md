# Proje kapsamı

## Ölçülebilir amaç

Yoğun saatlerde otelin toplam elektrik gücünü düşürmenin ne kadarının, dolu odalarda küçük ve geçici termostat ayarlarıyla yapılabileceğini belirle. Otel toplamı oda klimaları ile klima dışı tüketimden oluşur. Benzer rahatlık ve hedef başarısı altında yükü kimin taşıdığını göster. Birincil birim kW, enerji tüketimi kWh.

| Aşama | Kapsam | Çıktı |
| --- | --- | --- |
| 1 | Sabit doluluk, izinli odalar, kısa ayar değişiklikleri ve geri dönüş | Güç, konfor, müdahale dağılımı ve uygulanabilirlik |
| 2 | Değişen giriş, temizlik, boş odaların hazırlanması | Gerçek varışta hazır oda oranı ve ortak güç profili |
| Olası saha çalışması | Mevcut otomasyon ve yetkili komutlar, anonim ölçümler | Yerel model kalibrasyonu ve gerçek işletim koşullarında performans |

İlk model bağımsız oda klimalarını temsil edecek. Ortak dış üniteli VRF ve merkezi soğutma ayrı modeller gerektirir. Başlangıçta bir oda, ardından 10 oda ile kural kontrolü ve 100 odalı ana deney öneriliyor.

## Şebekeye uzanan araştırma

Otel yükündeki azalma ile hat tepe yükündeki azalma ancak zamanlar çakışıyorsa birlikte incelenebilir. Dağıtım şirketinden aynı zaman damgalı hat/trafo yükü, otelin hatta bağlantı bilgisi, hava koşuluna bağlı taşıma sınırı ve olay/koruma kayıtları alınabilirse, eşleşen olaylarda otel yük farkını hat profiline uygula ve kapasite üstünde geçirilen süreyi senaryo olarak karşılaştır. Aktif güç farkını tek başına trafo kVA veya hat akımıyla eşitleme. Gerekirse güç faktörü, gerilim ve faz bilgisi kullan. Kesinti sıklığına ilişkin nedensel sonuç için saha tasarımı ve olay verisi gerekir.

## Önceki çalışmaların devri

İlk devir belgesinde 10 kıyı ilçesinde 12.115 uzun, bildirimsiz ilçe-kesinti kaydı ve 9,75 milyon kullanıcı-saat raporlanmıştı. Açıkça aşırı yük kodlanan 486 kayıt kullanıcı-saatin %2,3’ünü oluşturuyordu. Ham kayıtlar burada yeniden incelenmedi. Kodlar otel klimalarının payını göstermiyor. Önceki proje planı, kesinti tablosu ve işlenmiş veri arşivi depoda yok. İlk tasarımın referansı Git geçmişindeki `90ebd6f` commit’idir.

Saha verisinden önce [tek otelli sanal trafo](13-trafo-ve-sebeke-modeli.md) ile eşzamanlı yük etkisi sınanacak. Sonuçlar belirtilen yük ve güç faktörü varsayımları altında geçerlidir.
