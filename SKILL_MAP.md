# 2204-D · İklim değişikliği araştırma raporu

[Hızlı başlangıç](#kullanım) · [Resmî kural şablonu](rules/2204d-report-rules.example.json) · [Kaynaklar ve lisanslar](SOURCES.md) · [Güvenlik incelemesi](rules/2204d-inceleme.md)

Bu harita yalnız 2204-D rapor çalışmaları içindir. Eski proje belgelerindeki deneyleri bu rapora kendiliğinden aktarma. 2209-A, BİDEB ve dergi rehberlerinden yalnız yazım yöntemi al. Yarışma şartlarını ilgili yılın resmî 2204-D çağrısı ve rehberiyle doğrula.

```mermaid
flowchart TD
    A["Kural doğrulama"] --> B["Literatür ve atıf"]
    B --> C["Taslak yazım · IMRAD"]
    C --> D["Akademik Türkçe ve Humanizer"]
    D --> E["Grafik, şema ve istatistik"]
    E --> F["Hakem ve tutarlılık denetimi"]
    F --> G["ÜYZ beyanı"]
    G --> H["DOCX / PDF çıktı"]
    H -.-> I["İsteğe bağlı poster ve sunum"]
    classDef check fill:#e5f5ef,stroke:#16765d,color:#103d33
    classDef write fill:#eaf2ff,stroke:#39659c,color:#153255
    classDef export fill:#fff3d9,stroke:#ab7321,color:#613e0d
    class A,F,G check
    class B,C,D,E write
    class H,I export
```

## Kullanım

Başlangıç komutu — “2204-D için SKILL_MAP.md dosyasını oku. Görevime uygun becerileri seç. Yalnız verdiğim taslak ve kaynaklarla çalış.”

Claude için beceri adına tıkla. Codex ve diğer ajanlar aynı adı `.agents/skills/<ad>/SKILL.md` altında açabilir. Birden fazla beceri seçildiğinde önceki çıktıyı sonraki aşamada denetle. Aşağıdaki örnekleri görev metni olarak kullan. Katalogdaki her görev cümlesi de tek başına kısa komuttur.

| Sıra | Beceri | Örnek istek |
|---|---|---|
| 01 | alterlab-tubitak-bideb | Resmî rehberi kural şablonuyla karşılaştır ve açık alanları göster. |
| 02 | literature-review → alterlab-citation-verifier | Literatürü gruplandır ve her iddianın dayanağını göster. |
| 03 | scientific-writing-kdense → scientific-writing-nature | IMRAD taslağı çıkar ve tartışmayı kanıtlarla sınırla. |
| 04 | academic-turkish → humanizer | Anlamı ve atıfları koruyarak Türkçeyi sadeleştir. |
| 05 | statistical-analysis → scientific-visualization | Paydaları kontrol et ve uygun grafiği tarif et. |
| 06 | peer-review → consistency-hunt | En önemli tutarsızlıkları kaynak satırlarıyla göster. |
| 07 | ai-research-compliance | Gerçek kullanım kaydından ÜYZ beyanı hazırla. |
| 08 | docx → pdf | Biçimi kontrol et ve çıktıdaki taşmaları listele. |
| 09 | latex-posters veya scientific-slides | Onaylı rapordan poster ya da jüri sunumu planla. |



## 1 · Türkçe, etik ve ÜYZ

| Beceri | Rapor bölümü | Görev | Kaynak |
|---|---|---|---|
| [academic-turkish](.claude/skills/academic-turkish/SKILL.md) | Tartışma/Sonuç | Türkçe terimleri tutarlı kullan, kesinlik düzeyini koru. | [UzimeStudio](https://github.com/UzimeStudio/tubitak-2209a-kit/tree/057caa564e86ff3a1d62b0384acd71f20d184ea1/.claude/skills/academic-turkish) |
| [final-report](.claude/skills/final-report/SKILL.md) | Tüm rapor | Amaç, yöntem ve sonuçların izini bölüm bölüm sür. | [UzimeStudio](https://github.com/UzimeStudio/tubitak-2209a-kit/tree/057caa564e86ff3a1d62b0384acd71f20d184ea1/.claude/skills/final-report) |
| [proposal-writing](.claude/skills/proposal-writing/SKILL.md) | Giriş | Soruyu, gerekçeyi ve ölçülebilir amacı netleştir. | [UzimeStudio](https://github.com/UzimeStudio/tubitak-2209a-kit/tree/057caa564e86ff3a1d62b0384acd71f20d184ea1/.claude/skills/proposal-writing) |
| [draft-revision](.claude/skills/draft-revision/SKILL.md) | Tüm rapor | Taslağı önce yapı sonra cümle düzeyinde gözden geçir. | [UzimeStudio](https://github.com/UzimeStudio/tubitak-2209a-kit/tree/057caa564e86ff3a1d62b0384acd71f20d184ea1/.claude/skills/draft-revision) |
| [ai-research-compliance](.claude/skills/ai-research-compliance/SKILL.md) | ÜYZ Beyanı | Gerçek araç kullanımını ve insan denetimini kaydet. | [UzimeStudio](https://github.com/UzimeStudio/tubitak-2209a-kit/tree/057caa564e86ff3a1d62b0384acd71f20d184ea1/.claude/skills/ai-research-compliance) |
| [alterlab-tubitak-bideb](.claude/skills/alterlab-tubitak-bideb/SKILL.md) | ÜYZ Beyanı | ÜYZ rehberi atıflarını güncel yarışma belgeleriyle karşılaştır. | [AlterLab-IEU](https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/tree/ef837de0630953922228d16e20f41ca160a8c187/skills/turkish-academia/alterlab-tubitak-bideb) |
| [alterlab-tr-research-ethics](.claude/skills/alterlab-tr-research-ethics/SKILL.md) | Yöntem | Araştırma etiği ve gerekli izinlerin metindeki karşılığını denetle. | [AlterLab-IEU](https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/tree/ef837de0630953922228d16e20f41ca160a8c187/skills/turkish-academia/alterlab-tr-research-ethics) |
| [alterlab-kvkk-dmp](.claude/skills/alterlab-kvkk-dmp/SKILL.md) | Yöntem | Veri kökeni ve anonimlik açıklamalarını denetle. | [AlterLab-IEU](https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/tree/ef837de0630953922228d16e20f41ca160a8c187/skills/turkish-academia/alterlab-kvkk-dmp) |

## 2 · Bilimsel taslak · IMRAD

| Beceri | Rapor bölümü | Görev | Kaynak |
|---|---|---|---|
| [scientific-writing-kdense](.claude/skills/scientific-writing-kdense/SKILL.md) | Özet, Giriş | Araştırma sorusundan hareketle IMRAD iskeleti çıkar. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/scientific-writing) |
| [scientific-writing-nature](.claude/skills/scientific-writing-nature/SKILL.md) | Tartışma/Sonuç | Ana iddiayı kanıtlar ve sınırlılıklarla ilişkilendir. | [Boom5426](https://github.com/Boom5426/Nature-Paper-Skills/tree/59e5050bf8eb6158740959ed3073e71298d8eaba/skills/core/scientific-writing) |
| [scientific-writing-prose](.claude/skills/scientific-writing-prose/SKILL.md) | Tüm rapor | Taslağı anlamı koruyan akıcı paragraflara dönüştür. | [kist-aix](https://github.com/kist-aix/scientific-agent-skills/tree/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/scientific-writing) |
| [academic-paper](.claude/skills/academic-paper/SKILL.md) | Giriş, Yöntem | Bölüm amaçlarını ve aralarındaki geçişleri düzenle. | [Imbad0202](https://github.com/Imbad0202/academic-research-skills/tree/48e8cea942ecc16f236aff261e5f7b118f1b88c9/academic-paper) |
| [Research-Paper-Writing-Skills](.claude/skills/Research-Paper-Writing-Skills/SKILL.md) | Tüm rapor | Araştırma anlatısının sırasını ve eksik halkalarını incele. | [Master-cai](https://github.com/Master-cai/Research-Paper-Writing-Skills/tree/77e7c2c1ba06f7d71844873147665437a03aac1b/research-paper-writing) |
| [hypothesis-generation](.claude/skills/hypothesis-generation/SKILL.md) | Giriş | Kayıtlı hipotezin ölçüt ve karşılaştırma koluyla uyumunu denetle. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/hypothesis-generation) |
| [venue-templates](.claude/skills/venue-templates/SKILL.md) | DOCX/PDF | Şablon öğelerini doğrulanmış kurallarla karşılaştır. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/venue-templates) |

## 3 · Literatür ve atıf

| Beceri | Rapor bölümü | Görev | Kaynak |
|---|---|---|---|
| [literature-review](.claude/skills/literature-review/SKILL.md) | Giriş | Kaynakları araştırma sorusu ve yöntemlerine göre grupla. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/literature-review) |
| [research-lookup](.claude/skills/research-lookup/SKILL.md) | Giriş | Eksik kanıt için aranacak yayınları ve arama terimlerini belirle. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/research-lookup) |
| [citation-management](.claude/skills/citation-management/SKILL.md) | Kaynakça | Metin içi atıfları bibliyografik kayıtlarla eşleştir. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/citation-management) |
| [alterlab-citation-verifier](.claude/skills/alterlab-citation-verifier/SKILL.md) | Kaynakça | Atfın ilgili iddiayı gerçekten destekleyip desteklemediğini denetle. | [AlterLab-IEU](https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/tree/ef837de0630953922228d16e20f41ca160a8c187/skills/core/alterlab-citation-verifier) |
| [trdizin-skill](.claude/skills/trdizin-skill/SKILL.md) | Giriş | TR Dizin için Türkçe sorgu ve yayın eleme ölçütleri oluştur. | [saidsurucu](https://github.com/saidsurucu/trdizin-skill/tree/1320b0d6aa3e4fad20feeff5355e39bed9590e8d) |
| [dergipark-skill](.claude/skills/dergipark-skill/SKILL.md) | Giriş | DergiPark makalelerinin künye ve kapsamını incele. | [saidsurucu](https://github.com/saidsurucu/dergipark-skill/tree/48fff5b19220aebb8e9f19d678f2f0009511ce5f) |
| [alterlab-yok-tez](.claude/skills/alterlab-yok-tez/SKILL.md) | Giriş | Ulusal Tez Merkezi kaynaklarını araştırma sorusuyla eşleştir. | [AlterLab-IEU](https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/tree/ef837de0630953922228d16e20f41ca160a8c187/skills/turkish-academia/alterlab-yok-tez) |
| [bibtex-literature-review](.claude/skills/bibtex-literature-review/SKILL.md) | Kaynakça | BibTeX kayıtlarını temalara ayır ve yinelenen kayıtları bul. | [stephenlzc](https://github.com/stephenlzc/bibtex-literature-review/tree/cdc80ba36dc46ab8ebf76f2c1d83fb989a318376) |
| [research-with-citations](.claude/skills/research-with-citations/SKILL.md) | Giriş, Kaynakça | Her araştırma iddiasını bir kaynak ve kanıt pasajına bağla. | [ljchg12-hue](https://github.com/ljchg12-hue/dotfiles/tree/aa5001cbf018bedcfc28fc67a2f119df062f838b/skills/research-with-citations) |

## 4 · Akademik dil

| Beceri | Rapor bölümü | Görev | Kaynak |
|---|---|---|---|
| [academic-humanizer](.claude/skills/academic-humanizer/SKILL.md) | Tartışma/Sonuç | Akademik metindeki belirsiz genellemeleri somutlaştır. | [AIScientists-Dev](https://github.com/AIScientists-Dev/academic-humanizer/tree/63e1582601e48ca227b47be447007ad321dd85e4) |
| [humanizer](.claude/skills/humanizer/SKILL.md) | Özet | Kalıp ifadeleri sadeleştir ve yazarın sesini koru. | [blader](https://github.com/blader/humanizer/tree/897c4c2d4ba6af94e842382c0a1df9fea419e121) |

## 5 · Hakem ve tutarlılık

| Beceri | Rapor bölümü | Görev | Kaynak |
|---|---|---|---|
| [peer-review](.claude/skills/peer-review/SKILL.md) | Tüm rapor | Hakem gözüyle yöntem ve bulgu eksiklerini önceliklendir. | [UMich-FATML](https://github.com/UMich-FATML/claude-scientific-skills/tree/4c84072e38c381581b8217a314211d24cc20a4d3/skills/peer-review) |
| [scientific-critical-thinking](.claude/skills/scientific-critical-thinking/SKILL.md) | Tartışma/Sonuç | Nedensellik iddialarını ve alternatif açıklamaları sorgula. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/scientific-critical-thinking) |
| [reviewer-simulation](.claude/skills/reviewer-simulation/SKILL.md) | Tüm rapor | Doğrulanmış değerlendirme ölçütleri üzerinden jüri soruları hazırla. | [UzimeStudio](https://github.com/UzimeStudio/tubitak-2209a-kit/tree/057caa564e86ff3a1d62b0384acd71f20d184ea1/.claude/skills/reviewer-simulation) |
| [consistency-hunt](.claude/skills/consistency-hunt/SKILL.md) | Tüm rapor | Başlık, tablo ve metin arasındaki sayı çelişkilerini bul. | [UzimeStudio](https://github.com/UzimeStudio/tubitak-2209a-kit/tree/057caa564e86ff3a1d62b0384acd71f20d184ea1/.claude/skills/consistency-hunt) |
| [report-consistency](.claude/skills/report-consistency/SKILL.md) | Tüm rapor | Amaç, hipotez, bulgu ve sonuçların uyumunu incele. | [UzimeStudio](https://github.com/UzimeStudio/tubitak-2209a-kit/tree/057caa564e86ff3a1d62b0384acd71f20d184ea1/.claude/skills/report-consistency) |
| [academic-audit](.claude/skills/academic-audit/SKILL.md) | Tüm rapor | Son akademik kontrolde eksikleri bölüm ve kanıtla listele. | [UzimeStudio](https://github.com/UzimeStudio/tubitak-2209a-kit/tree/057caa564e86ff3a1d62b0384acd71f20d184ea1/.claude/skills/academic-audit) |
| [claim-stress-test](.claude/skills/claim-stress-test/SKILL.md) | Tartışma/Sonuç | En güçlü iddiayı karşı örneklerle sına ve kapsamını daralt. | [AlterLab-IEU](https://github.com/AlterLab-IEU/AlterLab-Academic-Skills/blob/ef837de0630953922228d16e20f41ca160a8c187/skills/workflows/alterlab-research-workflows/references/claim-stress-test.md) |

## 6 · İstatistik ve görseller

| Beceri | Rapor bölümü | Görev | Kaynak |
|---|---|---|---|
| [statistical-analysis](.claude/skills/statistical-analysis/SKILL.md) | Bulgular | Örneklem birimini, eşleştirmeyi ve belirsizlik aralığını açıkla. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/statistical-analysis) |
| [scientific-visualization](.claude/skills/scientific-visualization/SKILL.md) | Bulgular | Bulguyu gösteren grafik türünü ve ölçekleri seç. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/scientific-visualization) |
| [matplotlib](.claude/skills/matplotlib/SKILL.md) | Bulgular | Grafik eksenlerini, birimleri ve baskı okunabilirliğini denetle. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/matplotlib) |
| [scientific-schematics](.claude/skills/scientific-schematics/SKILL.md) | Yöntem | Yöntemin bileşenlerini gösteren bilimsel şema tasarla. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/scientific-schematics) |
| [design-doc-mermaid](.claude/skills/design-doc-mermaid/SKILL.md) | Yöntem | Deney sırasını etiketli Mermaid akışına dönüştür. | [SpillwaveSolutions](https://github.com/SpillwaveSolutions/design-doc-mermaid/tree/c36d83503d2ba9c1e51638dc2d8a34758a377dea) |

## 7 · Belge ve dizgi

| Beceri | Rapor bölümü | Görev | Kaynak |
|---|---|---|---|
| [docx](.claude/skills/docx/SKILL.md) | DOCX/PDF | Word başlıklarını, tabloları ve sayfa düzenini yapılandır. | [anthropics](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/docx) |
| [pdf](.claude/skills/pdf/SKILL.md) | DOCX/PDF | PDF sayfalarında taşma, font ve görsel sorunlarını ara. | [anthropics](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/pdf) |
| [docx-engineering](.claude/skills/docx-engineering/SKILL.md) | DOCX/PDF | Word stillerinin ve numaralandırmanın tutarlılığını denetle. | [UzimeStudio](https://github.com/UzimeStudio/tubitak-2209a-kit/tree/057caa564e86ff3a1d62b0384acd71f20d184ea1/.claude/skills/docx-engineering) |
| [docx-toolkit](.claude/skills/docx-toolkit/SKILL.md) | DOCX/PDF | Word belgesinin içerik ve biçim yapısını denetle. | [borghei](https://github.com/borghei/Claude-Skills/tree/8af464db1719d78007b18bb60079f805ab857739/documents/docx-toolkit) |
| [latex-document-skill](.claude/skills/latex-document-skill/SKILL.md) | DOCX/PDF | LaTeX dizgisinde denklem, şekil ve kaynakça yerleşimini planla. | [ndpvt-web](https://github.com/ndpvt-web/latex-document-skill/tree/d7a7dec0d3d2e4fd642192b1168b23d9400ad72c) |

## 8 · Sergi ve jüri

| Beceri | Rapor bölümü | Görev | Kaynak |
|---|---|---|---|
| [latex-posters](.claude/skills/latex-posters/SKILL.md) | Poster | Onaylanan bulguları poster için kısalt. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/latex-posters) |
| [scientific-slides](.claude/skills/scientific-slides/SKILL.md) | Sunum | Raporun kanıt sırasından jüri sunumu taslağı oluştur. | [K-Dense-AI](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/scientific-slides) |
