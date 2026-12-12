<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/sozly-dark.svg">
    <img src="docs/assets/sozly.svg" width="166" alt="Sozly">
  </picture>
  <h2>Translate text you can’t copy.</h2>
  <p>Pick a word, a sentence or a whole column. Read the translation offline.</p>
  <p><strong>English</strong> · <a href="README.tr.md" lang="tr">Türkçe</a> · <a href="docs/i18n/README.md">All 50 languages</a><br><a href="#try-the-demo-interface">Quick start</a> · <a href="#set-up-languages">Languages</a> · <a href="#choose-a-shortcut">Shortcuts</a></p>
  <img src="docs/assets/sozly-demo.gif" width="100%" alt="A four-line English passage is selected without the next column. Individual words and a sentence are translated into Turkish, then the source text is edited.">
  <p><a href="docs/assets/sozly-demo.mp4">Watch the full demo</a> · <a href="docs/assets/sozly-still.png">Still image</a> · <a href="INSTALL.md">Install</a></p>
</div>

## Select text

Drag down one column to translate several lines together. In the recording, the neighboring column stays out of the selection. Try a smaller selection to see how the same word works in context.

| Gesture | What to try |
| --- | --- |
| Click | Pick *today* or *beautiful* on its own. |
| Drag between words | Select *every morning* to see *her sabah*. |
| Double-click | Select *We walk to the beach every morning.* |
| Edit the source | Replace *morning* with *evening*. The Turkish result changes from *Her sabah plaja yürüyoruz.* to *Her akşam plaja yürüyoruz.* |

Click just beyond the last word for a whole line. If small text is missed, drag a rectangle from empty space to rescan it at higher magnification. Copy the result or press **Esc** to leave selection mode. Complex columns and missing punctuation can still confuse recognition.

## Try the demo interface

[Download the ZIP](https://github.com/emirhann46/Sozly/archive/refs/heads/main.zip), extract it completely and open a terminal in the project folder. On Debian or Ubuntu with Python 3.11 or 3.12, these commands start the **portable preview** shown above. Setup downloads the English → Turkish model and English text recognition data.

```sh
sudo apt install python3 python3-venv tesseract-ocr
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-portable.txt
python3 sozly.py setup --pair en-tr
python3 sozly.py run --ui portable
```

Choose **Ekrandaki metni seç** to select from the screen. The floating card updates as you type. Press **Enter** for an immediate translation. **Shift + drag** starts a region scan.

**Linux is the main platform.** The portable preview was recorded on Linux using a sample image. Native Windows and macOS testing is pending. On Linux Wayland, follow the [GTK installation guide](INSTALL.md) for desktop capture. In GTK, click **Ekrandan seç** or press **Ctrl + Shift + S** in the active window. Results open in the main window. Edit the source and press **Ctrl + Enter** to translate again.

## Set up languages

Open [docs/index.html](docs/index.html) locally in the extracted folder. Choose a pair, add a third language or enable the reverse direction. Preview the downloads with **Yalnızca planı göster**, then copy the command. The builder needs the other files in the folder. GitHub displays its source.

![The local command builder starts with English and Turkish, adds German and previews a plan. The GTK settings show the installed model and an optional Ctrl+D shortcut.](docs/assets/sozly-setup.gif)

The bundled Argos catalog has **50 languages and 100 direct translation directions**. The app controls are in Turkish. [Read a guide in your language](docs/i18n/README.md) or [view the language settings](docs/images/languages.png).

<details>
<summary><strong>Install two directions, plan a language group or translate in a terminal</strong></summary>

```sh
python3 sozly.py setup --list
python3 sozly.py setup --pair en-tr --both
python3 sozly.py setup --languages en,tr,de --dry-run
python3 sozly.py setup --pair en-tr --pair de-fr --dry-run
python3 sozly.py models
python3 sozly.py translate --text "The sea is calm today."
```

The three-language plan covers six directions with four models. Remove `--dry-run` to install. Some pairs use English as an intermediate language, which can change the meaning.

</details>

## Choose a shortcut

**Ctrl + D is optional.** In Linux GTK settings, open **Kısayol**. On KDE, enter an unused combination and click **Uygula**. Sozly checks for desktop shortcut conflicts. If you use Ctrl + D for browser bookmarks, choose another combination. On other desktops, copy the command into system keyboard settings. Use `python3 sozly.py run --capture` to start selection directly. The [portable guide](PORTABLE.md) covers Windows and macOS options.

## Privacy and scope

Model and OCR downloads and catalog refreshes use the network. Once installed, Tesseract reads your screen locally and CTranslate2 translates your selection. GTK deletes temporary Spectacle or grim captures after reading them. Your clipboard manager may retain copied results.

The multilingual Community edition is distributed here. Dictionaries, synonyms and verb tables are exclusive to the separate personal English–Turkish build.

[Report an issue](https://github.com/emirhann46/Sozly/issues) with your desktop, display scale, language pair and a public text sample. Please keep personal screen content private.

[Project story](docs/Launch-EN.md) · [Interactive tour](docs/intro.html#en) · [MIT license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)

Implementation, tests and documentation were developed with substantial AI assistance.
