# Kopyalayamadığın cümleyi de çevir

Bir PDF’deki tek bir kelimeyi anlamak için okumayı bırakıp cümleyi yeniden yazmak istemiyordum. Bir de sayfanın ortasındaki satırı seçtiğimde soldaki menü çeviriye karışıyordu. **Sozly** fikri bu iki sıkıntıdan çıktı.

Diyelim ki İngilizce bir metinde “This beautiful garden is full of flowers.” cümlesine geldin. Yalnızca *beautiful* kelimesine tıklayabilirsin. İfadeyi bir bütün olarak görmek istersen *beautiful garden* boyunca sürükle. Cümleye çift tıklarsan tamamı seçilir.

Linux’ta denediğim taşınabilir arayüzde İngilizce–İspanyolca modelinin ürettiği sonuç şu oldu.

> Este hermoso jardín está lleno de flores.

Burada en çok sevdiğim şey, aynı cümleyi birkaç farklı şekilde inceleyebilmek. Mesela *beautiful* kelimesini silip çevirinin nasıl değiştiğini görebiliyorsun. Küçük bir kelime gözden kaçarsa etrafına bir dikdörtgen çizerek daha yüksek büyütmeyle yeniden okutabiliyorsun.

## Nasıl denersin?

Linux için kurulum rehberindeki Python bağımlılıklarını ve Tesseract’ı kur. Proje klasöründe sanal ortam açıkken İngilizce ve Türkçe için iki yönü de indirebilirsin.

```sh
python3 sozly.py setup --pair en-tr --both
python3 sozly.py run
```

Uygulama açıkken **Ekrandan seç** düğmesine bas. Metni seç, sonucu oku. Gerekirse kaynak metni düzeltip **Ctrl + Enter** ile yeniden çevir.

- Katalogda 50 dil için 100 doğrudan çeviri yönü var. Hangi yönlerin sunulduğunu `python3 sozly.py setup --list` ile kontrol edebilirsin.
- Model ve OCR verilerini indirmek için internet gerekiyor. Sonrasında metin tanıma ve çeviri cihazında çalışıyor. Linux’ta Spectacle veya grim ile alınan geçici ekran görüntüsü okunduktan sonra siliniyor.
- Ana hedef Linux. Windows ve macOS için taşınabilir arayüz bir önizleme. Henüz bu işletim sistemlerinde denenmedi.

Küçük yazılarda büyük **I** ile küçük **l** hâlâ karışabiliyor. Senin ekranında hangi kelimenin okunamadığını öğrenmek isterim. Bir örneği beklediğin metin, gördüğün sonuç ve ekran ölçeğiyle paylaşırsan yeniden deneyebilirim. Özel ekran görüntüsü göndermene gerek yok.


[Sozly kaynak kodu ve kurulum rehberi](https://github.com/emirhann46/Sozly)

## Kısa paylaşım

Taranmış bir PDF’de *beautiful garden* yazıyor. Sadece kelimeyi mi merak ettin? Tıkla. İfadeyi mi? Sürükle. Cümleyi mi? Çift tıkla. Sozly, Linux’ta seçtiğin yazıyı model kurulumundan sonra çevrimdışı çeviriyor. Küçük yazılarda denemeni isterim.
