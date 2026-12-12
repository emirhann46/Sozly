# Translate the line you can’t copy

I kept losing my place whenever a scanned page made me retype a sentence just to look up one word. On a page with two columns, selecting a line sometimes brought half the sidebar along. I built **Sozly** so I could choose exactly how much text I wanted to read in another language.

Take a sentence from the test page, “This beautiful garden is full of flowers.” Click *beautiful* to look at one word. Drag across *beautiful garden* to see the phrase. Double-click to read the whole sentence.

Here’s what the English-to-Spanish model returned in the portable preview running on Linux.

> Este hermoso jardín está lleno de flores.

My favorite way to use it is to change a word and watch what happens. Try replacing *garden* with *gardens* and changing the verb to *are*. Notice which Spanish words change with the noun. If OCR misses a small label, draw a box around it to read it again at a higher magnification.

## Try it on Linux

Follow the setup guide to install Python dependencies and Tesseract. In the project directory, activate the environment and run the following commands.

```sh
python3 sozly.py setup --pair en-es
python3 sozly.py run
```

Click **Ekrandan seç** (select from screen), then choose your text. Edit it if needed and press **Ctrl + Enter** in the Linux GTK client to translate again.

The catalog covers 50 languages and 100 direct translation directions. Run `python3 sozly.py setup --list` to see available pairs. You download the language model and OCR data you choose. After setup, screen recognition and translation work offline. The GTK client removes the temporary image it uses with Spectacle or grim after reading it.

Linux is the main platform. The Windows and macOS client is a source preview tested on Linux. It still needs testing on both native platforms.

If you try one tricky sentence, I’d love to hear which word it missed. Uppercase **I** and lowercase **l** can still look alike in small type. An example using public text, your display scale and the language pair is enough to help me reproduce it.


[Get the source and setup guide](https://github.com/emirhann46/Sozly)

## Short social post

Can’t copy a line from a scanned PDF? I built Sozly to translate a word, a phrase or a whole sentence from the screen. It runs offline on Linux after you install a language pair. Try it on a tiny menu label and tell me what it missed.
