# Sozly · Русский

[🌐 50](README.md) · [English](../../README.md) · [Türkçe](../../README.tr.md)

Sozly переводит текст с экрана, даже если его нельзя скопировать. После загрузки языковых пакетов можно переводить без интернета.

![Sozly · English → Türkçe](../assets/sozly-demo.gif)

Щёлкните один раз, чтобы выделить слово, или дважды, чтобы выделить предложение. Для выбора нескольких строк зажмите кнопку мыши и ведите указатель вниз по одному столбцу.

Нажмите Esc, чтобы выйти из режима выделения.

**GTK** · <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> → **Ekrandan seç**

## Linux · GTK

Установите необходимые программы по инструкции в [INSTALL.md](../../INSTALL.md). Для перевода с английского на русский и обратно выполните эти команды в папке проекта.

```sh
python3 sozly.py setup --pair en-ru --both
python3 sozly.py run
```

[Windows / macOS · Preview](../../PORTABLE.md) · [MIT](../../LICENSE)

---

[Предложить исправление](https://github.com/emirhann46/Sozly/issues) · [AI · Review welcome](README.md#review)
