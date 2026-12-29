# TÜBİTAK 2204-A rapor durumu

## Ana belge

[proje.docx](../../proje.docx), **29 Aralık 2026** Yöntem çalışma taslağıdır. Temel teknik sürüm `2a3e31f` ve kaynak eşleştirmesi [kaynak notlarında](kaynak-notlari.md) kayıtlıdır. Yalnızca Yöntem bölümü dolduruldu. Resmî başlık sırası, ana alan, tematik alan, proje adı, ÜYZ beyanı ve diğer bölüm başlıkları korundu. Resmî örnek metin ve örnek iş-zaman tablosu çalışma kopyasından çıkarıldı. Bulgular, hipotez değerlendirmesi ve kaynakça sonraki bölüm çalışmalarına bırakıldı.

Önizlemede altı A4 sayfa, üç düzenlenebilir tablo ve altı yerel Word denklemi vardır. Şekil eklenmedi. Parametreler, algoritmalar ve deney kolları için tablolar tercih edildi. Gövde Times New Roman 12 punto, tek satır ve iki yana yaslı olarak ayarlandı. Yazılı şablon kuralı uyarınca tüm kenarlar 2,5 cm’dir. Bulut önizlemesinde LibreOffice, Times New Roman yerine Liberation Serif kullandı. Nihai Word/PDF sayfalaması başvuruya hazırlanırken tekrar kontrol edilmelidir.

## Kullanılan beceriler ve denetimler

| Beceri | Uygulama |
|---|---|
| `scientific-writing`, `academic-turkish` | Gerçekleşen yöntemlerin teknik kayıtlarla eşleştirilmesi, Türkçe terim ve kesinlik düzeyi, bölüm ve tablo düzeni. |
| `scientific-critical-thinking`, `peer-review` | Eşleştirme, bağımsız örneklem birimi, kör veri sınırları, ölçütler ve kapsam için ekip içi taslak denetimi. |
| `dimensional-analysis` referansı | Boyut cebiri ve depo birim sözlüğüyle kW, kWh, kVA, K ve dakika/saat dönüşümlerinin denetimi. Kaynak kodunu değiştiren tam akış çalışma kapsamı dışındaydı. |
| `ai-research-compliance` | Güncel çağrı, şablon, ÜYZ ve TYBS belgeleriyle kullanım kaydı ve başvuru beyanı kontrolü. |
| `docx`, `verification-before-completion` | Şablondan düzenlenebilir Word üretimi, OOXML şema doğrulaması, PDF’ye dönüştürme ve teslim dosyaları kontrolü. |
| `cloud-environment-runtime` | Doğru dalın alınması, çalışma alanı ve yerel dosya teslimi. |

Yazım ve yöntem denetiminde kullanılan K-Dense becerilerinin araç kaynağı Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026), *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. [arXiv kaydı](https://arxiv.org/abs/2609.00065)

- **Bilimsel kontrol.** Tek oda koruma ve analitik kolları, 2A/2B/2C kayıtları, 810 ölçek karşılaştırmasının satır anahtarları, 120 sabit trafo değerlendirmesinin kırılımları ve F/F0’un 900/1.800 kol satırı mevcut CSV’lerden denetlendi. Fizik denklemleri, komut süreleri, eşikler, kör tohumların durumu ve istatistik birimleri kodla karşılaştırıldı. Deneyler bu oturumda yeniden çalıştırılmadı.
- **İçerik kontrolü.** Bulgular ve başarı iddiaları Yöntem metnine eklenmedi. Sentetik varsayımlar, sayısal doğrulama ve veri bağlamı belirtildi. Araştırma hipotezleri değiştirilmedi. Kodla belgeler arasındaki farklar kaynak notlarında listelendi.
- **Biçim kontrolü.** DOCX yeniden açıldı. OOXML şema denetimi geçti. Altı önizleme sayfası görsel olarak incelendi. Boş sayfa, bölünmüş tablo, kesilmiş denklem ve Türkçe karakter kaybı gözlenmedi. Öğrenci, danışman ve okul adı belgeye eklenmedi.

## Üretken yapay zekâ kullanım kaydı

29 Aralık 2026’da OpenAI Codex (GPT-6 tabanlı, kesin hizmet sürümü kaydedilmedi) GitHub teknik kayıtlarını incelemek, Yöntem bölümünün Türkçe ilk taslağını üretmek, tablo ve denklemleri Word’e aktarmak, kaynak izlerini hazırlamak ve belgeyi denetlemek için kullanıldı. Bu oturumda simülasyon, bilimsel algoritma ve deney CSV’leri değiştirilmedi. Öğrenci ve danışmanın içerik doğrulaması ve özgün son yazımı bekliyor. Geçmiş oturumların ÜYZ kullanımı bu kayıtta doğrulanmadı.

TÜBİTAK rehberine göre bu kullanım beyana tabidir. Nihai ekip beyanında araç, sürüm bilgisi, tarih, amaç, Yöntem bölümündeki kapsam ve fiilen yapılan insan müdahaleleri belirtilmelidir. Başvuru kılavuzu TYBS sayfasındaki beyanı, resmî Word şablonu ise rapor içindeki beyan başlığını gösterir. [ÜYZ rehberi §§1.1.2–1.3.2](https://tubitak.gov.tr/sites/default/files/2026-01/UYZ_Rehberi_v04_TR.pdf) · [TYBS kılavuzu §2.3](https://tubitak.gov.tr/sites/default/files/2026-09/tybs_basvuru_kilavuzu_2026-2027.pdf)

## Açık araştırma soruları ve onaylar

- Sıcak dış hava sapmasında geri dönüş yükü nasıl değişiyor ve müdahale görevi daha çok odaya daha dengeli yayılabilir mi? Dinamik dönüş alt deneyi, B/C kolları ve %60/%90 doluluk matrisi mevcut sonuçların parçası değildir.
- Oda ve klima parametreleri için saha kalibrasyonu ve gerçek Antalya TMYx verisi henüz yoktur. 101–110 ve 201–220 tohumları görülmüş kümelerdir. Sonraki bir kontrol kuralına kör sınama yapılacaksa yeni bir küme gerekecektir.
- Öğrenci ekibi, başta 2C’nin D-adalet ağırlıkları ve B-rastgele tohum anahtarı olmak üzere uygulama ayrıntılarını ve özgün araştırma katkısını onaylamalıdır. Deneyler için tam paket sürümleri ve önceki ÜYZ kayıtları varsa ekipçe doğrulanmalıdır. Proje ana alanı ve tematik alan başvuru öncesinde ekipçe doldurulacaktır.
- [Hipotez kaydı](../02-literatur-ve-ozgunluk.md) esas alınır. H2 kol C çalıştırılmadığı için yazıldığı biçimiyle tam sınanmadı. H3 için 2C karşılaştırması Bulgular ve Tartışma’da kayıtlı yönüyle raporlanacak.

## Sıradaki oturum

Aynı Word belgesinde **Bulgular** bölümünü oluştur. Tek oda, 2A/2B, 2C, ölçek doğrulaması, sabit trafo ve F/F0 kayıtlarını kendi senaryo ve tohum paydalarıyla yaz. Dönüş ek pikiyle günlük 15 dk tepeyi, otel gücüyle trafo yükünü, olay azaltımıyla günlük enerjiyi ayrı ölçüler olarak aktar. [Rapor brifingi](../../RAPOR_BRIFING.md)
