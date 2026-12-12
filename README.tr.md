<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/sozly-dark.svg">
    <img src="docs/assets/sozly.svg" width="182" alt="Sozly">
  </picture>
  <h2>Kopyalayamadığın yazıyı ekranda çevir.</h2>
  <p>Taranmış bir belgede, ekran görüntüsünde veya uygulamada kelimeye tıkla, cümleye çift tıkla.<br>Dil paketlerini kurduktan sonra Sozly metni cihazında okur ve çevirir.</p>
  <p><a href="README.md" lang="en">English</a> · <strong>Türkçe</strong> &nbsp; · &nbsp; <a href="INSTALL.md">Kurulum</a> · <a href="#metin-seçimi">Kullanım</a> · <a href="#diller">Diller</a></p>
  <img src="docs/assets/sozly-demo.gif" width="100%" alt="Linux kaydında lighthouse kelimesi faro olarak çevriliyor. Cümlede dawn yerine sunset yazınca İspanyolca çeviride al amanecer yerine al atardecer görünüyor.">
  <p><sub>Linux’ta taşınabilir önizleme &nbsp;·&nbsp; İngilizce → İspanyolca &nbsp;·&nbsp; <a href="docs/assets/sozly-still.png">Ekran görüntüsü</a></sub></p>
</div>

## Linux’ta ilk çeviri

1. [ZIP dosyasını indir](https://github.com/emirhann46/Sozly/archive/refs/heads/main.zip) veya **Code → Download ZIP** seçeneğini kullan. Arşivin tamamını çıkar.
2. [Kurulum rehberinden](INSTALL.md) Python bağımlılıklarını, Tesseract’ı ve masaüstüne uygun ekran yakalama aracını kur. Proje klasöründe sanal ortamı etkinleştir.
3. İngilizce ↔ Türkçe için aşağıdaki komutları çalıştır. İlk komut iki yönün çeviri modellerini ve metin tanıma verilerini indirir.

```sh
python3 sozly.py setup --pair en-tr --both
python3 sozly.py run
```

**Başka diller mi istiyorsun?** Çıkardığın klasördeki [docs/index.html](docs/index.html) dosyasını tarayıcıda aç. Dillerini seç, `--dry-run` ile indirme planına bak ve komutu kopyala. Sayfa yanındaki dosyaları da kullanır. GitHub’da dosyaya tıklarsan HTML kodunu görürsün.

**Platformlar.** Linux’ta varsayılan GTK arayüzü çeviriyi ana pencerede gösterir. Kayıttaki [taşınabilir önizlemede](PORTABLE.md) sonuç seçimin yanında açılır. Bu arayüz Linux’ta örnek bir görüntüyle denendi. Windows ve macOS üzerinde henüz denenmedi. Uygulamanın arayüzü Türkçe.

## Metin seçimi

Linux’ta uygulama penceresi etkinken **Ekrandan seç** düğmesine veya **Ctrl + Shift + S** tuşlarına bas. Pencere gizlenir ve Sozly ekran görüntüsü alır. Aynı cümleyi üç farklı şekilde seçebilirsin.

| Çevirmek istediğin metin | Nasıl seçersin? |
| --- | --- |
| **lighthouse** | Kelimeye tıkla. |
| **the lighthouse** | *the* kelimesinden *lighthouse* kelimesine sürükle. |
| **We walk to the lighthouse at dawn.** | Cümledeki herhangi bir kelimeye çift tıkla. |

Kayıtta *lighthouse* kelimesinin İspanyolca karşılığı *faro*. Cümlenin tamamı *Caminamos al faro al amanecer.* olarak çevriliyor. *dawn* yerine *sunset* yazınca cümlenin sonu *al atardecer* oluyor.

Satırın tamamı için son kelimenin hemen sağına tıkla. Daha uzun bir bölüm için satırlar arasında sürükle. **Esc** ile seçimden çık.

<details>
<summary><strong>Atlanan kelimeyi yeniden okut veya metni düzelt</strong></summary>

Küçük yazılar, eksik noktalama ve karmaşık sütunlar tanımayı zorlaştırabilir. Boş bir yerden sürükleyip yazıyı dikdörtgen içine alarak büyütülmüş hâlini yeniden okut. Taşınabilir önizlemede Shift tuşuna basarak da dikdörtgen çizebilirsin. Tanınan metni düzeltip GTK’da **Ctrl + Enter** ile yeniden çevir. Taşınabilir önizlemede çeviri yazdıkça yenilenir. **Enter** ile hemen çevirebilirsin.

</details>

<details>
<summary><strong>Klavye kısayolu ayarla</strong></summary>

Linux’ta ayarlardan **Kısayol** bölümünü aç. KDE’de istediğin tuşları girip **Uygula** düğmesine bas. Sozly, atama yapmadan önce çakışma kontrolü yapar. Diğer masaüstlerinde komutu sistemin klavye ayarlarına kopyalayabilirsin. Doğrudan seçimle başlamak için `python3 sozly.py run --capture` kullan. Windows ve macOS kısayolları için [taşınabilir sürüm rehberine](PORTABLE.md) bak.

</details>

## Diller

Argos kataloğunda **50 dil ve 100 doğrudan çeviri yönü** var. Yalnızca istediğin yönleri kurabilirsin. Kayıttaki İngilizce → İspanyolca örneği için `python3 sozly.py setup --pair en-es` çalıştır. Bazı dil çiftlerinde iki kurulu modelle İngilizce üzerinden çeviri yapılır. Ara dil anlam kaybına yol açabilir.

<details>
<summary><strong>Birden fazla dili planla, modelleri gör veya terminalde çevir</strong></summary>

```sh
python3 sozly.py setup --list
python3 sozly.py setup --languages tr,en,es,de --dry-run
python3 sozly.py setup --pair tr-en --pair de-es --dry-run
```

Dört dilli örnekte altı modelle on iki yönde çeviri yapılabilir. Plan her kaynak dilin metin tanıma verilerini de gösterir. Kurmak için `--dry-run` seçeneğini çıkar. Kurulu modelleri görmek veya kaydettiğin yönde çeviri yapmak için şu komutları kullan.

```sh
python3 sozly.py models
python3 sozly.py translate --text "Hello! How are you?"
```

![Linux ayarlarında dil seçimi ve kurulu modellerin yönetimi](docs/images/languages.png)

</details>

## Gizlilik ve kapsam

Kurulumdan sonra yalnızca başlattığın model, metin tanıma verisi ve katalog indirmeleri internet kullanır. Tesseract ekranı, CTranslate2 seçtiğin metni cihazında işler. GTK sürümü Spectacle veya grim ile aldığı geçici ekran görüntüsünü okuduktan sonra siler. Kopyaladığın sonuç sisteminin pano geçmişinde kalabilir.

Bu depo çok dilli Community sürümünü içeriyor. Ayrı geliştirilen kişisel İngilizce–Türkçe sürümdeki sözlükler, eş anlamlılar ve fiil çekim tabloları bu pakette bulunmuyor.

[Bir sorun bildirirken](https://github.com/emirhann46/Sozly/issues) masaüstü ortamını, ekran ölçeğini, dil yönünü ve beklediğin sonuçla gördüğün sonucu paylaş. Özel bilgiler içermeyen kısa bir örnek yeterli.

[Projenin hikâyesi](docs/Tanitim-TR.md) · [Etkileşimli tanıtım](docs/intro.html) · [MIT lisansı](LICENSE) · [Harici bileşen ve model lisansları](THIRD_PARTY_NOTICES.md)

Kodun, testlerin ve belgelerin geliştirilmesinde yapay zekâdan kapsamlı destek alındı.
