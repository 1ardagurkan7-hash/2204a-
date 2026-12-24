# Jüri paneli

Önceki devirde 100 sentetik oda ve 30 girişli bir çevrimdışı HTML prototipi tarif edildi. Depoda prototip dosyası bulunmadığı için panel davranışı ve sayıları doğrulanmadı. Yeni ilk aşama sabit doluluğa, dolu odalarda sıcaklık ayarına ve adalete odaklanır.

## İlk görünüm

| Jüri seçimi | Gösterilecek çıktı |
| --- | --- |
| Sıcak gün, doluluk, güç azaltma talebi | Hedef ve normal çalışma dahil 15 dakika kW çizgisi |
| Bir veya iki kıyas yöntemi | Hedef başarısı, konfor sapması ve oda yükü dağılımı |
| Oda örneği | Tercih, konfor bandı, gerçek sıcaklık, uygulanan ayar ve dönüş anı |
| Zor senaryo | Hedef açığı, nedenleri ve zorunlu geri dönüşler |

Ayar, sıcaklık ve güç aynı birimle sunulmayacak. Olay başlangıcı, bitişi ve toparlanma alanı grafikte işaretlenecek. Kaynak dosyanın senaryo kimliği, model sürümü ve sentetik/ölçüm etiketi görünür olacak. İlk sunum arşivlenmiş senaryolardan çalışabilir. Simülasyon çekirdeğini panel için tekrar yazmaya gerek yok. Varış seçimi ikinci aşamada eklenir.

Trafo deneyinde anma ve plan tavanı çizgilerini bir dakikalık kVA ile göster. Aşım süresi, gerekli ve karşılanan kW, konfor nedeniyle kalan açık ile ikinci zirveyi işaretle. Anma aşımını kesinti olarak etiketleme.
