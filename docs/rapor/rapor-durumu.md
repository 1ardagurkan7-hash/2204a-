# TÜBİTAK 2204-A rapor durumu

## Ana belge

[proje.docx](../../proje.docx), **29 Aralık 2026** tarihli Yöntem V3 revizyonudur. Taban `18c49d5` idi. Yöntem; denklem açıklamaları, parametre gerekçeleri, D puanının temsili sayısal örneği, karar akışı ve sanal trafo şekliyle güncellendi. Metin içi atıflar ve Kaynaklar eklendi. ÜYZ beyanı bu oturumun kullanımını kaydeder. Öğrenci ve danışman doğrulaması henüz yoktur. PDF önizlemesinde belge 11 A4 sayfadır. Yöntem, 6–7 sayfalık hedefin üzerine çıkmıştır; denklem, örnek, dört şekil ve kaynakça bilimsel açıklık için korunmuştur. Önceki V2 notları aşağıdadır.

## V3 denetim özeti

- Denklemler Word denklemi olarak durur. Her ana denklemden sonra ne hesaplandığı, değişkenlerin anlamı ve sonucun nerede kullanıldığı yazıldı.
- D örneği `rank` kuralıyla yeniden hesaplandı ve temsili hesap olarak etiketlendi.
- Şekil kaynakları [sekiller](sekiller/) altındadır. Şekil 4 sanal trafo toplamını gösterir.
- CSV sayıları yeniden sayıldı: 2A 20, 2B 60, 2C 360, ölçek 900 satır (90 geliştirme + 810 test), kalibrasyon 25, sabit trafo 1.440 satır, F geliştirme 900, F ayrılmış küme 1.800.
- Bu oturumda yeni deney çalıştırılmadı. Bulgular yazılmadı.

## Önceki V2 kaydı

[proje.docx](../../proje.docx), **29 Aralık 2026** tarihli Yöntem revizyonudur. Güncel çalışma tabanı `5265e46`, ilk taslak `f4dfb9c` ve uygulanan yönerge [yontem-revizyonu.md](yontem-revizyonu.md) dosyasındadır. Teknik izler [kaynak notlarında](kaynak-notlari.md) kayıtlıdır. Yöntem başlığı ile Proje İş-Zaman Çizelgesi arasındaki belge içeriği güncellendi. Diğer alanlar, resmî bölüm sırası ve sayfa numarası düzeni korundu.

PDF önizlemesinde Yöntem 1–7. sayfalara yayılır ve belge toplam 7 A4 sayfadır. İlk ve son sayfada diğer resmî başlıklar da bulunur. Belge üç düzenlenebilir Word tablosu, on yerel Word denklemi ve üç numaralı şema içerir. Şema kaynakları [sekiller](sekiller/) dizinindedir. Gövde Times New Roman 12 punto, tek satır, iki yana yaslı ve her yönde 2,5 cm kenar boşlukludur. Yazılı şablon kuralı, şablon dosyasındaki daha dar üst/alt kenar ayarlarından öncelikli tutuldu. Önizlemede LibreOffice mevcut Liberation Serif yazı tipini kullandı. Microsoft Word’de son sayfalama başvuru dosyası hazırlanırken kontrol edilmelidir.

## Kullanılan beceriler ve denetimler

| Beceri | Uygulama |
|---|---|
| `scientific-writing`, `academic-turkish` | Gerçekleşen yöntemlerin teknik kayıtlarla eşleştirilmesi, Türkçe terim ve kesinlik düzeyi, bölüm ve tablo düzeni. |
| `scientific-critical-thinking`, `peer-review` | Eşleştirme, bağımsız örneklem birimi, kör veri sınırları, ölçütler ve kapsam için ekip içi taslak denetimi. |
| `dimensional-analysis` referansı | Boyut cebiri ve depo birim sözlüğüyle kW, kWh, kVA, K ve dakika/saat dönüşümlerinin denetimi. Kaynak kodunu değiştiren tam akış çalışma kapsamı dışındaydı. |
| `ai-research-compliance` | Güncel çağrı, şablon, ÜYZ ve TYBS belgeleriyle kullanım kaydı ve başvuru beyanı kontrolü. |
| `scientific-schematics` | Türkçe, anlamı renge bağlı olmayan üç vektör şema ve baskı ölçeğinde görsel denetim. |
| `docx`, `pdf`, `verification-before-completion` | Mevcut Word belgesinde Yöntem revizyonu, OOXML şema doğrulaması, PDF önizlemesi ve teslim dosyaları denetimi. |
| `cloud-environment-runtime` | Doğru dalın alınması, çalışma alanı ve yerel dosya teslimi. |

Yazım ve yöntem denetiminde kullanılan K-Dense becerilerinin araç kaynağı Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026), *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. [arXiv kaydı](https://arxiv.org/abs/2609.00065)

- **Bilimsel kontrol.** Teknik kod okunarak 1R1C enerji dengesi, cihaz zaman sabiti, pencere hesabı ve trafo kayıp fonksiyonu birim düzeyinde denetlendi. Tek oda ile 2B/2C, ölçek ve trafo kayıtları CSV anahtarlarıyla karşılaştırıldı. 2C deney sürümünde D-adaletin 5/7 ve 2/7 ağırlıkları ile B-rastgele `spawn_key=(7, rate_pct)` doğrulandı. Belgeyle ayrışan önceki açıklamalar kaynak notlarında kayıtlıdır.
- **Jüri ölçütleriyle ikinci okuma.** Değerlendirme formunun yöntem–amaç uyumu ve ayrıntılı anlatım ölçütleri uygulandı. Isı kazançlarının yönü, karar sonrası kalan dakika paydası, ölçütlerin işaretleri, körlüğün yalnız ayrılmış tohumlar anlamına gelmesi ve kabul ölçüsünün paydası özellikle kontrol edildi. Revizyon bu oturumda simülasyon çalıştırmadan, kod veya veri değiştirmeden yapıldı. [TÜBİTAK ön değerlendirme formu](https://tubitak.gov.tr/sites/default/files/2025-11/on_degerlendirme_kriterleri_2025_web.pdf)
- **Biçim kontrolü.** Yöntem dışındaki belge içeriği önceki dosyayla XML düzeyinde karşılaştırıldı. Resmî şablon başlık sırası ve yazım ölçüleri incelendi. OOXML şema denetimi geçti. Yedi sayfa ayrı ayrı incelendi. Şema okları, saatler, tablo satırları, denklem parantezleri ve Türkçe karakterler okunabilirlik açısından kontrol edildi.

## Üretken yapay zekâ kullanım kaydı

29 Aralık 2026’daki V3 turunda Grok 4.7; Yöntem bölümünün bilimsel denetimi, Türkçe düzenlemesi, Word denklem ve tabloları, şekillerin teknik kayıtlara göre çizimi, kaynak künyelerinin kontrolü ve PDF önizlemesi için kullanıldı. Simülasyon, CSV ve parametreler değiştirilmedi. Öğrenci ve danışman doğrulaması bekleniyor.

29 Aralık 2026’da OpenAI Codex (GPT-6 tabanlı, kesin hizmet sürümü kaydedilmedi) GitHub teknik kayıtlarını incelemek, Yöntem bölümünün Türkçe ilk taslağını üretmek, tablo ve denklemleri Word’e aktarmak, kaynak izlerini hazırlamak ve belgeyi denetlemek için kullanıldı. Bu oturumda simülasyon, bilimsel algoritma ve deney CSV’leri değiştirilmedi. Öğrenci ve danışmanın içerik doğrulaması ve özgün son yazımı bekliyor. Geçmiş oturumların ÜYZ kullanımı bu kayıtta doğrulanmadı.

Aynı tarihteki revizyonda Codex, yöntem metnini bilimsel olarak denetlemek ve düzenlemek, yeni Word denklemleri eklemek, üç şemayı teknik kayıtlara dayanarak SVG olarak çizmek ve yerel PDF önizlemesini kontrol etmek için kullanıldı. Şema desteği Yöntem metninde de belirtildi. Şemaların etiket ve bağlantıları kod üzerinden elden denetlendi. Öğrenci ve danışmanın bilimsel içerik doğrulaması ve özgün nihai yazımı henüz kayda geçmedi.

TÜBİTAK rehberine göre bu kullanım beyana tabidir. Nihai ekip beyanında araç, sürüm bilgisi, tarih, amaç, Yöntem bölümündeki kapsam ve fiilen yapılan insan müdahaleleri belirtilmelidir. Başvuru kılavuzu TYBS sayfasındaki beyanı, resmî Word şablonu ise rapor içindeki beyan başlığını gösterir. [ÜYZ rehberi §§1.1.2–1.3.2](https://tubitak.gov.tr/sites/default/files/2026-01/UYZ_Rehberi_v04_TR.pdf) · [TYBS kılavuzu §2.3](https://tubitak.gov.tr/sites/default/files/2026-09/tybs_basvuru_kilavuzu_2026-2027.pdf)

## Açık araştırma soruları ve onaylar

- Sıcak dış hava sapmasında geri dönüş yükü nasıl değişiyor ve müdahale görevi daha çok odaya daha dengeli yayılabilir mi? Dinamik dönüş alt deneyi, B/C kolları ve %60/%90 doluluk matrisi mevcut sonuçların parçası değildir.
- Oda ve klima parametreleri için saha kalibrasyonu ve gerçek Antalya TMYx verisi henüz yoktur. 101–110 ve 201–220 tohumları görülmüş kümelerdir. Sonraki bir kontrol kuralına kör sınama yapılacaksa yeni bir küme gerekecektir.
- Öğrenci ekibi, başta 2C’nin D-adalet ağırlıkları ve B-rastgele tohum anahtarı olmak üzere uygulama ayrıntılarını ve özgün araştırma katkısını onaylamalıdır. Deneyler için tam paket sürümleri ve önceki ÜYZ kayıtları varsa ekipçe doğrulanmalıdır. Proje ana alanı ve tematik alan başvuru öncesinde ekipçe doldurulacaktır.
- [Hipotez kaydı](../02-literatur-ve-ozgunluk.md) esas alınır. H2 kol C çalıştırılmadığı için yazıldığı biçimiyle tam sınanmadı. H3 için 2C karşılaştırması Bulgular ve Tartışma’da kayıtlı yönüyle raporlanacak.

## Sıradaki oturum

Aynı Word belgesinde **Bulgular** bölümünü oluştur. Tek oda, 2A/2B, 2C, ölçek doğrulaması, sabit trafo ve F/F0 kayıtlarını kendi senaryo ve tohum paydalarıyla yaz. Dönüş ek pikiyle günlük 15 dk tepeyi, otel gücüyle trafo yükünü, olay azaltımıyla günlük enerjiyi ayrı ölçüler olarak aktar. [Rapor brifingi](../../RAPOR_BRIFING.md)
