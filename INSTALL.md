# Install and run Sozly

Sozly is source code, not a prebuilt Windows installer or a signed macOS application. Python **3.11 or 3.12** is recommended. The shared setup CLI runs without GTK or Qt; translation needs the Python dependencies, and screen recognition also needs a separately installed Tesseract executable.

The same CLI is used on Linux, Windows and macOS. Linux model download/translation and GTK rendering have been exercised. The portable UI is a preview: see [PORTABLE.md](PORTABLE.md) for the exact tested scope and OS-specific capture permissions. Native Windows and macOS operation has not been tested on those systems.

## Get the complete source folder

On the [Sozly repository](https://github.com/emirhann46/Sozly), use **Code → Download ZIP**, then extract the entire archive into a normal writable folder. Do not open `sozly.py` from inside the ZIP, or download that file alone: the `data`, `layout`, OCR and UI modules are required. Open a terminal in the extracted folder.

Git users can instead run this after the repository has been published:

```sh
git clone https://github.com/emirhann46/Sozly.git
cd Sozly
```

The [local command builder](docs/index.html) helps choose languages. It generates commands in the browser and does not download models or transmit screen text.

## Linux: GTK interface

Example for Debian/Ubuntu with Python 3.11+ available:

```sh
sudo apt update
sudo apt install python3 python3-venv python3-gi python3-gi-cairo gir1.2-gtk-3.0 python3-pil tesseract-ocr
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python sozly.py setup --pair tr-en --both --dry-run
python sozly.py setup --pair tr-en --both
python sozly.py run
```

For KDE/Wayland capture, install your distribution's `spectacle` package. `libgtk-layer-shell0` is optional for GTK overlay placement. On wlroots, `grim` is used when available. Other Wayland desktops may need a portal-capable screenshot provider; the current GTK capture path does not implement every desktop portal. X11 can use Pillow's local screen capture. These packages are not bundled or installed by Sozly.

The GTK card has a ⚙ language/settings button. Select model languages, download only the desired direction or a checked language group, then choose the active direction. Source OCR is downloaded independently or as part of CLI/group setup. You can edit recognized text before translating. In the GTK window, **Ctrl+Shift+S** starts screen selection and **Ctrl+Enter** translates. An optional **Shortcut** tab can create a user-selected desktop shortcut where supported; it never takes over Ctrl+D automatically.

## Windows and macOS: portable interface

Follow [PORTABLE.md](PORTABLE.md) to install Python/Tesseract and grant capture permissions. From the complete Sozly folder, use one of these sequences.

Windows PowerShell / Command Prompt:

```text
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-portable.txt
.venv\Scripts\python sozly.py setup --pair tr-en --both --dry-run
.venv\Scripts\python sozly.py setup --pair tr-en --both
.venv\Scripts\python sozly.py run --ui portable
```

macOS:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-portable.txt
.venv/bin/python sozly.py setup --pair tr-en --both --dry-run
.venv/bin/python sozly.py setup --pair tr-en --both
.venv/bin/python sozly.py run --ui portable
```

On Windows/macOS `run` selects the portable interface by default. Linux users can also install `requirements-portable.txt` into their environment and use `run --ui portable`. The CLI does not install OS executables or grant screen permissions.

If Tesseract is not on PATH, set `TESSERACT_CMD` to its executable. For example, in Windows PowerShell:

```powershell
$env:TESSERACT_CMD = 'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

On macOS/Linux, an equivalent user-chosen path can be set with `export TESSERACT_CMD=/path/to/tesseract`. Do not paste another person's home-directory path.

## Choose any supported languages

The following examples assume the virtual environment is active. `python3` can replace `python` on macOS/Linux.

```sh
# Real names and codes from the bundled official catalog; no network request.
python sozly.py setup --list

# One direction, including OCR for the source language.
python sozly.py setup --pair tr-en

# Two directions and both source OCR languages.
python sozly.py setup --pair tr-en --both

# Multiple requested directions. Each --pair may use an English bridge.
python sozly.py setup --pair tr-fr --pair de-es --both --dry-run
python sozly.py setup --pair tr-fr --pair de-es --both

# All directions among your chosen languages, with a deduplicated English hub.
python sozly.py setup --languages tr,en,es,de --dry-run
python sozly.py setup --languages tr,en,es,de

# Equivalent short form for one pair; without arguments, an interactive prompt.
python sozly.py setup tr en

# Text-only setup; omit OCR downloads.
python sozly.py setup --pair en-es --no-ocr

# Explicit metadata refresh. It does not fetch every language model.
python sozly.py setup --refresh --list
```

`--pair` is repeatable. `--languages` accepts a comma-separated list of supported codes without a fixed small-language limit; it is naturally limited to languages in the catalog. Three or more selected languages use English as a translation hub. For example, `tr,en,es,de` needs **six physical directions**, rather than twelve pairwise packages. Selecting `tr,es,de` also uses English internally, but does **not** download English OCR because English was not selected as an input language. With two languages, direct packages are preferred; an English route is used when a direct pair is unavailable. Existing valid models are not downloaded again.

The first explicit pair, or the first two codes in `--languages`, becomes the default direction. Requested unavailable routes fail before any model is downloaded. `--dry-run` shows every physical package, source OCR language, missing direction, and intermediate-language route without a network request or settings/model write. It also suppresses `--refresh` while planning. English bridging performs two translations and can reduce quality.

Each selected direction is downloaded separately; the official catalog currently contains 50 languages and 100 direct directions. Package availability can change. The shipped snapshot is in `data/catalog.json`; the explicit refresh button/flag contacts the official Argos index. This is a language **translation** catalog, not an assertion that all model combinations are direct or equally accurate.

## Translate, inspect and remove

```sh
python sozly.py translate --source en --target es --text "Hello! How are you?"
python sozly.py models
python sozly.py settings
python sozly.py remove --pair en-es
python sozly.py run --capture
```

Omit `--source` and `--target` to use the saved direction. Both flags must be supplied together. Without `--text`, `translate` reads stdin. In a selected indirect direction, the engine automatically uses already installed A → English → B packages. It never downloads during translation. Removing a physical package can make several indirect directions unavailable; no unrelated package is automatically deleted.

## Local data and network behavior

Application identity: `io.github.emirhann46.Sozly`. Defaults follow the OS:

- Linux: configuration under `$XDG_CONFIG_HOME/io.github.emirhann46.Sozly` (normally `~/.config`), models/OCR under `$XDG_DATA_HOME/io.github.emirhann46.Sozly` (normally `~/.local/share`).
- Windows: configuration under `%APPDATA%\io.github.emirhann46.Sozly`, data under `%LOCALAPPDATA%\io.github.emirhann46.Sozly`.
- macOS: `~/Library/Application Support/io.github.emirhann46.Sozly/{config,data}`.

`SOZLY_CONFIG_HOME` and `SOZLY_DATA_HOME` override those complete application directories for testing or portable storage. They do not refer to the personal edition. Settings remember language choices; source/translated text and screenshots are not saved in application history. The Linux screenshot provider may use a temporary local PNG, deleted as soon as it is loaded. OCR sends pixels to local Tesseract over stdin.

Only explicit catalog/model/OCR operations use the network. Downloads are restricted to official HTTPS Argos and Tesseract sources; redirects are checked. Incomplete downloads use temporary staging and are removed after cancellation/failure. ZIP paths/symlinks are checked, executable code and unused Stanza data are not extracted, and archive/download size limits apply. Upstream SHA-256 is checked if supplied; the current Argos index does not publish hashes. Stored SHA-256 values detect later local corruption; they are not independent publisher signatures.

The source and tokenization engine run locally. Long text is split locally, without downloading a sentence splitter. Model quality varies; this compact utility does not perform context-aware dictionary lookup, medical/legal review, or human translation. [Third-party notices](THIRD_PARTY_NOTICES.md) explain dependency and model licensing separately from the original code's MIT license.

## Validation and troubleshooting

```sh
python -m unittest discover -s tests -v
python sozly.py setup --languages tr,en,es,de --dry-run
```

Model tests use the standard library. Layout tests require Pillow. Portable UI tests skip when PySide6 is unavailable. Linux verification included an actual official English→Spanish download, local SHA-256 verification, OCR-language download, persisted selection, and synthetic image OCR → local translation. `Hello! How are you?` produced `¡Hola! ¿Cómo estás?`. A real Turkish→English package was also downloaded into temporary isolated storage: the installed Turkish→English→Spanish route translated `Merhaba! Nasılsın?` to `¡Hola! ¿Cómo estás?`; both route planning and persisted indirect selection were checked. Temporary test models were removed. This is a smoke test, not a quality benchmark for all 50 languages. No native Windows/macOS test or signed binary distribution is claimed.

If `gi` is missing, use the distribution's PyGObject packages and create the GTK environment with `--system-site-packages`. If a platform has no compatible CTranslate2 wheel, choose a supported Python/CPU combination; do not treat a successful source download as a successful runtime installation. If OCR fails, check `TESSERACT_CMD`, the selected source OCR language and local capture permissions. An installed translation model alone does not install the Tesseract executable.
