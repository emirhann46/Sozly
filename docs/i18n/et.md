# Sozly · Eesti

[🌐 50](README.md) · [English](../../README.md) · [Türkçe](../../README.tr.md)

Sozly tõlgib ekraanil olevat teksti ka siis, kui seda ei saa kopeerida. Pärast keelepakettide allalaadimist saad tõlkida ilma internetiühenduseta.

![Sozly · English → Türkçe](../assets/sozly-demo.gif)

Sõna valimiseks klõpsa sellel, lause valimiseks tee topeltklõps. Mitme rea valimiseks lohista kursorit samas veerus allapoole.

Valikurežiimist väljumiseks vajuta Esc.

**GTK** · <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> → **Ekrandan seç**

## Linux · GTK

Paigalda vajalikud programmid juhendi [INSTALL.md](../../INSTALL.md) järgi. Tõlkimiseks inglise keelest eesti keelde ja vastupidi käivita projekti kaustas järgmised käsud.

```sh
python3 sozly.py setup --pair en-et --both
python3 sozly.py run
```

[Windows / macOS · Preview](../../PORTABLE.md) · [MIT](../../LICENSE)

---

[Soovita parandust](https://github.com/emirhann46/Sozly/issues) · [AI · Review welcome](README.md#review)
