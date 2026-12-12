# Third-party components

The MIT license in LICENSE covers original Sozly source code. It does not relicense dependencies, language models, OCR data, or training corpora. No dependency wheels, executables, OCR weights, translation models, dictionary databases, or personal data are included in this repository.

The small `data/catalog.json` file contains public language-pair metadata from the official [Argos package index](https://github.com/argosopentech/argospm-index). That index is MIT licensed, copyright 2020 Argos Open Technologies, LLC; its full notice is retained in `data/ARGOS-CATALOG-LICENSE.txt`. The snapshot describes available downloads; it does not contain model weights. Updating it is an explicit user action.

Downloaded Argos packages are stored separately in the user's application data directory. The downloader retains upstream README, LICENSE/COPYING files and metadata when present. Package-specific licenses and training-data terms may differ and are not uniformly stated in the index. In particular, a package README naming training corpora does not establish that every corpus is MIT licensed. Sozly does not bundle or redistribute those packages and does not claim that every downloadable model shares the application's license. Review the package's upstream notices for your intended redistribution.

Dependencies are installed separately:

| Component | Purpose | Upstream license/source |
| --- | --- | --- |
| CTranslate2 | Local CPU translation | [MIT](https://github.com/OpenNMT/CTranslate2/blob/master/LICENSE) |
| SentencePiece | Model tokenization | [Apache-2.0](https://github.com/google/sentencepiece/blob/master/LICENSE) |
| sacremoses | Optional BPE tokenization | [MIT](https://github.com/hplt-project/sacremoses/blob/master/LICENSE) |
| subword-nmt | Optional BPE tokenization | [MIT](https://github.com/rsennrich/subword-nmt/blob/master/LICENSE) |
| Pillow | Image handling | [HPND / Pillow license](https://github.com/python-pillow/Pillow/blob/main/LICENSE) |
| PyGObject / GTK | Linux interface | [PyGObject LGPL-2.1+](https://gitlab.gnome.org/GNOME/pygobject), [GTK LGPL-2.1+](https://www.gtk.org/) |
| PySide6 / Qt | Portable interface | [LGPL-3.0 / GPL / commercial options](https://doc.qt.io/qtforpython-6/licenses.html); see upstream conditions |
| Tesseract | Local OCR executable | [Apache-2.0](https://github.com/tesseract-ocr/tesseract/blob/main/LICENSE) |
| tessdata_fast | Explicitly downloaded OCR weights | [Apache-2.0](https://github.com/tesseract-ocr/tessdata_fast/blob/main/LICENSE) |
| gtk-layer-shell | Optional Linux/Wayland overlay positioning | [MIT](https://github.com/wmww/gtk-layer-shell/blob/master/LICENSE) |
| Spectacle / grim | Optional Linux screenshot providers | Their distribution's upstream licenses; supplied by the OS, not this repository |

This inventory describes source/dependency use, not a binary distribution audit. If distributing a compiled application or dependency bundle, preserve all applicable notices and meet the licenses' redistribution requirements. See upstream notices for full terms and exceptions.
