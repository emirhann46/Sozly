# Sozly · 한국어

[🌐 50](README.md) · [English](../../README.md) · [Türkçe](../../README.tr.md)

Sozly는 복사할 수 없는 화면 속 글자도 번역합니다. 언어 팩을 내려받은 뒤에는 인터넷 연결 없이 번역할 수 있습니다.

![Sozly · English → Türkçe](../assets/sozly-demo.gif)

단어를 선택하려면 한 번, 문장을 선택하려면 두 번 클릭하세요. 같은 단에서 아래로 드래그하면 여러 줄을 함께 선택할 수 있습니다.

Esc 키를 누르면 선택 모드가 종료됩니다.

**GTK** · <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>S</kbd> → **Ekrandan seç**

## Linux · GTK

[INSTALL.md](../../INSTALL.md)의 안내에 따라 필요한 프로그램을 설치하세요. 프로젝트 폴더에서 다음 명령을 실행하면 영어와 한국어를 양방향으로 번역할 수 있습니다.

```sh
python3 sozly.py setup --pair en-ko --both
python3 sozly.py run
```

[Windows / macOS · Preview](../../PORTABLE.md) · [MIT](../../LICENSE)

---

[수정 제안하기](https://github.com/emirhann46/Sozly/issues) · [AI · Review welcome](README.md#review)
