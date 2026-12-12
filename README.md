# Sozly

[Türkçe](README.tr.md) · [Overview](docs/intro.html#en) · [Installation](INSTALL.md) · [Portable preview](PORTABLE.md)

**Translate the sentence you’re reading, even when you can’t copy it.** Sozly can select a word in a screenshot, a line of a scanned document or a passage in a desktop application. Once you install a language pair and the source OCR data, recognition and translation run locally.

![A sentence selected in an English article with the Spanish translation beside it](docs/images/translation.png)

The portable client running on Linux reads “This beautiful garden is full of flowers.” and translates it to “Este hermoso jardín está lleno de flores.” The sidebar stays out of the selection. The text in this example is a public test fixture.

## Try a language pair

Follow the [installation guide](INSTALL.md) to install Python dependencies and Tesseract. In the project folder, with your environment active, run these commands on Linux.

```sh
python3 sozly.py setup --list
python3 sozly.py setup --pair en-es
python3 sozly.py translate --text "Hello! How are you?"
python3 sozly.py run
```

The example downloads the English-to-Spanish model and English OCR data. Use `setup --pair en-tr --both` for English and Turkish in both directions. The bundled Argos catalog lists **100 direct translation directions across 50 languages**. Each direction is separate. Check the list before installing. When a direct model is missing, Sozly can use two installed models with English in between. This can change a translation’s meaning. Preview the routes and required downloads without installing anything.

```sh
python3 sozly.py setup --languages tr,en,es,de --dry-run
python3 sozly.py setup --pair tr-en --pair de-es --dry-run
```

Remove `--dry-run` to install. For example, the first plan covers twelve directions with six translation packages. The plan also lists the OCR language data.

![Language selection and model management](docs/images/languages.png)

**Prefer a visual guide?** On GitHub, select **Code → Download ZIP**. Extract the whole archive and open [docs/index.html](docs/index.html) in a local browser. The command builder uses neighboring files, so saving the HTML alone won’t work. Select `--dry-run` to preview downloads. GitHub’s file viewer displays the source code.

## Select what you need

On Linux, click **Ekrandan seç** or press **Ctrl + Shift + S** while the GTK window is active. The app hides its window and captures the screen. After you select text, the translation appears in the main window. The portable preview shows a floating result, as in the screenshot.

| Action | Result |
| --- | --- |
| Click a word | Translate the word. |
| Double-click a word | Select the surrounding sentence, including wrapped lines when their layout is clear. |
| Click just beyond the last word | Translate the line. |
| Drag from one word to another | Select a phrase or part of a paragraph. |
| Drag a rectangle from empty space | Read the region again at higher magnification. |
| Edit the recognized text | Press Ctrl + Enter in GTK. The portable preview updates as you type and supports Enter. |
| Press Esc | Close the overlay. |

Tiny type, missing punctuation and unusual column layouts can confuse OCR. If two words merge, try a tighter rectangle or edit the text. This project has a Turkish interface.

## Optional keyboard shortcut

On Linux, open settings and choose **Kısayol**. KDE users can type a combination, then click **Uygula**. Sozly checks for conflicts before assigning its own launcher. On other desktops, copy the command and bind it in system keyboard settings. To start selection directly, use `python3 sozly.py run --capture`. For Windows and macOS shortcut options, see [PORTABLE.md](PORTABLE.md).

## Platforms and privacy

Linux is the main target. Screen capture depends on desktop permissions and the tools described in [INSTALL.md](INSTALL.md). The [Windows and macOS client](PORTABLE.md) is a source preview. Its interface was tested on Linux. Native Windows and macOS testing is pending.

Setup downloads the selected models and OCR files. Refreshing the catalog also uses the network. During translation the app reads the captured screen locally with Tesseract and translates the selection with CTranslate2. The GTK client uses a temporary local image when capturing through Spectacle or grim and removes it after reading. Copying puts the result on your system clipboard, where clipboard history may retain it.

This repository contains the multilingual Community edition. The separate personal English–Turkish build includes dictionaries, synonyms and verb tables. Those extras are outside this distribution.

## Read the project story

[English](docs/Launch-EN.md) · [Türkçe](docs/Tanitim-TR.md)

## Report a reading problem

Please include your desktop environment, display scaling, language direction, expected text and what you actually saw. A recreated example using public text is ideal. Leave personal screen content out of reports.

## License and development

The application source uses the [MIT license](LICENSE). Downloaded data and third-party components have [separate notices](THIRD_PARTY_NOTICES.md). The project was developed with substantial AI assistance, including implementation, tests and documentation.
