Her yeni oturumda tüm docs/ ve src/ dosyalarını baştan tarama; önce yalnızca PROJECT_STATE.md ve REPO_MAP.md oku.
Rapor, jüri metni veya sonuç özeti yazılacaksa ardından [RAPOR_BRIFING.md](RAPOR_BRIFING.md) dosyasını oku. Sayıyı brifingdeki kaynak CSV ile kontrol et.
Diğer belge ve kod dosyalarını yalnızca aktif görev doğrudan gerektiriyorsa aç.
`update-map.yml` iş akışı `main` dalına otomatik `REPO_MAP.md` güncellemesi gönderebileceğinden, commit/push öncesi `git pull --rebase` yap ve mümkünse `python3 scripts/update_map.py` çalıştırarak `REPO_MAP.md`'yi aynı commit'te güncel tut.

# Projeyi devralan ajan için çalışma talimatı

[Proje tanımını](README.md), [güncel durumu](PROJECT_STATE.md), [rapor brifingini](RAPOR_BRIFING.md) ve [yol haritasını](docs/09-gelistirme-yol-haritasi.md) oku. Deney kayıtları duruyor; aktif iş rapor yazımıdır. Çalışma sınırları `PROJECT_STATE.md`, `RAPOR_BRIFING.md` ve `docs/09-gelistirme-yol-haritasi.md` üzerinden takip edilir.

## Her yeni görevde beceri seçimi

1. İşe [HARITA.md](HARITA.md) dosyasını okuyarak başla. Kullanıcının istediği çıktıyı, proje aşamasını ve çalışma sınırlarını belirle. Kullanıcı belirli bir beceri istediyse onu seç. Diğer durumlarda haritadaki açıklamalardan ana işe en uygun beceriyi belirle.
2. Gerektiğinde birden fazla beceri seç. Her birinin ayrı bir işi olsun. Örneğin bir deneyin grafiğini üretmek ve sonuç yorumunu bilimsel olarak denetlemek iki ayrı beceri gerektirebilir. Aynı işi tarif eden birden çok beceri varsa en özel olan yeterlidir.
3. İşe başlamadan önce her seçilen beceri için `skills/<beceri-adı>/SKILL.md` dosyasının tamamını oku. Bu dosyanın görev için işaret ettiği Markdown belgelerini, örnekleri, şablonları, betikleri ve diğer gerekli kaynakları da incele. Göreli yolları becerinin kendi klasöründen çöz. Bir betiği çalıştırmadan önce ne yaptığını ve mevcut görev kapsamında olduğunu kontrol et.
4. Bir becerinin klasörü beklenen yerde yoksa depoda aynı adla ara. Ortamın sunduğu beceriler arasında da kontrol et. Uygun beceri bulunmazsa erişilebilir proje belgeleriyle ilerle. Eksik beceri işin yürütülmesini veya doğrulanmasını etkiliyorsa bunu belirt. Beceri seçimi kendi başına kurulum, alt ajan başlatma veya yeni iş kapsamı için yetki vermez.
5. Kullanıcıya seçtiğin becerileri ve hangi işte kullanacağını kısaca bildir. Görev değişirse seçimi yeniden değerlendir. Projenin güncel kararlarını ve kullanıcının bu görev için koyduğu sınırları koru.

Sayısal girdileri ve eşikleri yalnız [parametre tablosundan](docs/parametreler.md) al. Kaynaksız değerleri VARSAYIM olarak işaretle. Her kuralı kendi belgesinde güncelle ve diğer yerlerden bağlantı ver. Çelişki görürsen önce hesabını ve etkisini kullanıcıya bildir. Yanıt gelene kadar ilgili kararları koru.

Aşama geçişlerinde ilgili belgedeki doğrulama koşullarını izle. Çalıştırılmamış deneyler için sonuç veya tasarruf oranı yazma. Oturum sonunda değişiklikleri, açık soruları ve sıradaki işi proje durumuna kaydet. Yayın öncesi bağlantıları ve Git farkını kontrol et.
