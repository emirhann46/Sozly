<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/sozly-dark.svg">
    <img src="docs/assets/sozly.svg" width="166" alt="Sozly">
  </picture>
  <h2>Kopyalayamadığın yazıyı ekranda çevir.</h2>
  <p>Bir kelime, bir cümle ya da bütün bir sütun seç. Çeviriyi çevrimdışı oku.</p>
  <p><a href="README.md" lang="en">English</a> · <strong>Türkçe</strong> · <a href="docs/i18n/README.md">Tüm diller</a><br><a href="#kayıttaki-arayüzü-dene">Hızlı başlangıç</a> · <a href="#dillerini-kur">Diller</a> · <a href="#kısayolunu-seç">Kısayollar</a></p>
  <img src="docs/assets/sozly-demo.gif" width="100%" alt="Yan sütuna taşmadan dört satır seçiliyor. İngilizce kelimeler ve bir cümle Türkçeye çevriliyor, ardından kaynak metin düzenleniyor.">
  <p><a href="docs/assets/sozly-demo.mp4">Tanıtım videosunu izle</a> · <a href="docs/assets/sozly-still.png">Ekran görüntüsü</a> · <a href="INSTALL.md">Kurulum</a></p>
</div>

## Metni seç

Birkaç satırı birlikte çevirmek için sütun boyunca aşağı sürükle. Kayıtta yan sütundaki metin seçimin dışında kalıyor. Tek bir kelimenin cümle içinde nasıl çevrildiğini görmek için seçimi daraltabilirsin.

| Hareket | Örnek |
| --- | --- |
| Tıkla | *today* veya *beautiful* kelimesini tek başına seç. |
| Kelimeler arasında sürükle | *every morning* ifadesini seçip *her sabah* karşılığını gör. |
| Çift tıkla | *We walk to the beach every morning.* cümlesini seç. |
| Metni düzenle | *morning* yerine *evening* yaz. “Her sabah plaja yürüyoruz.” cümlesi “Her akşam plaja yürüyoruz.” olur. |

Satırın tamamı için son kelimenin hemen sağına tıkla. Atlanan küçük yazının çevresine boşluktan başlayarak dikdörtgen çiz ve büyütülmüş hâlini yeniden okut. Sonucu kopyalayabilir veya **Esc** ile seçimden çıkabilirsin. Karmaşık sütunlar ve eksik noktalama tanımayı zorlaştırabilir.

## Kayıttaki arayüzü dene

[ZIP dosyasını indir](https://github.com/emirhann46/Sozly/archive/refs/heads/main.zip), arşivin tamamını çıkar ve proje klasöründe terminal aç. Python 3.11 veya 3.12 bulunan Debian ya da Ubuntu sisteminde aşağıdaki komutlarla kayıttaki **taşınabilir önizlemeyi** açabilirsin. Kurulum İngilizce → Türkçe modelini ve İngilizce metin tanıma verilerini indirir.

```sh
sudo apt install python3 python3-venv tesseract-ocr
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-portable.txt
python3 sozly.py setup --pair en-tr
python3 sozly.py run --ui portable
```

**Ekrandaki metni seç** düğmesine bas. Çeviri kartı seçimin yanında açılır ve yazdıkça güncellenir. Hemen çevirmek için **Enter** tuşuna bas. **Shift** basılıyken sürükleyerek bir alanı yeniden okutabilirsin.

**Ana platform Linux.** Kayıttaki taşınabilir arayüz Linux’ta örnek bir görüntüyle denendi. Windows ve macOS’ta henüz denenmedi. Linux Wayland’da ekran yakalamak için [GTK kurulumunu](INSTALL.md) kullan. GTK penceresi etkinken **Ekrandan seç** düğmesine veya **Ctrl + Shift + S** tuşlarına bas. Çeviri ana pencerede açılır. Metni düzenleyip **Ctrl + Enter** ile yeniden çevir.

## Dillerini kur

Çıkardığın klasördeki [docs/index.html](docs/index.html) dosyasını tarayıcıda aç. Bir dil çifti seç, üçüncü bir dil ekle veya ters yönü de işaretle. **Yalnızca planı göster** ile indirmeleri önceden inceleyip komutu kopyala. Sayfa yanındaki dosyaları da kullanır. GitHub’da dosyaya tıklarsan kaynak kodunu görürsün.

![İngilizce ve Türkçeye Almanca ekleniyor. Komut kopyalanıyor. GTK ayarlarında kurulu model ve isteğe bağlı Ctrl+D kısayolu gösteriliyor.](docs/assets/sozly-setup.gif)

Argos kataloğunda **50 dil ve 100 doğrudan çeviri yönü** var. Arayüz Türkçe. [Tüm dillerde kullanım rehberlerine](docs/i18n/README.md) veya [dil ayarlarının ekran görüntüsüne](docs/images/languages.png) bakabilirsin.

<details>
<summary><strong>İki yönü de kur, birden fazla dili planla veya terminalde çevir</strong></summary>

```sh
python3 sozly.py setup --list
python3 sozly.py setup --pair en-tr --both
python3 sozly.py setup --languages en,tr,de --dry-run
python3 sozly.py setup --pair en-tr --pair de-fr --dry-run
python3 sozly.py models
python3 sozly.py translate --text "The sea is calm today."
```

Üç dilli örnekte dört modelle altı yönde çeviri yapılabilir. Kurmak için `--dry-run` seçeneğini çıkar. Bazı dil çiftlerinde İngilizce üzerinden çeviri yapılır. Ara dil anlam kaybına yol açabilir.

</details>

## Kısayolunu seç

**Ctrl + D isteğe bağlı.** Linux GTK ayarlarında **Kısayol** bölümüne gir. KDE’de boş bir tuş birleşimi yazıp **Uygula** düğmesine bas. Sozly masaüstü kısayollarıyla çakışma olup olmadığını kontrol eder. Ctrl + D’yi tarayıcıda yer imi eklemek için kullanıyorsan farklı bir tuş seç. Diğer masaüstlerinde komutu sistemin klavye ayarlarına kopyala. Seçimi doğrudan başlatmak için `python3 sozly.py run --capture` kullan. Windows ve macOS seçeneklerini [taşınabilir sürüm rehberinde](PORTABLE.md) bulabilirsin.

## Gizlilik ve kapsam

Model indirmek, metin tanıma verilerini almak ve kataloğu yenilemek için internet gerekir. Kurulumdan sonra Tesseract ekranı, CTranslate2 seçtiğin metni cihazında işler. GTK, Spectacle veya grim ile aldığı geçici ekran görüntüsünü okuduktan sonra siler. Kopyaladığın sonuç sisteminin pano geçmişinde kalabilir.

Bu depo çok dilli Community sürümünü içeriyor. Sözlük, eş anlamlılar ve fiil çekim tabloları ayrı geliştirilen kişisel İngilizce–Türkçe sürüme özgü.

[Bir sorun bildirirken](https://github.com/emirhann46/Sozly/issues) masaüstü ortamını, ekran ölçeğini, dil çiftini ve özel bilgi içermeyen kısa bir örneği paylaşabilirsin.

[Projenin hikâyesi](docs/Tanitim-TR.md) · [Etkileşimli tanıtım](docs/intro.html) · [MIT lisansı](LICENSE) · [Harici bileşenlerin lisansları](THIRD_PARTY_NOTICES.md)

Kodun, testlerin ve belgelerin geliştirilmesinde yapay zekâdan kapsamlı destek alındı.
