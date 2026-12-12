# Sozly · masaüstü önizlemesi

Windows ve macOS için deneysel PySide6 arayüzü. Yerel Windows ve macOS cihazında henüz denenmedi. İzole Linux KWin oturumunda örnek bir ekran görüntüsü üzerinde Tesseract, İngilizce → İspanyolca modeli, fare seçimi, canlı düzenleme ve Esc sınandı. İşletim sisteminin gerçek masaüstünü yakalama adımı bu testin dışındadır. Linux için [GTK sürümü](README.md) varsayılandır.

## Kurulum

[GitHub deposunda](https://github.com/emirhann46/Sozly) **Code → Download ZIP** seçeneğiyle arşivi indirip tamamını çıkarın. Terminali `sozly.py` dosyasının yanında açın.

64 bit Python 3.11 veya 3.12 ve [Tesseract OCR](https://tesseract-ocr.github.io/tessdoc/Installation.html) kullanın. Terminalde `tesseract --version` çalışmalıdır. Windows'ta uygulama klasörünü PATH'e ekleyip terminali yeniden açmanız gerekebilir. Komutları projenin kök dizininden çalıştırın. Aşağıdaki örnek İngilizce → Türkçe dilini kurar. Başka bir çift seçmek için [yerel kurulum sayfasını](docs/index.html) indirdiğiniz dizinde tarayıcıyla açın. Komut oluşturucudaki `python` veya `python3` ön eki, sanal ortamın etkin olduğunu varsayar. Etkinleştirmeden kullanmak için aşağıdaki Python yollarını kullanın. **Yalnızca planı göster** seçeneğiyle gerekli dosyaları indirmeden inceleyebilirsiniz.

### Windows · PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-portable.txt
.\.venv\Scripts\python.exe sozly.py setup --pair en-tr
.\.venv\Scripts\python.exe sozly.py run --ui portable
```

Tesseract PATH içinde yoksa, örneğin PowerShell'de `$env:TESSERACT_CMD = 'C:\Program Files\Tesseract-OCR\tesseract.exe'` ile kendi kurulum yolunuzu belirtebilirsiniz. Bu değişken yalnızca o oturumda ve oradan açtığınız işlemlerde geçerlidir.

Sonraki açılışlarda `run-portable.cmd` dosyasını kullanabilirsiniz. Windows'ta seçilen terminal ve Python dağıtımına bağlı olarak `py -3.12` yerine `python` kullanmanız gerekebilir.

### macOS · Terminal

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-portable.txt
.venv/bin/python sozly.py setup --pair en-tr
.venv/bin/python sozly.py run --ui portable
```

Sonraki açılışlarda `sh run-portable.command` komutuyla çalıştırabilirsiniz. İlk yakalamada [Sistem Ayarları → Gizlilik ve Güvenlik → Ekran ve Sistem Sesi Kaydı](https://support.apple.com/guide/mac-help/mchld6aa7d23/mac) bölümünden çalıştıran uygulamaya ekran izni vermeniz ve uygulamayı kapatıp açmanız gerekebilir. İzin verilmezse görüntü boş, siyah veya eksik gelebilir.

## Kullanım

1. Kaynak dili ve çeviri dilini seçin. Hedef listesindeki ✓ işareti kurulu bir çeviri yönünü gösterir. Doğrudan model bulunmadığında iki modelle İngilizce üzerinden çeviri yapılabilir. Bu durumda anlam kayması olabilir. Arayüzden de model ve kaynak dil OCR verisi indirebilirsiniz. OCR verisi Tesseract programının kendisini içermez.
2. **Ekrandaki metni seç** düğmesine basın. Varsayılan olarak Çeviri sekmesi etkinken Windows'ta **Ctrl + Alt + D**, macOS'ta **⌘ + Shift + D** de kullanılabilir. Varsayılan [Qt kısayolu](https://doc.qt.io/qt-6/qkeysequence.html) yalnızca uygulama penceresinde çalışır. Küresel tuş dinleyicisi kurulmaz ve macOS Erişilebilirlik izni istenmez.
3. Pencere gizlenir ve [Qt ekran yakalama](https://doc.qt.io/qt-6/qscreen.html#grabWindow) ile imlecin bulunduğu monitörden tek kare alınır. Kelimeye tek, cümleye çift tıklayın. Satır için sağ ucuna tıklayın. Kelime aralığını veya satır sonlarını sürükleyin. Boşluktan sürükleyerek ya da **Shift** tuşuyla dikdörtgen çizerek yeniden tarayın.
4. Kaynak metni kartta düzeltin. Son tuştan 300 ms sonra çeviri başlar. **Enter** hemen çevirir, **Shift + Enter** satır ekler. **Çeviriyi kopyala** sonucu panoya alır. **Esc** veya **Diller** seçimden ayarlara döner. Ana pencereyi kapatmak uygulamadan çıkar.

## Çoklu dil kurulumu

**Dil paketleri** sekmesinde istediğiniz dilleri işaretleyin. Arama kutusu listeyi filtreler, seçimi korur. İki dil seçildiğinde iki yön kurulur. Üç ya da daha fazla dilde paketler İngilizce üzerinden paylaşılır. **Seçilen dilleri indir** eksik çeviri paketlerini ve kaynak OCR verilerini indirir. İşareti kaldırmak daha önce indirdiğiniz bir dosyayı silmez. Ardından **Çeviri** sekmesinden kaynak ve hedefi seçin.

Örneğin, yedi dili önce indirmeden incelemek için sanal ortam etkinken aşağıdaki komutu çalıştırın. Windows'ta `python3` yerine `python` kullanabilirsiniz. Kurmak istediğinizde `--dry-run` bölümünü kaldırın.

```sh
python3 sozly.py setup --languages tr,en,es,de,fr,it,ja --dry-run
```

## Kısayol ayarları

**Kısayol** sekmesinde kapsamı seçin, tuş alanına tıklayıp yeni kombinasyona basın ve **Kaydet** düğmesini kullanın. **Kapalı** kısayolu devre dışı bırakır. **Varsayılana dön** uygulama içi varsayılanı geri yükler. Ekran seçme düğmesi kullanılabilir kalır. Tercihler Sozly ayar dizinindeki `portable-shortcut.json` dosyasına kaydedilir.

- **Windows** için sistem genelindeki seçenek isteğe bağlıdır. Sozly açıkken [RegisterHotKey](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-registerhotkey) ile kayıt denenir. Ctrl ile birlikte Shift veya Alt ve bir harf ya da rakam kullanın. Bir çakışma varsa farklı bir kombinasyon seçin. Kaydı kapatmak için uygulamadan çıkın veya kapsamı değiştirin. Sozly kapalıyken de başlatmak için **Yakalama komutunu kopyala** düğmesindeki komutu bir Windows kısayolunun hedefi yapabilir, klavye kombinasyonunu o kısayolun özelliklerinden seçebilirsiniz.
- **macOS** için Sozly sistem genelinde tuş atamaz. **Yakalama komutunu kopyala** ile komutu alın. Kestirmeler uygulamasında yeni kestirme oluşturup **Kabuk Betiğini Çalıştır** eylemine yapıştırın. [Kestirme ayrıntılarında klavye kısayolu ekleyin](https://support.apple.com/guide/shortcuts-mac/apd163eb9f95/mac). Çalıştıran uygulamanın ekran kaydı iznini kontrol edin. Komut yerel Python ve proje yollarını içerir. Klasörü taşırsanız yeniden kopyalayın.

**Doğrudan yakalama** için Windows'ta `.\.venv\Scripts\python.exe sozly.py run --ui portable --capture`, macOS'ta `.venv/bin/python sozly.py run --ui portable --capture` kullanın. Son kaydedilen çeviri yönü hazırsa seçim açılır. Bu kipte Esc uygulamayı kapatır, **Diller** ayarlara döner. Bir model veya izin eksikse önce ayarlardaki uyarıyı giderin.

## Veri ve sınırlamalar

Ekran görüntüsü bellekte işlenir. Metin ve ekran görüntüsü çevrimiçi bir çeviri servisine gönderilmez. Bağımlılıkları, modelleri ve OCR dosyalarını indirmek için ağ gerekir. Kullanılan dil yönü ekranı açarken kaydedilir. Her yönün modeli ayrıdır. Bu istemci Sozly komut satırıyla aynı modeli ve ayarları kullanır. Kişisel Linux sürümünü değiştirmez.

Korumalı pencereler, tam ekran alanlar, yüksek DPI ve çoklu monitör geçişleri gerçek cihazda ayrıca sınanmalıdır. Bu sürümde tek monitör yakalanır. Linux Wayland'de ekran alımı için GTK sürümünü kullanın. Ters yön için ayrıca model kurun. Modelin uygunluğu ve lisansı için [proje belgelerine](README.md) bakın.
