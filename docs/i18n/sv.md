# Sozly · Svenska

[🌐 50](README.md) · [English](../../README.md) · [Türkçe](../../README.tr.md)

Sozly översätter text på skärmen även när du inte kan kopiera den. När du har laddat ner språkpaketen kan du översätta utan internetanslutning.

![Sozly · English → Türkçe](../assets/sozly-demo.gif)

Klicka på ett ord eller dubbelklicka på en mening. Dra pekaren nedåt i samma kolumn för att markera flera rader.

Tryck på Esc för att lämna markeringsläget.

**GTK** · <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> → **Ekrandan seç**

## Linux · GTK

Installera de program som behövs enligt [INSTALL.md](../../INSTALL.md). Kör följande kommandon i projektmappen för att översätta mellan engelska och svenska i båda riktningarna.

```sh
python3 sozly.py setup --pair en-sv --both
python3 sozly.py run
```

[Windows / macOS · Preview](../../PORTABLE.md) · [MIT](../../LICENSE)

---

[Föreslå en rättelse](https://github.com/emirhann46/Sozly/issues) · [AI · Review welcome](README.md#review)
