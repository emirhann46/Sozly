# Sozly

[English](README.md) · [Tanıtım](docs/intro.html) · [Kurulum](INSTALL.md) · [Taşınabilir önizleme](PORTABLE.md)

**Okuduğun yerde çevir.** Bir ekran görüntüsünde, taranmış PDF’de veya masaüstü uygulamasında gördüğün kelimeye tıkla. Cümleyi seçmek için çift tıkla. Çeviri Linux’ta ana pencerede, taşınabilir önizlemede seçimin yanında açılır.

![İngilizce bir cümlenin yanında İspanyolca çevirisini gösteren Linux üzerinde çalışan taşınabilir istemci](docs/images/translation.png)

Bu örnekte soldaki menü seçime girmiyor. Uygulama yalnızca “This beautiful garden is full of flowers.” cümlesini okuyup “Este hermoso jardín está lleno de flores.” sonucunu gösteriyor.

## İlk çeviri

[Kurulum rehberinden](INSTALL.md) Python bağımlılıklarını ve Tesseract’ı kur. Linux’ta proje klasöründe sanal ortamı etkinleştirdikten sonra şu komutları çalıştır.

```sh
python3 sozly.py setup --list
python3 sozly.py setup --pair en-tr --both
python3 sozly.py translate --text "Hello!"
python3 sozly.py run
```

Bu örnek İngilizce ve Türkçe için iki çeviri yönünü de kurar. Yalnız İngilizceden Türkçeye çeviri için `--both` seçeneğini çıkar.

**Görsel kurulum için** GitHub’da **Code → Download ZIP** seçeneğiyle arşivi indir. Tamamını çıkarıp [docs/index.html](docs/index.html) dosyasını tarayıcıda aç. Sayfa yanındaki diğer dosyaları da kullanır. Yalnız HTML dosyasını kaydetmek yeterli olmaz. GitHub’da dosyaya tıklarsan kaynak kodunu görürsün. Önce `--dry-run` seçeneğini işaretleyerek indirme planını incele.

Katalogda **50 dil ve 100 doğrudan çeviri yönü** var. Model varsa doğrudan çeviri yapılır. İki uygun paket kuruluysa İngilizce üzerinden de çeviri yapılabilir. Ara dil anlam kaybına yol açabilir. Kurulum sırasında seçtiğin çeviri modelleriyle kaynak metni okumak için gereken OCR verileri indiriliyor.

İndirmeden önce gerekli modelleri ve ara dilleri görmek için bir plan oluştur.

```sh
python3 sozly.py setup --languages tr,en,es,de --dry-run
python3 sozly.py setup --pair tr-en --pair de-es --dry-run
```

İlk örnekte dört dilin on iki çeviri yönü için altı model yeterli. Kurmak için `--dry-run` seçeneğini çıkar.

![Dil seçimi ve model yönetimi](docs/images/languages.png)

## Metin seçimi

Linux’ta uygulama penceresi etkinken **Ekrandan seç** düğmesini veya **Ctrl + Shift + S** kısayolunu kullan. Pencere gizlenir ve ekranın bir görüntüsü alınır.

- Sözcüğe tıkla, cümle için çift tıkla. Satır sonundaki boşluğa tıklarsan tüm satırı alırsın.
- Bir kelimeden diğerine sürükleyerek istediğin bölümü seç. Küçük veya atlanan yazıyı boşluktan başlayıp dikdörtgen içine alarak yeniden okut.
- Tanıma hatasını düzenleyip GTK’da Ctrl + Enter ile yeniden çevir. Taşınabilir önizlemede yazdıkça çeviri yenilenir. Esc ile seçimden çık.

Küçük yazılarda harfler karışabilir. Karmaşık sayfalarda sütun ve cümle sınırları her zaman doğru bulunamayabilir.

## İsteğe bağlı kısayol

Linux’ta ayarlardan **Kısayol** bölümüne gir. KDE’de kombinasyonu yazıp **Uygula** düğmesine bas. Sozly çakışma kontrolü yapar. Diğer masaüstlerinde komutu kopyalayıp sistemin klavye ayarlarında kendin tanımlayabilirsin. Seçimi doğrudan başlatmak için `python3 sozly.py run --capture` kullan. Windows ve macOS kısayollarını [taşınabilir sürüm rehberinde](PORTABLE.md) bulabilirsin.

## Platformlar ve gizlilik

Ana hedef Linux. Ekran yakalama için masaüstü ortamına uygun araçlar ve izinler gerekir. [Windows ve macOS sürümü](PORTABLE.md) kaynak koddan çalıştırılan bir önizlemedir. Arayüz Linux’ta denendi. Windows ve macOS üzerinde henüz denenmedi.

Model indirme ve katalog yenileme internet kullanır. Kurulumdan sonra Tesseract ekranı, CTranslate2 seçili metni cihazında işler. GTK sürümü Spectacle veya grim ile aldığı geçici ekran görüntüsünü okuduktan sonra siler. Kopyaladığın sonuç sisteminin pano geçmişinde kalabilir.

Bu depo çok dilli Community sürümünü içeriyor. Ayrı geliştirilen kişisel Türkçe–İngilizce sürümdeki sözlükler, eş anlamlılar ve fiil çekim tabloları bu pakette bulunmuyor.

## Projenin hikâyesi

[Türkçe](docs/Tanitim-TR.md) · [English](docs/Launch-EN.md)

## Katkı

Yanlış seçilen bir metin bulursan masaüstü ortamını, ekran ölçeğini, dil yönünü, beklediğin ve gördüğün metni paylaş. Özel bilgilerini içermeyen küçük bir örnek yeterli.

Uygulama kodu [MIT lisanslı](LICENSE). Modeller ve harici bileşenler için [ayrı lisans bilgileri](THIRD_PARTY_NOTICES.md) var. Kodun, testlerin ve belgelerin geliştirilmesinde yapay zekâdan kapsamlı destek alındı.
