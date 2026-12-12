# Sozly · 简体中文

[🌐 50](README.md) · [English](../../README.md) · [Türkçe](../../README.tr.md)

即使无法复制屏幕上的文字，也可以用 Sozly 翻译。下载语言包后，无需联网即可翻译。

![Sozly · English → Türkçe](../assets/sozly-demo.gif)

单击选中一个词，双击选中整个句子。按住鼠标左键，在同一栏内向下拖动即可选中多行。

按 Esc 退出选择模式。

**GTK** · <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> → **Ekrandan seç**

## Linux · GTK

按 [INSTALL.md](../../INSTALL.md) 中的说明安装依赖项。在项目文件夹中运行以下命令，即可在英语和简体中文之间双向翻译。

```sh
python3 sozly.py setup --pair en-zh --both
python3 sozly.py run
```

[Windows / macOS · Preview](../../PORTABLE.md) · [MIT](../../LICENSE)

---

[建议修改](https://github.com/emirhann46/Sozly/issues) · [AI · Review welcome](README.md#review)
