# NöroPL · Gemstone O1 kurulumu

Bu sürüm LIVE02'nin global derinlik ve asenkron maske düzeltmesini çalıştırır. Model ağırlıkları, TIDL çıktıları ve doğrulama örnekleri özel NoroPL-Training deposunda tutulur. Halka açık depoyu tek başına indirerek yalnızca index.html içindeki örnek sahneyi açabilirsiniz.

## Ön koşullar

- T3 Gemstone O1, AM67A / J722S, test edilen eski sistemle uyumlu TI EdgeAI SDK 11.00.00 ve TIDL firmware. Boş bir SD karta önce üreticinin uyumlu sistem imajı kurulmalıdır.
- Kartta Bash, Python 3, NumPy, OpenCV, TI ONNX Runtime (TIDLExecutionProvider), PyGObject ve GStreamer 1.x. gcc varsa kenar işlemi yerel olarak derlenir. Standart pip onnxruntime kurmak TI sağlayıcısını devre dışı bırakabilir.
- UVC kamera, YUY2 640 × 480, 30 FPS. Varsayılan /dev/video2. Gerekirse cihaz numarasını v4l2-ctl --list-devices ile kontrol edin.
- Önce Ubuntu eğitim bilgisayarında gizli depodaki backup.sh ile **GITHUB OK** alın. Ham eğitim verisi kartta gerekmez.

## Kartta doğrudan kurulum

Aşağıdaki komutları kartta çalıştırın. Mevcut ~/NoroPL klasörüne yazılmaz. Özel depo için Git üzerinden okuma erişimi gerekir. Kimlik bilgilerini dosyaya veya URL'ye yazmayın.

```bash
git clone https://github.com/MSDG25/NoroPL.git ~/NoroPL-v1
cd ~/NoroPL-v1
bash install.sh
bash run.sh
```

Kurulum yalnızca deploy klasörünü seçer. Dosyaların SHA-256 değerlerini kontrol eder. Derinlik sapması ve maske uyumu testleri geçmeden yeni sürümü etkinleştirmez. Açılış sırasında testler yeniden yapılır. Tekrar kurulum mevcut yerel dosyaları kontrol eder. Farklı bir model paketine geçmek için bash install.sh /tam/yol/deploy kullanın.

## Kartta GitHub oturumu veya internet yoksa

Ubuntu bilgisayarda iki depoyu da güncel ZIP olarak indirin. ZIP dosyalarını Downloads içinde varsayılan klasör adlarıyla çıkarın. Özel ZIP'te deploy/manifest.json bulunduğunu kontrol edin. Kartta yeni bir klasör kullanın.

```bash
cd ~/Downloads
ssh gemstone@gemstone 'mkdir ~/NoroPL-v1' &&
scp -r NoroPL-main/. NoroPL-Training-main/deploy gemstone@gemstone:NoroPL-v1/
ssh -t gemstone@gemstone 'cd ~/NoroPL-v1 && bash install.sh ./deploy && bash run.sh'
```

## Görüntüleme

Kartın masaüstü varsa terminalde çıkan 127.0.0.1 adresini kartta açın. Bilgisayardan görüntülemek için ayrı bir bilgisayar terminalinde aşağıdaki tüneli açık bırakın ve kartın yazdırdığı tam bağlantıyı bilgisayar tarayıcısına yapıştırın.

```bash
ssh -N -L 8765:127.0.0.1:8765 gemstone@gemstone
```

- Kamerayı değiştirmek için örneğin `NOROPL_CAMERA=/dev/video0 bash run.sh` kullanın.
- Kamerasız TIDL testi için `bash run.sh --check` çalıştırın. Başarı durumunda TIDL OK yazılır.
- Başka bir canlı uygulama kamerayı veya hızlandırıcıyı kullanıyorsa önce onu kapatın. Ctrl+C ile durdurun.
- Görüntüler kaydedilmez. Bağlantıyı ve geçici erişim yolunu paylaşmayın.
- Bu sürümün temiz kart testi henüz yapılmadı. Eski kurulumu yeni kart doğrulanana kadar koruyun.
