# Yan menüyü seçmeden bir sütunu çevir

İki sütunlu bir sayfada yalnızca soldaki dört satırı çevirmek istedim. Sağdaki menü de aynı hizada. **Sozly**’yi geliştirirken amacım, fareyi tek sütunda aşağı sürükleyerek istediğim metni seçebilmekti.

Kayıtta önce dört satırı birlikte çeviriyorum. Ardından *today* ve *beautiful* kelimelerine ayrı ayrı tıklıyorum. *every morning* ifadesini sürükleyerek seçince “her sabah” karşılığını görüyorum. Son cümlede bir kelimeye çift tıkladığımda kartta cümlenin tamamı ve çevirisi açılıyor.

> We walk to the beach every morning.
>
> Her sabah plaja yürüyoruz.

Aynı kartta farklı bir ifade de deneyebiliyorum. *morning* yerine *evening* yazınca çeviri “Her akşam plaja yürüyoruz.” oluyor. Küçük bir yazı gözden kaçarsa etrafına dikdörtgen çizerek yeniden okutabiliyorum.

## Nasıl denersin?

Linux için kurulum rehberindeki Python bağımlılıklarını ve Tesseract’ı kur. Proje klasöründe sanal ortam açıkken İngilizceden Türkçeye çeviri modelini indirebilirsin.

```sh
python3 -m pip install -r requirements-portable.txt
python3 sozly.py setup --pair en-tr
python3 sozly.py run --ui portable
```

Taşınabilir önizlemede **Ekrandaki metni seç** düğmesine bas. Metni düzenledikçe çeviri güncellenir. Linux Wayland’da GTK kurulumunu kullan. GTK’da **Ekrandan seç** ile başlayıp **Ctrl + Enter** ile düzenlemelerini yeniden çevirebilirsin.

- Katalogda 50 dil için 100 doğrudan çeviri yönü var. Hangi yönlerin sunulduğunu `python3 sozly.py setup --list` ile kontrol edebilirsin.
- Model ve OCR verilerini indirmek için internet gerekiyor. Sonrasında metin tanıma ve çeviri cihazında çalışıyor. Linux’ta Spectacle veya grim ile alınan geçici ekran görüntüsü okunduktan sonra siliniyor.
- Ana hedef Linux. Windows ve macOS için taşınabilir arayüz bir önizleme. Henüz bu işletim sistemlerinde denenmedi.

Küçük yazılarda büyük **I** ile küçük **l** hâlâ karışabiliyor. Senin ekranında hangi kelimenin okunamadığını öğrenmek isterim. Bir örneği beklediğin metin, gördüğün sonuç ve ekran ölçeğiyle paylaşırsan yeniden deneyebilirim. Özel ekran görüntüsü göndermene gerek yok.

[Sozly kaynak kodu ve kurulum rehberi](https://github.com/emirhann46/Sozly)

## Kısa paylaşım

Sozly ile tek bir kelimeyi çevirmek için tıkla, cümle için çift tıkla, birden çok satır için sütun boyunca aşağı sürükle. Bu açık kaynaklı ekran çevirmenini Linux’ta denedik. Dil paketlerini kurduktan sonra çevrimdışı kullanabilirsin.

https://github.com/emirhann46/Sozly
