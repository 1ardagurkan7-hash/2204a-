# TÜBİTAK 2204-A · Otellerde klima yükü yönetimi

Yazın sıcak günlerde bir otelin klima yükü, dağıtım hattındaki yüksek taleple aynı saate denk gelebilir. Bu projede dolu ve müdahaleye izinli odalardaki klimaların sıcaklık ayarını kısa süreli değiştirerek otelin **15 dakikalık ortalama elektrik gücünü** azaltmayı araştırıyoruz. Misafir tercihlerini ve cihaz sınırlarını koruyarak müdahalenin aynı odalarda birikmesini önlemeyi hedefliyoruz. Enerji tüketimini (kWh) ikincil sonuç olarak ölçeceğiz.

## Araştırma soruları

1. Sabit dolulukta, mevcut otomasyonun izin verdiği sıcaklık ayarı değişiklikleri toplam otel gücünü konfor sınırları içinde ne kadar azaltabilir?
2. Aynı güç hedefine ve benzer hedef başarısına sahip yöntemlerde geçmiş müdahaleyi hesaba katmak, yükün en çok etkilenen misafirlerde birikmesini azaltır mı?
3. Normal ayarlara dönüşte hangi koşullarda ikincil pik oluşur? Eş zamanlı, sabit aralıklı ve trafo yüküne göre dinamik dönüşler bu piki nasıl etkiler?

Ön soğutma, erken veya geç varış ve oda hazırlığı ikinci aşamada ele alınacak. Gerçek otelde yeni cihaz eklemeden çalışabilme, mevcut otomasyonun yetkili sıcaklık okuma ve ayar yazma kabiliyetlerine bağlıdır.

## Sistem

Oda ve cihaz modelleri olası ayar değişikliklerinin sıcaklık, elektrik gücü ve geri dönüş üzerindeki etkisini tahmin eder. Kontrolcü uygun odaları seçer, konfor ve cihaz sınırlarını kontrol eder, birikmiş müdahale yükünü gözetir ve erişilemeyen hedefin açığını kaydeder. Sanal sayaç **klimaları ve klima dışı otel yükünü** birlikte toplar. Kıyas yöntemlerine aynı bilgi, cihaz sınırları ve olaylar verilir.

## Katkı ve kanıt sınırı

Önceki araştırmalarda otel klima yükü kontrolü, yükün adil paylaşımı ve kademeli geri dönüş çalışılmıştır. Bu projenin sınayacağı katkı, mevcut termostat komutlarıyla çalışan oda düzeyindeki kuralları tek otel senaryosunda birleştirmek ve adalet ile geri dönüşün etkisini kontrollü karşılaştırmalarla ayrı ölçmektir. Simülasyonun gösterebileceği etki otel düzeyindeki güç, konfor ve müdahale dağılımıdır. Kesinti etkisinin değerlendirilmesi için dağıtım hattına ait eşzamanlı yük, kapasite ve koruma bilgileri gerekir.

## Durum ve okuma sırası

**Aşama araştırma ve planlama.** Simülasyon kodu, deney sonucu ve saha pilotu henüz yok. Önceki devir notunda bir HTML jüri prototipi tarif ediliyor. Kaynak dosyası bu depoda bulunmadığı için işleyişi burada doğrulanmadı.

1. [Proje durumu ve ilk oturum](PROJECT_STATE.md)
2. [Kapsam](docs/01-proje-kapsami.md) · [Literatür](docs/02-literatur-ve-ozgunluk.md) · [Kaynakça](docs/12-kaynakca.md)
3. [Fiziksel model](docs/03-fiziksel-simulasyon-modeli.md) · [Kontrol](docs/04-klima-kontrol-mekanizmasi.md) · [Adalet](docs/05-konfor-ve-adalet-algoritmasi.md) · [Geri dönüş](docs/06-kontrollu-geri-donus.md)
4. [Veri ve doğrulama](docs/07-veri-ve-model-dogrulama.md) · [Deney](docs/08-deney-tasarimi-ve-metrikler.md) · [Yol haritası](docs/09-gelistirme-yol-haritasi.md)
5. [Jüri paneli](docs/10-juri-paneli.md) · [Sınırlılıklar](docs/11-riskler-ve-sinirliliklar.md) · [Ajan devir talimatları](AGENTS.md)

## Yaz yükü ve dağıtım trafosu

Çıkış noktası turistik bölgelerde yazın oluşan eşzamanlı talebin aşırı yüklenme ve kesinti riskine katkısıdır. 100 odalı otel deneyi sonrasında tek otelin bağlı olduğu sanal trafoda, diğer tüketicilerin yükü arttıkça gereken kW desteğini hesaplayacağız. Araştırma sorusu, dinamik desteğin anma gücü üzerindeki yükün büyüklüğünü ve süresini ne kadar azaltabildiğidir. [Trafo hesabı, örnek olay ve sahada erişim](docs/13-trafo-ve-sebeke-modeli.md)
