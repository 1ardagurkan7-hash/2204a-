# Proje durumu

Aşama 1'in tek oda fizik motoru, sayısal doğrulaması ve bağımsız hakem eleştirileri sonrası bilimsel/teknik iyileştirmeleri tamamlandı (`170 passed` pytest). Aşama 2A’da 25 odalı normal otel simülasyonu ve sayısal kontroller tamamlandı (170 mevcut ve 21 yeni pytest testi geçti). [Otel deney kaydı](docs/kucuk-otel/README.md) · [Çalıştırma](README.md#aşama-1--tek-oda) · [Deney kaydı](docs/tek-oda/README.md)

## Aşama 1 iyileştirme oturumu özeti (diğer ajanlar için devir notu)

Bağımsız değerlendirmedeki eleştiriler kod üzerinde sayısal olarak doğrulandı ve Aşama 1 sınırları içinde şu iyileştirmeler yapıldı:

- **Konfor korumalı erken sonlandırma (`run_guarded`):** 60 dk stres testinde termostat üst bandının (`+0,5 °C`) odayı `24,53–24,54 °C`'ye çıkarıp `37–38 dk` ihlal ürettiği doğrulandı. Stres testi korundu; `m = 0,3 °C` ve `m = 0,0 °C` erken kesme senaryoları eklendi (`docs/tek-oda/korumali.csv`). `m = 0,0 °C`'de komut sonrası atalet artışı (`+0,006–+0,009 °C`) `3–4 dk` ihlal üretirken `m = 0,3 °C` ihlali sıfırladı ve geri dönüş zirvesini yarıya yaklaştırdı.
- **Kompresör rejim analizi (`compressor_regimes`):** 15 dk `I` komutunda `+1 °C` artışın kompresörü `15/15 dk` tamamen kapattığı doğrulandı ve raporlandı; sürekli inverter kısılması küçük adımda (`Δu < b`) ayrıca test edildi.
- **Genişletilmiş enerji ve pik ölçütleri (`compare`):** Ertelenen kWh, dönüş 120 dk pozitif ek kWh, dönüş 120 dk net kWh, günlük ΔkWh, maks. sıcaklık sapması, komut sonrası artış ve konfor ihlali yan yana raporlandı (`docs/tek-oda/ozet.csv`).
- **Analitik doğrulama (`analytic_temperature`, `analytic_validation`):** Sabit koşullarda 1R1C kapalı çözümü SymPy ile doğrulandı; ileri Euler `60s` ve `10s` adımlarının `O(Δt)` yakınsaması (`oran = 6,00`, maks. hata `< 0,004 °C`) eklendi (`docs/tek-oda/analitik.csv`). Birim testi (`12 kW × 0,25 saat = 3 kWh`), analitik doğrulama, sayısal tutarlılık ve saha doğrulaması [doğrulama belgesinde](docs/07-veri-ve-model-dogrulama.md) netçe ayrıldı.
- **Duyarlılık analizi (`sensitivity.py`):** `C`, `R`, `Kₚ`, `Tᵢ`, `COP`, `b` tek yönlü tarandı (`docs/tek-oda/duyarlilik.csv`, `duyarlilik.png`). En yüksek fiziksel duyarlılık `C`'de; ikincil pik büyüklüğünün ise güçlü biçimde PI ayarlarına (`Kₚ` 0,5→2,0 ile `2,5×`, `Tᵢ` 60→10 dk ile `+%78`) bağlı olduğu gösterildi.
- **Kaynakça, hipotezler ve trafo tutarlılığı:** [Kaynakça](docs/12-kaynakca.md) Crossref DOI'leri ve birincil parametre kaynaklarıyla (MHI SRK25ZS-S, Ahmed vd. 2017, Yurtseven vd. 2014, Lu 2012, Callaway 2009) güçlendirildi. [Araştırma soruları ve hipotezler](docs/02-literatur-ve-ozgunluk.md) netleştirildi. [Trafo parametrelerinde](docs/parametreler.md#sanal-trafo-ve-örnek-denetimi) oda başı güç `0,75 → 0,35 kW` olarak tek oda modeliyle uyumlu hale getirildi ve ulaşılabilir ana senaryo (`Bₜ = 400 kW`) ile fiziksel olarak ulaşılamayan stres senaryosu (`Bₜ = 420 kW`) ayrıldı.

## Kalan bilimsel sınırlar (Aşama 1 sonrası)

- Gerçek bir oda ölçümüyle (`R`, `C`, `COP`) saha kalibrasyonu yapılmadı.
- Sabit `COP = 3` ve bağımsız split klima modeli korundu; sıcaklığa bağlı dinamik COP ve merkezi chiller/fan-coil veya VRF sistemleri kapsam dışındadır ([sınırlılıklar](docs/11-riskler-ve-sinirliliklar.md)).
- `R`, `C`, `Kₚ`, `Tᵢ`, `τ`, `b`, `tₐç/tₖₐₚ` değerleri hâlâ **VARSAYIM** etiketlidir.

## Aşama 2A kararları

- Kullanıcı onayıyla geliştirme oteli 25 oda, %80 doluluk ve dolular için %100 izin olarak belirlendi. 24 saatlik dengeleme sonunda 24 saatlik müdahalesiz ölçüm yapıldı. İki sinüs profili ve on geliştirme tohumu kullanıldı.
- **VARSAYIM** · Klima dışı yük, 100 odalı örneğin 40 kW değerinden oda sayısıyla ölçeklenir. 25 odada taban 10 kW ve dakika başına tohumlu düzgün ±%5 sapma uygulanır. Aynı tohumla iki profil oda özelliklerini ve klima dışı gücü paylaşır. Hava profiline ayrı sapma eklenmez.
- **VARSAYIM** · Boş odada cihaz beslemesi kesik ve iç kazanç sıfırdır. Dolu odada bekleme tüketimi korunur. Başlangıç sıcaklığı dolu odada tercihe, boş odada tek oda temel ayarına eşittir. Cihazlar durma kilidi tamamlanmış ve PI integrali sıfır olarak başlar.
- **VARSAYIM** · Doluluk ve izin sayıları en yakın tam sayıya, yarım durumunda yukarıya yuvarlanır. Tohumlu odalar gün boyunca aynı statüdedir. Pencereler 00.00’dan başlayarak ardışık 15 dakikadır.

[Sayısal varsayımlar](docs/parametreler.md#aşama-2a-normal-küçük-otel) · [Geçiş kontrolleri](docs/07-veri-ve-model-dogrulama.md#aşama-2a-normal-otel-kontrolleri)

## Sıradaki iş ve açık kararlar

Kullanıcı başlattığında küçük otelin kontrol aşaması (2B) için izin, konfor, iptal, süre ve dinlenme örnekleri tasarlanacak. Açık kararlar:
- **Olay penceresi zamanlaması (2A bulgusuna göre karara bağlandı):** 25 odalı normal otelin 15 dk güç zirvesi tüm tohumlarda `12.15–13.45` arasında oluştuğundan otel müdahale olay penceresi `12.30–14.30` (bildirim `12.15`, 15 dk önce) olarak güncellendi. Ortak dönüş `tₒ = 14.30`; 3 gruplu kademeli dönüş `tₛ = 14.30, 14.35, 14.40` ve ilgili en erken başlangıçlar `tₑ = 14.15, 14.20, 14.25` olarak belirlendi (tek oda deneyi saatleri `14.00–14.15` değişmedi). [Zaman tablosu](docs/parametreler.md#otel-ve-kontrol)
- Ortak bitişin yalnız süre sınırını aşmadan o ana ulaşabilen odalara uygulanıp uygulanmayacağı.
- Puan ölçekleme sınırları, ilk seçimde geçen süre puanı, kesirli izinli oda sayısı ve sapmaların zaman dağılımı.
- Çok odalı aşamada sentetik sinüs profiline ek olarak Antalya TMYx EPW saatlik gerçek hava verisinin eklenip eklenmeyeceği.

[Yol haritası](docs/09-gelistirme-yol-haritasi.md)

Beceri seçimi için [HARITA.md](HARITA.md) ve [AGENTS.md](AGENTS.md) kullanılır.
