<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/sozly-dark.svg">
    <img src="docs/assets/sozly.svg" width="182" alt="Sozly">
  </picture>
  <h2>Translate text you can’t copy.</h2>
  <p>Click a word or double-click a sentence in a scan, screenshot or desktop app.<br>Once your languages are installed, Sozly reads and translates on your device.</p>
  <p><strong>English</strong> · <a href="README.tr.md" lang="tr">Türkçe</a> &nbsp; · &nbsp; <a href="INSTALL.md">Install</a> · <a href="#using-sozly">How to use</a> · <a href="#languages">Languages</a></p>
  <img src="docs/assets/sozly-demo.gif" width="100%" alt="The Linux recording shows lighthouse translated to faro, then a full sentence. Editing dawn to sunset changes the Spanish translation from al amanecer to al atardecer.">
  <p><sub>Portable preview on Linux &nbsp;·&nbsp; English → Spanish &nbsp;·&nbsp; <a href="docs/assets/sozly-still.png">Still image</a></sub></p>
</div>

## Start on Linux

1. [Download the ZIP](https://github.com/emirhann46/Sozly/archive/refs/heads/main.zip) or use **Code → Download ZIP**. Extract the entire folder.
2. Follow the [installation guide](INSTALL.md) for Python, Tesseract and your desktop’s capture tool. Activate the virtual environment in the project folder.
3. Try the English → Spanish example. The first command downloads the translation model and English text recognition data.

```sh
python3 sozly.py setup --pair en-es
python3 sozly.py run
```

**Want a different pair?** Open [docs/index.html](docs/index.html) in your browser from the extracted folder. Choose your languages, preview the downloads with `--dry-run` and copy the command. The page needs its neighboring files. GitHub displays the HTML source.

**Platforms.** The default Linux interface uses GTK and shows results in the main window. The [portable preview](PORTABLE.md) in the recording shows a floating translation. It was tested on Linux with a sample image. Native Windows and macOS testing is pending. The app’s controls are in Turkish.

## Using Sozly

In the Linux window, click **Ekrandan seç** or press **Ctrl + Shift + S**. The window hides and Sozly captures your screen. Try these three gestures on the same sentence.

| To translate | Gesture |
| --- | --- |
| **lighthouse** | Click the word. |
| **the lighthouse** | Drag from *the* to *lighthouse*. |
| **We walk to the lighthouse at dawn.** | Double-click any word in the sentence. |

In the recording, *lighthouse* becomes *faro*. The sentence becomes *Caminamos al faro al amanecer.* Edit *dawn* to *sunset* and the ending changes to *al atardecer*.

Click just past the last word to select a line. Drag across lines for a longer passage. Press **Esc** to leave selection mode.

<details>
<summary><strong>Fix a missed word or a broken sentence</strong></summary>

Small text, missing punctuation and complex columns can confuse recognition. Drag a rectangle from empty space to rescan at higher magnification. The portable preview also supports Shift + drag. You can edit the recognized text and press **Ctrl + Enter** in GTK. The portable preview translates as you type or immediately on **Enter**.

</details>

<details>
<summary><strong>Set a keyboard shortcut</strong></summary>

In Linux settings, open **Kısayol**. On KDE, enter a combination and click **Uygula**. Sozly checks for conflicts before assigning its launcher. On other desktops, copy the command into your system keyboard settings. Use `python3 sozly.py run --capture` to start selection directly. See the [portable guide](PORTABLE.md) for Windows and macOS shortcuts.

</details>

## Languages

The bundled Argos catalog lists **50 languages and 100 direct translation directions**. Choose the directions you need. For English ↔ Turkish, run `python3 sozly.py setup --pair en-tr --both`. Some pairs use two installed models with English as an intermediate language. This can change the meaning.

<details>
<summary><strong>Preview a language group, manage models or translate in the terminal</strong></summary>

```sh
python3 sozly.py setup --list
python3 sozly.py setup --languages tr,en,es,de --dry-run
python3 sozly.py setup --pair tr-en --pair de-es --dry-run
```

The four-language plan covers twelve directions with six models. It also lists the OCR data needed to read text in each source language. Remove `--dry-run` to install. To inspect installed models or translate with your saved direction, use these commands.

```sh
python3 sozly.py models
python3 sozly.py translate --text "Hello! How are you?"
```

![Linux settings showing language selection and installed model controls](docs/images/languages.png)

</details>

## Privacy and scope

Only explicit model, OCR and catalog downloads need the network after setup. Tesseract reads your screen locally and CTranslate2 translates the selection. GTK removes temporary captures from Spectacle or grim after reading them. Your clipboard manager may retain copied results.

This repository contains the multilingual Community edition. The separate personal English–Turkish build has dictionaries, synonyms and verb tables. Those extras are outside this package.

[Report a problem](https://github.com/emirhann46/Sozly/issues) with your desktop, display scale, language direction and a public example showing what you expected and what happened. Please leave private screen content out of reports.

[Project story](docs/Launch-EN.md) · [Interactive tour](docs/intro.html#en) · [MIT license](LICENSE) · [Third-party and model licenses](THIRD_PARTY_NOTICES.md)

Implementation, tests and documentation were developed with substantial AI assistance.
