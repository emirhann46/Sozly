# Sozly · Magyar

[🌐 50](README.md) · [English](../../README.md) · [Türkçe](../../README.tr.md)

A Sozly akkor is lefordítja a képernyőn látható szöveget, ha azt nem lehet kimásolni. A nyelvi csomagok letöltése után internetkapcsolat nélkül is fordíthatsz.

![Sozly · English → Türkçe](../assets/sozly-demo.gif)

Egy szó kijelöléséhez kattints egyszer, egy mondatéhoz kétszer. Több sor kijelöléséhez húzd lefelé az egeret ugyanabban az oszlopban.

Az Esc billentyűvel kiléphetsz a kijelölési módból.

**GTK** · <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> → **Ekrandan seç**

## Linux · GTK

Telepítsd a szükséges programokat az [INSTALL.md](../../INSTALL.md) útmutató alapján. A projekt mappájában futtasd az alábbi parancsokat az angol és a magyar közötti kétirányú fordításhoz.

```sh
python3 sozly.py setup --pair en-hu --both
python3 sozly.py run
```

[Windows / macOS · Preview](../../PORTABLE.md) · [MIT](../../LICENSE)

---

[Javítás javaslata](https://github.com/emirhann46/Sozly/issues) · [AI · Review welcome](README.md#review)
