# İkinci aşama · sanal trafo

Tek otel ve aynı trafoya bağlı diğer tüketiciler için [trafo parametrelerini ve tek oda modeliyle tutarlı örneği](parametreler.md#sanal-trafo-ve-örnek-denetimi) kullan. Önceki `0,75 kW/oda` tahmini tek oda simülasyonunun 14.00–16.00 çekişinin (`0,33–0,37 kW/oda`) iki katından fazla olduğu için düzeltildi.

Trafo çıkışında `P = otel dışı yük + toplam otel gücü`. Sabit ortak güç faktöründe `S = P / f`. Böylece kVA, kW'tan türetilir ve bağımsız bilgi sağlamaz. Yüklenme oranı `S / N`'dir. Anma gücünden plan payını çıkar ve `f` ile çarparak aktif güç tavanını bul (`500 × 0,95 × 0,95 = 451,25 kW`). [Mevcut desteği içeren açık hesabını](04-klima-kontrol-mekanizmasi.md) burada bu tavana uygula.

## Ulaşılabilir hedef ve stres senaryosu ayrımı

- **Ulaşılabilir ana senaryo (`Bₜ = 400 kW`):** Taban yük (`400 + 40 = 440 kW`) tavanın (`451,25 kW`) altındadır. Yaklaşık `28 kW` klima yüküyle oluşan `16,75 kW` aşım, otel klima esnekliğiyle fiziksel olarak azaltılabilir.
- **Fiziksel olarak ulaşılamayan stres senaryosu (`Bₜ = 420 kW`):** Taban yük (`460 kW`) tavanı tek başına `8,75 kW` aşar; klima yükü sıfırlansa bile hedef tutmaz. Bu durum ana başarı ölçütüne karıştırılmaz, yalnızca kontrolcünün karşılanamayan açığı doğru kaydettiğini sınayan ayrı bir stres senaryosu olarak raporlanır.

[Dönüş alt deneyinde](06-kontrollu-geri-donus.md) dinamik karar için mevcut komutlarla beklenen toplamdan dönecek grubun mevcut tahminini çıkar ve toparlanma tahminini ekle. Dönüş sonrası bu toplamı plan tavanıyla karşılaştır. Kararlaştırılmış dönüşleri tekrar sayma. Anma aşımının büyüklüğünü ve süresini izle. Kesinti, trafo sıcaklığı veya arıza sonucu çıkarma.
