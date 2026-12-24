# Proje durumu

Aşama 1'in tek oda fizik motoru, sayısal doğrulaması ve bağımsız hakem eleştirileri sonrası bilimsel/teknik iyileştirmeleri tamamlandı (`170 passed` pytest). Henüz 10 odalı küçük otel aşamasına geçilmedi. [Çalıştırma](README.md#aşama-1--tek-oda) · [Deney kaydı](docs/tek-oda/README.md)

## Aşama 1 iyileştirme oturumu özeti (diğer ajanlar için devir notu)

Bağımsız değerlendirmedeki eleştiriler kod üzerinde sayısal olarak doğrulandı ve Aşama 1 sınırları içinde şu iyileştirmeler yapıldı:

- **Konfor korumalı erken sonlandırma (`run_guarded`):** 60 dk stres testinde termostat üst bandının (`+0,5 °C`) odayı `24,53–24,54 °C`'ye çıkarıp `37–38 dk` ihlal ürettiği doğrulandı. Stres testi korundu; `m = 0,3 °C` ve `m = 0,0 °C` erken kesme senaryoları eklendi (`docs/tek-oda/korumali.csv`). `m = 0,0 °C`'de komut sonrası atalet artışı (`+0,006–+0,009 °C`) `3–4 dk` ihlal üretirken `m = 0,3 °C` ihlali sıfırladı ve geri dönüş zirvesini yarıya yaklaştırdı.
- **Kompresör rejim analizi (`compressor_regimes`):** 15 dk `I` komutunda `+1 °C` artışın kompresörü `15/15 dk` tamamen kapattığı doğrulandı ve raporlandı; sürekli inverter kısılması küçük adımda (`Δu < b`) ayrıca test edildi.
- **Genişletilmiş enerji ve pik ölçütleri (`compare`):** Ertelenen kWh, dönüş 120 dk pozitif ek kWh, dönüş 120 dk net kWh, günlük ΔkWh, maks. sıcaklık sapması, komut sonrası artış ve konfor ihlali yan yana raporlandı (`docs/tek-oda/ozet.csv`).
- **Analitik doğrulama (`analytic_temperature`, `analytic_validation`):** Sabit koşullarda 1R1C kapalı çözümü SymPy ile doğrulandı; ileri Euler `60s` ve `10s` adımlarının `O(Δt)` yakınsaması (`oran = 6,00`, maks. hata `< 0,004 °C`) eklendi (`docs/tek-oda/analitik.csv`). Birim testi (`12 kW × 0,25 s = 3 kWh`), analitik doğrulama, sayısal tutarlılık ve saha doğrulaması [doğrulama belgesinde](docs/07-veri-ve-model-dogrulama.md) netçe ayrıldı.
- **Duyarlılık analizi (`sensitivity.py`):** `C`, `R`, `Kₚ`, `Tᵢ`, `COP`, `b` tek yönlü tarandı (`docs/tek-oda/duyarlilik.csv`, `duyarlilik.png`). En yüksek fiziksel duyarlılık `C`'de; ikincil pik büyüklüğünün ise güçlü biçimde PI ayarlarına (`Kₚ` 0,5→2,0 ile `2,5×`, `Tᵢ` 60→10 dk ile `+%78`) bağlı olduğu gösterildi.
- **Kaynakça, hipotezler ve trafo tutarlılığı:** [Kaynakça](docs/12-kaynakca.md) Crossref DOI'leri ve birincil parametre kaynaklarıyla (MHI SRK25ZS-S, Ahmed vd. 2017, Yurtseven vd. 2014, Lu 2012, Callaway 2009) güçlendirildi. [Araştırma soruları ve hipotezler](docs/02-literatur-ve-ozgunluk.md) netleştirildi. [Trafo parametrelerinde](docs/parametreler.md#sanal-trafo-ve-örnek-denetimi) oda başı güç `0,75 → 0,35 kW` olarak tek oda modeliyle uyumlu hale getirildi ve ulaşılabilir ana senaryo (`Bₜ = 400 kW`) ile fiziksel olarak ulaşılamayan stres senaryosu (`Bₜ = 420 kW`) ayrıldı.

## Kalan bilimsel sınırlar (Aşama 1 sonrası)

- Gerçek bir oda ölçümüyle (`R`, `C`, `COP`) saha kalibrasyonu yapılmadı.
- Sabit `COP = 3` ve bağımsız split klima modeli korundu; sıcaklığa bağlı dinamik COP ve merkezi chiller/fan-coil veya VRF sistemleri kapsam dışındadır ([sınırlılıklar](docs/11-riskler-ve-sinirliliklar.md)).
- `R`, `C`, `Kₚ`, `Tᵢ`, `τ`, `b`, `tₐç/tₖₐₚ` değerleri hâlâ **VARSAYIM** etiketlidir.

## Sıradaki iş ve açık kararlar

Kullanıcı başlattığında Aşama 2 olan 10 odalı küçük otel doğrulamasına geçilecek (izin, konfor, iptal, süre ve dinlenme örnekleri). Açık kararlar:
- Ortak bitişin yalnız süre sınırını aşmadan o ana ulaşabilen odalara uygulanıp uygulanmayacağı.
- Puan ölçekleme sınırları, ilk seçimde geçen süre puanı, kesirli izinli oda sayısı ve sapmaların zaman dağılımı.
- Çok odalı aşamada sentetik sinüs profiline ek olarak Antalya TMYx EPW saatlik gerçek hava verisinin eklenip eklenmeyeceği.

Arayüz, çok odalı koşu, adalet ve trafo simülasyonu bu commit kapsamı dışındadır. [Yol haritası](docs/09-gelistirme-yol-haritasi.md)

Beceri seçimi için [HARITA.md](HARITA.md) ve [AGENTS.md](AGENTS.md) kullanılır.
