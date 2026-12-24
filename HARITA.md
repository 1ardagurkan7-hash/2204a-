# Otel klima yükü yönetimi • Codex görev haritası

## Seçim kuralı

1. Kullanıcının istediği ana çıktıyı belirle. Kullanıcı bir skill seçmişse ona öncelik ver. Aksi hâlde aşağıdan en özel eşleşmeyi seç.
2. Görev başına tek skill kullan. Yalnızca `skills/<skill-adı>/SKILL.md` dosyasını ve iş için gerekli referanslarını oku. Örneğin test yazarken `skills/python-testing-patterns/SKILL.md` aç.
3. Yol bulunamazsa yalnızca seçilen adla biten `**/<skill-adı>/SKILL.md` yollarına bak. Eşleşme yoksa veya skill gerekmiyorsa proje belgeleriyle ilerle. Otomatik paket kurma.
4. Birden fazla satır uyuyorsa istenen teslimatı esas al. Örneğin paneldeki güç hesabı hatalıysa hata ayıklamayı, grafik taşmışsa arayüzü seç. Kullanıcı ayrıca istemedikçe alt ajan başlatma.
5. Bilimsel tanımlar, eşikler ve geçiş ölçütleri için depodaki güncel teknik belgeleri kullan. Yalnızca istenen aşamada çalış. “Sonra” başlıklarını ilgili görev açıkça istendiğinde kullan.

## 1. Arayüz ve kullanıcı deneyimi

- Jüri panelinin ilk görünümünü ve bilgi sırasını tasarla → `frontend-design`
- Streamlit ekranını, kontrolleri ve oturum durumunu geliştir → `developing-with-streamlit`
- Birden fazla tasarım yaklaşımını karşılaştır → `ui-ux-pro-max`
- Mevcut arayüzü sadeleştir, hizala veya görsel olarak eleştir → `impeccable`

## 2. Metin ve görsel sadelik

- README, düğme, uyarı veya grafik açıklamasını sadeleştir → `writing-guidelines`
- İngilizce özette tekrarlanan kalıpları düzelt → `humanizer`
- Gereksiz hareketleri ayıkla → `remove-animations`

## 3. Tasarım sistemi ve erişilebilirlik

- Panelin renk, tipografi ve boşluk kurallarını kaydet → `design-md`
- Rapor, slayt ve poster için ortak tema seç → `theme-factory`
- Kontrastı, klavye erişimini ve dokunma alanlarını denetle → `web-design-guidelines`

## 4. Grafik ve şema

- Normal ve müdahaleli koşuları ortak eksenlerde bilimsel olarak karşılaştır → `scientific-visualization`
- Sabit sıcaklık ve güç grafiğinin eksenlerini veya baskı çıktısını düzenle → `matplotlib`
- Yöntemlerin dağılımını, kutu grafiğini veya ısı haritasını çiz → `seaborn`
- Belgeye kontrol akışı veya zaman çizelgesi ekle → `markdown-mermaid-writing`
- Özel etkileşimli web grafiği geliştir → `d3-visualization`

## 5. Sonra • Üç boyutlu otel

- Sahne ve kamera kur → `threejs-fundamentals`
- Katları ve odaları modelle → `threejs-geometry`
- Odaya dokununca sıcaklık ve müdahale geçmişini göster → `threejs-interaction`
- Çok sayıda odanın çizimini hızlandır → `threejs-performance`

## 6. Sonra • Animasyon

- Basit geçiş oluştur → `gsap-core`
- Müdahale ve geri dönüşü zaman ekseninde canlandır → `gsap-timeline`
- Hareket sırasında takılmayı incele → `gsap-performance`

## 7. Sonra • Video ve GIF

- Deney verileriyle tanıtım videosu tasarla → `remotion-best-practices`
- Videoyu dosyaya aktar → `remotion-render`
- Altyazı zamanlamasını düzenle → `remotion-captions`
- Kısa GIF oluştur → `slack-gif-creator`

## 8. Oda fiziği, klima ve trafo

- Belgelenmiş 1R1C veya PI modelini Python modülüne dönüştür → `python-design-patterns`
- Isı dengesi, zaman adımı, kW–kWh veya trafo kVA hesabında birimleri denetle → `dimensional-analysis`
- Sabit koşullarda oda sıcaklığının analitik çözümünü türet → `sympy`
- Ayrık olaylarla izin, iptal ve dinlenme sırasını modelle → `simpy`
- Sonra, güç ve konfor arasındaki ödünleşimi çok amaçlı optimizasyonla incele → `pymoo`

## 9. Deney ve istatistik

- Araştırma hipotezini ölçülebilir hâle getir → `hypothesis-generation`
- Eşleştirilmiş kolları, blok bootstrap yöntemini veya P90–P10 farkını analiz et → `statistical-analysis`
- Regresyon veya karma etkili model kur → `statsmodels`
- Veri sızıntısını, karşılaştırma adaletini ve iddiaların dayanağını sorgula → `scientific-critical-thinking`
- Sonra, makine öğrenmesiyle karşılaştırma yap → `scikit-learn`
- Sonra, pekiştirmeli öğrenme deneyi kur → `stable-baselines3`

## 10. Veri ve tekrarlanabilirlik

- Deney kayıtlarında eksik değer, aykırı sonuç ve eksik koşu ara → `exploratory-data-analysis`
- Senaryo parametrelerini ve rastgele tohumları yönet → `python-configuration`
- Büyük zaman serilerini grupla ve pencere ortalaması hesapla → `polars`
- Belleğe sığmayan veriyi parçalar hâlinde işle → `dask`
- Excel sonuç tablosu ve formülleri hazırla → `xlsx`

## 11. Planlama ve mimari

- Onaylanan aşamayı küçük geliştirme adımlarına böl → `writing-plans`
- Uzun çalışmanın ilerlemesini dosyalarda takip et → `planning-with-files`
- Python klasör yapısını ve modül sınırlarını belirle → `python-project-structure`
- Simülasyon motoru ile panel arasındaki veri biçimini tanımla → `api-and-interface-design`

## 12. Test ve hata ayıklama

- Enerji dengesi, kompresör kilidi, konfor sınırı veya geri dönüş için pytest testi yaz → `python-testing-patterns`
- Önce başarısız testi yazarak özellik geliştir → `test-driven-development`
- Beklenmeyen güç eğrisi, PI sapması veya başarısız testin nedenini bul → `systematic-debugging`
- Aşama tesliminden önce kontrolleri çalıştırıp kanıtları incele → `verification-before-completion`

## 13. Kod kalitesi

- Kod değişikliğini doğruluk ve yan etkiler açısından incele → `code-review-excellence`
- İnceleme yorumlarının teknik geçerliliğini değerlendir → `receiving-code-review`
- Python isimlendirmesini ve okunabilirliğini düzenle → `python-code-style`
- Türleri ve veri sözleşmelerini kontrol et → `python-type-safety`
- Geçersiz girdiler ve sıfır payda için hata yönetimi kur → `python-error-handling`
- Python ortamı ve araç yapılandırmasını güncelle → `modern-python`

## 14. Performans ve tablet testleri

- Tablette dikey ve yatay görünümü, butonları ve indirmeyi tarayıcıda test et → `playwright-cli`
- Simülasyonda yavaş çalışan bölümleri ölç → `python-performance-optimization`
- Sonra, ölçülen darboğaz için GPU kullanımını değerlendir → `optimize-for-gpu`
- Sonra, React panelindeki gereksiz çizimleri azalt → `react-best-practices`

## 15. Git ve otomasyon

- Sonucu değiştiren eski commit’i araştır → `git-advanced-workflows`
- Ayrı çalışma dizininde bağımsız değişiklik hazırla → `using-git-worktrees`
- GitHub Actions ile otomatik test kur → `github-actions-templates`
- Python paketini dağıtıma hazırla → `python-packaging`

## 16. Literatür, rapor ve jüri

- Benzer araştırmaları tara → `literature-review`
- DOI ve kaynakça kayıtlarını kontrol et → `citation-management`
- Bilimsel yöntem veya bulgular bölümünü yaz → `scientific-writing`
- Raporu hakem gözüyle incele → `peer-review`
- Akademik sunumun anlatımını planla → `scientific-slides`
- Baskı için bilimsel poster hazırla → `latex-posters`
- PDF içeriğini çıkar veya birleştir → `pdf`
- Word dosyasını biçimlendir → `docx`
- PowerPoint dosyasını düzenle → `pptx`
