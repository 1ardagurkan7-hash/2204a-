# İkinci aşama · sanal trafo

Tek otel ve aynı trafoya bağlı diğer tüketiciler için [trafo parametrelerini ve düzeltilmiş örneği](parametreler.md#sanal-trafo-ve-örnek-denetimi) kullan. Eski klima örneği, temel COP ile oda cihazlarının toplam elektriksel kapasitesini aşar.

Trafo çıkışında P = otel dışı yük + toplam otel gücü. Sabit ortak güç faktöründe S = P/f. Böylece kVA, kW’tan türetilir ve bağımsız bilgi sağlamaz. Yüklenme oranı S/N’dir. Anma gücünden plan payını çıkar ve f ile çarparak aktif güç tavanını bul. [Mevcut desteği içeren açık hesabını](04-klima-kontrol-mekanizmasi.md) burada bu tavana uygula. Taban yükü tavanı aşıyorsa açığı kaydet.

[Dönüş alt deneyinde](06-kontrollu-geri-donus.md) dinamik karar için mevcut komutlarla beklenen toplamdan dönecek grubun mevcut tahminini çıkar ve toparlanma tahminini ekle. Dönüş sonrası bu toplamı plan tavanıyla karşılaştır. Kararlaştırılmış dönüşleri tekrar sayma. Anma aşımının büyüklüğünü ve süresini izle. Kesinti, trafo sıcaklığı veya arıza sonucu çıkarma.
