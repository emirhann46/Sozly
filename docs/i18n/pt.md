# Sozly · Português

[🌐 50](README.md) · [English](../../README.md) · [Türkçe](../../README.tr.md)

O Sozly traduz o texto no ecrã, mesmo quando não é possível copiá-lo. Depois de descarregar os pacotes de idiomas, pode traduzir sem ligação à Internet.

![Sozly · English → Türkçe](../assets/sozly-demo.gif)

Clique numa palavra ou faça duplo clique numa frase. Arraste o ponteiro para baixo na mesma coluna para selecionar várias linhas.

Prima Esc para sair do modo de seleção.

**GTK** · <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> → **Ekrandan seç**

## Linux · GTK

Instale as dependências indicadas em [INSTALL.md](../../INSTALL.md). Na pasta do projeto, execute estes comandos para traduzir entre inglês e português nos dois sentidos.

```sh
python3 sozly.py setup --pair en-pt --both
python3 sozly.py run
```

[Windows / macOS · Preview](../../PORTABLE.md) · [MIT](../../LICENSE)

---

[Sugerir uma correção](https://github.com/emirhann46/Sozly/issues) · [AI · Review welcome](README.md#review)
