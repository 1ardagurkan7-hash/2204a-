# Proje durumu

Aşama 1’in tek oda fizik motoru ve sayısal doğrulaması uygulandı. Python paketi 1R1C, hava ve güneş, PI ve inverter, günlük deney ve ölçümleri ayrı modüllerde tutuyor. [Çalıştırma](README.md#aşama-1--tek-oda) · [Deney kaydı](docs/tek-oda/README.md)

## Tek oda kararları

- **VARSAYIM** · Önceki gün 00.00’da 23 °C, sıfır PI integrali, sıfır kapasite ve durma kilidi dolmuş kapalı kompresörle dengeleme başlar. 24 saat sonra tüm durum üç kola aktarılır.
- **VARSAYIM** · Güneş 06.00–18.00, 60 dakikalık test başlangıcı 14.00, ısınma hedefi 24 °C. Hedefe komut içinde erişilmediyse süre boş kalır.
- **VARSAYIM** · Bağıl ısıl hatanın paydası, ayrı ayrı mutlak ısı akışlarının zamana göre toplamıdır. Sıfır alışverişte oran tanımsızdır.
- **VARSAYIM** · Termostat ve PI iki fizik çözünürlüğünde de dakikada bir çalışır. Dış koşullar aralık ortasında örneklenir. İntegral kapalıyken korunur. Açılışta asgari kapasite uygulanır, açıkken kapasite üstel yanıt verir ve kapanınca sıfırlanır.
- **VARSAYIM** · Dönüş fazlası, her komutun bitiminden sonraki 120 dakikanın pozitif güç farkıdır. Adım kıyasında hem bağımsız dengeleme hem ortak deney başlangıcı kullanılır.

[Parametreler](docs/parametreler.md#tek-oda-başlangıcı-ve-ölçüm-kararları) · [Model](docs/03-fiziksel-simulasyon-modeli.md) · [Ölçüm yöntemi](docs/07-veri-ve-model-dogrulama.md)

## Sıradaki iş ve açık kararlar

Kullanıcı başlattığında 10 odalı küçük otel için izin, konfor, iptal, süre ve dinlenme örneklerini tasarla. Ortak bitişin yalnız süre sınırını aşmadan o ana ulaşabilen odalara uygulanıp uygulanmayacağı açık. Puan ölçekleme sınırları, ilk seçimde geçen süre puanı, kesirli izinli oda sayısı ve sapmaların zaman dağılımı otel aşamasında ele alınacak. Arayüz, çok odalı koşu, adalet ve trafo bu commit kapsamı dışında. [Yol haritası](docs/09-gelistirme-yol-haritasi.md)

Beceri seçimi için [HARITA.md](HARITA.md) ve [AGENTS.md](AGENTS.md) kullanılır.
