# Translate one column without picking up the sidebar

I wanted to translate four lines on the left of a page while leaving the menu on the right alone. I built **Sozly** so I could do that with one downward drag.

In the demo, I start with all four lines, then click *today* and *beautiful* to see each word on its own. Drag across *every morning* for the Turkish phrase *her sabah*. Double-click a word in the last sentence and the portable card shows the full translation.

> We walk to the beach every morning.
>
> Her sabah plaja yürüyoruz.

Try changing *morning* to *evening* in the same card. The translation updates to *Her akşam plaja yürüyoruz.* If a tiny label gets missed, draw a box around it to read it again at higher magnification.

## Try it on Linux

Follow the setup guide to install Python dependencies and Tesseract. In the project directory, activate the environment and run the following commands.

```sh
python3 -m pip install -r requirements-portable.txt
python3 sozly.py setup --pair en-tr
python3 sozly.py run --ui portable
```

Click **Ekrandaki metni seç** to select from the screen. The portable preview translates as you edit. On Linux Wayland, follow the GTK guide and use **Ekrandan seç** instead. In GTK, press **Ctrl + Enter** to translate your edits.

The catalog covers 50 languages and 100 direct translation directions. Run `python3 sozly.py setup --list` to see available pairs. You download the language model and OCR data you choose. After setup, screen recognition and translation work offline. The GTK client removes the temporary image it uses with Spectacle or grim after reading it.

Linux is the main platform. The Windows and macOS client is a source preview tested on Linux. It still needs testing on both native platforms.

If you try one tricky sentence, I’d love to hear which word it missed. Uppercase **I** and lowercase **l** can still look alike in small type. An example using public text, your display scale and the language pair is enough to help me reproduce it.

[Get the source and setup guide](https://github.com/emirhann46/Sozly)

## Short social post

Click a word, double-click a sentence or drag down one column. I built Sozly to translate text directly from the screen. It’s open source, tested on Linux and works offline after you install your language packs.

https://github.com/emirhann46/Sozly
