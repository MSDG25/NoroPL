# NöroPL

**Tek bir RGB kamerayla sahnenin derinliğini tahmin etmek ve nesne sınırlarını belirginleştirmek.**

NöroPL, makinelerin ve insansız sistemlerin çevrelerindeki nesnelerin uzaklığını ve biçimini ek bir derinlik sensörü kullanmadan algılamasını hedefliyor. Canlı prototip, görüntüyü T3 Gemstone O1 üzerinde işler.

## Gemstone O1 üzerinde çalıştırma

[Kurulum kılavuzu](KURULUM.md) · [Canlı akışı başlatma](run.sh)

Bu depo kart uygulamasını ve çevrimdışı demoyu içerir. Kartta çalıştırmak için uyumlu TI EdgeAI sistem imajı ve ayrıca yetkili erişimle edinilen model paketi gerekir. Ağırlıklar ve eğitim verileri herkese açık değildir. Yeni kurulum betiklerinin gerçek kart testi bekleniyor.

## Demoyu dene

1. Bu sayfada **Code → Download ZIP** seçeneğiyle dosyaları indir ve arşivi çıkar.
2. `index.html` dosyasını güncel Firefox veya Chrome ile aç. Kurulum, kamera ve internet bağlantısı gerekmez.
3. Oda çiziminde önce sandalyeye, sonra monitöre tıkla. İki panelde de aynı nokta işaretlenir. Seçtiğin noktanın çevresindeki 5 × 5 piksellik alandan hesaplanan medyan mesafeyi görebilirsin.

**Örnek sahne sentetiktir.** Çizim, nesne sınırları ve mesafeler arayüzü denemek için hazırlanmıştır. Çevrimdışı demo yapay zekâ modeli çalıştırmaz ve performans ölçümü göstermez.

| Kontrol | İşlev |
| --- | --- |
| Sınırlar | Turkuaz nesne konturlarını gösterir veya gizler. |
| Renk paleti | 0,3–5 m aralığını sıcak–soğuk, okyanus veya gri tonlarıyla gösterir. Mesafe değerleri değişmez. |
| Merkezle | Ölçüm noktasını görüntünün merkezine taşır. |
| Sunum | Teknik kontrolleri gizler. Geri dönmek için **Kontroller** düğmesine bas. |

## Canlı prototip nasıl çalışıyor?

- **Derinlik tahmini.** Kamera 640 × 480 RGB görüntü sağlar. Model sahnenin tamamını 224 × 224 çözünürlükte işler. Tahmin haritası görüntüyle hizalanmak üzere 640 × 480 boyutuna ölçeklenir.
- **Nesne sınırları.** YOLO segmentasyon modeli ayrı çalışır. Sistem, 200 ms'den eski maskeleri ve sahne hareketi kontrolünü geçemeyen maskeleri atlar. Uygun bir maske geldiğinde nesne kenarlarındaki derinlik değerlerini düzeltir.
- **Görüntüleme.** Arayüz derinlik tahmin hızını, saniyede üretilen yeni maske sayısını ve tarayıcı önizleme hızını ayrı gösterir.

İlk canlı denemede Gemstone O1 üzerinde yaklaşık **26 derinlik karesi/sn** gözlendi. Bu değer tek kurulumdaki gözlemdir. Segmentasyon hızı ve uçtan uca gecikme ayrı ölçülür. Tek kameradan tahmin edilen mesafeler sahneye göre hata içerebilir.

