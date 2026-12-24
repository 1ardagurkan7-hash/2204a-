# Fiziksel simülasyon modeli

## En küçük model

24 saat, bir dakika adım, bir oda, bir bağımsız inverter. İlk modelde iç hava ve odayla birlikte ısınıp soğuyan kütle tek bir etkin sıcaklıkta temsil edilir.

$$
T_{k+1}=T_k+\frac{\Delta t}{C}\left[\frac{T_{dış,k}-T_k}{R}+Q_{güneş,k}+Q_{iç,k}-Q_{duyulur,k}\right]
$$

| Değişken | Birim ve anlam |
| --- | --- |
| $T$ | °C, oda hava sıcaklığının yaklaşık değeri |
| $R$ | K/kW, dış ortama etkin ısıl direnç |
| $C$ | kWh/K, etkin ısıl kapasite |
| $\Delta t$ | Saat, bir dakikalık adım için 1/60 |
| $Q$ | kW ısıl güç, kazanç ve duyulur soğutma |

1R1C ilk prototip için yeterli bir başlangıç ve teşhis aracıdır. Tek $C$, hava ile yapı kütlesi arasındaki gecikmeyi ayrı yakalayamaz. Özellikle güneş, uzun kesinti veya geri dönüş testlerinde gözlenen gecikmeyi açıklayamıyorsa duvar/kütle sıcaklığına ikinci düğüm ekle. Adım küçültüldüğünde sonuçların anlamlı biçimde değişmediğini kontrol et. Güneş ve iç kazançları ayrı zaman serileri olarak sakla. Cephe, yalıtım, ısıl kütle ve komşu alan etkisini ölçülebilir veri veya senaryo aralığıyla temsil et.

## İnverter

Elektrik gücünü soğutma kapasitesinden ayır. Çalışırken basit ilişki $P_{elektrik} = Q_{toplam}/COP$; kapalıyken varsa bekleme gücü ayrı. Katalog COP toplam kapasite ve toplam cihaz gücünden türetilmişse fanı bir daha ekleme. $Q_{duyulur}$ oda sıcaklığı hesabına girer ve nem alma varsa $Q_{toplam}$ değerinden küçüktür. İlk kuru modelde bu ayrımın nasıl yaklaştırıldığını yaz.

- Oda ile ayar sıcaklığı farkından talep hesapla. İnverter bunu minimum ve maksimum kapasite arasında gecikmeli takip eder.
- Talep düşükken cihaz asgari kapasitesinin altına inemiyorsa termostat bandına göre çevrim yapabilir. Asgari çalışma/durma, yeniden başlama ve ayar tepki süresini cihaz verisiyle sınırla.
- Güç ve COP dış hava ve kısmi yüke göre değişebilir. Komutun ilk 15 dakikadaki etkisi komut anındaki çevrim evresine ve tepki süresine bağlıdır. Ayar komutundan sonra ilk pencere içinde güç yanıtı vermeyen bir cihaz senaryosu da dene. Nominal nokta dışında üretici tablosu yoksa birkaç senaryo eğrisi kullan ve bunları varsayım olarak etiketle. 1°C ayar farkından sabit kW düşüşü türetme.
- İlk sürümde kontrolcü yalnızca cihazın desteklediği sıcaklık hedefini yazar. Kompresör hızı, kapasite yüzdesi ve doğrudan yük emri cihaz modeli veya gerçek arayüz destekliyorsa sonraki çalışmada değerlendirilebilir.

Nem ölçülürse dolu oda konforuyla birlikte raporlanır. Nem ve ışınımı modellemeden kapsamlı termal konfor sonucuna varma. İlk deneyde **hava sıcaklığına dayanan konfor göstergesi** kullanılır. Sıcak-nemli koşulların sonucu değiştirip değiştirmediği ayrı duyarlılık çalışmasıdır.
