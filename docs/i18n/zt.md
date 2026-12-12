# Sozly · 繁體中文

[🌐 50](README.md) · [English](../../README.md) · [Türkçe](../../README.tr.md)

即使無法複製螢幕上的文字，也能用 Sozly 翻譯。下載語言套件後，即可離線翻譯。

![Sozly · English → Türkçe](../assets/sozly-demo.gif)

按一下選取一個詞，按兩下選取整句。按住滑鼠左鍵，在同一欄內向下拖曳即可選取多行。

按 Esc 離開選取模式。

**GTK** · <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> → **Ekrandan seç**

## Linux · GTK

依照 [INSTALL.md](../../INSTALL.md) 的說明安裝所需的軟體。在專案資料夾中執行以下指令，就能在英文與繁體中文之間雙向翻譯。

```sh
python3 sozly.py setup --pair en-zt --both
python3 sozly.py run
```

[Windows / macOS · Preview](../../PORTABLE.md) · [MIT](../../LICENSE)

---

[提出修正建議](https://github.com/emirhann46/Sozly/issues) · [AI · Review welcome](README.md#review)
