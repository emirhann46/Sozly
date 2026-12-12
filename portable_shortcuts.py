"""Local Qt shortcuts and explicit, session-only Windows hotkey registration."""
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QComboBox, QHBoxLayout, QKeySequenceEdit,
                               QLabel, QPushButton, QVBoxLayout, QWidget)

DEFAULT = 'Ctrl+Shift+D' if sys.platform == 'darwin' else 'Ctrl+Alt+D'
NATIVE = QKeySequence.SequenceFormat.NativeText
PORTABLE = QKeySequence.SequenceFormat.PortableText


def validate(sequence, system=False):
    text = sequence.toString(PORTABLE)
    if sequence.count() != 1 or not re.fullmatch(r'(?:Ctrl\+)?(?:Alt\+)?(?:Shift\+)?[A-Z0-9]', text):
        raise ValueError('Tek bir harf veya rakam ile değiştirici tuşlar seçin.')
    parts = text.split('+')
    mods, key = set(parts[:-1]), parts[-1]
    if 'Ctrl' not in mods or (system and len(mods) < 2):
        raise ValueError('Ctrl (Mac’te ⌘) ekleyin. Sistem genelinde ayrıca Alt veya Shift gerekir.')
    if (mods == {'Ctrl'} and key in 'ACFNPQRSTVWXZ') or text in {
            'Ctrl+Shift+Q', 'Ctrl+Shift+T', 'Ctrl+Shift+W', 'Ctrl+Shift+Z',
            'Ctrl+Alt+Q', 'Ctrl+Alt+T', 'Ctrl+Shift+3', 'Ctrl+Shift+4', 'Ctrl+Shift+5'}:
        raise ValueError('Yaygın bir sistem veya düzenleme kısayoluyla çakışıyor.')
    return text


class Shortcuts(QWidget):
    def __init__(self, launcher, one_shot=False):
        super().__init__()
        self.owner = launcher
        self.path = launcher.manager.config_dir / 'portable-shortcut.json'
        self.windows_id = None
        self.local = QShortcut(launcher)
        self.local.activated.connect(launcher.capture)
        self.local.activatedAmbiguously.connect(lambda: self.note.setText('Bu kısayol pencerede başka bir işleve atanmış.'))
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel('Ekran seçimini başlat'))
        self.scope = QComboBox()
        self.scope.setAccessibleName('Kısayol kapsamı')
        self.scope.addItem('Yalnızca Sozly penceresinde', 'local')
        if sys.platform == 'win32':
            self.scope.addItem('Windows genelinde, Sozly açıkken', 'global')
        self.scope.addItem('Kapalı', 'off')
        layout.addWidget(self.scope)
        self.editor = QKeySequenceEdit()
        self.editor.setMaximumSequenceLength(1)
        self.editor.setAccessibleName('Yeni kısayola basın')
        layout.addWidget(self.editor)
        row = QHBoxLayout()
        save = QPushButton('Kaydet')
        save.clicked.connect(lambda: self.apply(True))
        reset = QPushButton('Varsayılana dön')
        reset.clicked.connect(self.reset)
        row.addWidget(save)
        row.addWidget(reset)
        layout.addLayout(row)
        self.note = QLabel()
        self.note.setWordWrap(True)
        layout.addWidget(self.note)
        layout.addStretch()
        info = QLabel('Sistem kısayolu için doğrudan yakalama komutunu kopyalayabilirsiniz. Ayrıntılar PORTABLE.md dosyasında.')
        info.setWordWrap(True)
        layout.addWidget(info)
        copy = QPushButton('Yakalama komutunu kopyala')
        copy.clicked.connect(self.copy_command)
        layout.addWidget(copy)
        self.scope.currentIndexChanged.connect(lambda: self.editor.setEnabled(self.scope.currentData() != 'off'))
        self.editor.setKeySequence(QKeySequence(DEFAULT))
        if one_shot:
            self.local.setEnabled(False)
            return
        try:
            settings = json.loads(self.path.read_text(encoding='utf-8'))
            index = self.scope.findData(settings['scope'])
            if index >= 0:
                self.scope.setCurrentIndex(index)
                self.editor.setKeySequence(QKeySequence(settings['key'], PORTABLE))
        except (OSError, ValueError, TypeError, KeyError):
            pass
        self.apply(False)

    def copy_command(self):
        args = [sys.executable, str(Path(__file__).with_name('portable.py').resolve()), '--capture']
        command = subprocess.list2cmdline(args) if sys.platform == 'win32' else shlex.join(args)
        if sys.platform == 'darwin':
            command = 'PATH="/opt/homebrew/bin:/usr/local/bin:$PATH" ' + command
        QApplication.clipboard().setText(command)
        self.note.setText('Komut kopyalandı. Sistem ayarlarından bir kısayola bağlayabilirsiniz.')

    def reset(self):
        self.scope.setCurrentIndex(0)
        self.editor.setKeySequence(QKeySequence(DEFAULT))
        self.apply(True)

    def apply(self, persist):
        mode = self.scope.currentData()
        try:
            text = validate(self.editor.keySequence(), mode == 'global') if mode != 'off' else DEFAULT
        except ValueError as exc:
            self.note.setText(str(exc))
            return
        if mode == 'global':
            if not self.register_windows(text):
                self.note.setText('Windows kısayolu kaydedemedi. Başka bir uygulama kullanıyor olabilir. Farklı bir tuş deneyin.')
                return
        else:
            self.release()
        self.local.setKey(QKeySequence(text))
        self.local.setEnabled(mode == 'local' and self.owner.tabs.currentIndex() == 0)
        self.mode = mode
        key = QKeySequence(text).toString(NATIVE)
        prefix = 'Windows genelinde' if mode == 'global' else 'Bu pencere etkinken'
        shown = 'Kısayol kapalı' if mode == 'off' else f'{prefix}   {key}'
        self.note.setText(shown)
        self.owner.key_hint.setText(shown + '   ·   Seçimden çıkmak için Esc')
        if persist:
            try:
                self.path.parent.mkdir(exist_ok=True, parents=True)
                temp = self.path.with_suffix('.tmp')
                temp.write_text(json.dumps({'scope': mode, 'key': text}), encoding='utf-8')
                temp.replace(self.path)
            except OSError:
                self.note.setText('Kısayol yalnız bu oturumda etkin. Ayarlar dosyasına yazılamadı.')

    def register_windows(self, text):
        # Reserve the new shortcut before releasing the previous one.
        if self.windows_id and text == self.windows_key:
            return True
        import ctypes
        from ctypes import wintypes
        user = ctypes.WinDLL('user32', use_last_error=True)
        user.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
        user.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
        hwnd = int(self.owner.winId())
        identifier = 0x351 if self.windows_id != 0x351 else 0x352
        modifiers = 0x4000 | 2 | int('Alt+' in text) | (4 if 'Shift+' in text else 0)
        if not user.RegisterHotKey(hwnd, identifier, modifiers, ord(text[-1])):
            return False
        self.release()
        self.windows_id, self.windows_key = identifier, text
        self.user, self.hwnd = user, hwnd
        return True

    def release(self):
        if self.windows_id:
            self.user.UnregisterHotKey(self.hwnd, self.windows_id)
            self.windows_id = None

    def matches(self, message):
        if not self.windows_id:
            return False
        from ctypes.wintypes import MSG
        event = MSG.from_address(int(message))
        return event.message == 0x0312 and event.wParam == self.windows_id
