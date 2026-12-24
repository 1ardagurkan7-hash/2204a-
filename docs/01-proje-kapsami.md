# Kapsam

[Otel deneyi](08-deney-tasarimi-ve-metrikler.md) aynı koşullarda güç, müdahale dağılımı ve geri dönüşü inceler. [Trafo](13-trafo-ve-sebeke-modeli.md) ikinci aşamadır.

## Sentetik otel

[Oda ve otel girdileri](parametreler.md) temelinde her odanın R ve C değerlerini belirtilen aralıklarda düzgün dağılımdan çek. Tercih sıcaklığını da düzgün dağılımdan seç. Doluluğu gün boyunca sabit tut. İzin oranını dolu odalara uygula. Boş oda kliması kapalıdır. Otel gücü, oda klimalarının elektrik çekişleri toplamı ile gürültülü klima dışı yükün toplamıdır.

Olay takvimi, bildirim ve kontrol aralıkları [otel tablosunda](parametreler.md#otel-ve-kontrol). Bildirim, olaydan önce müdahale başlatmaz. Gerçek hava sapması ile klima dışı yük gürültüsü yalnız gerçekleşen senaryoya aittir.
