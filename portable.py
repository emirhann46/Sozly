"""Experimental desktop client for Windows and macOS. No global input hooks."""
from __future__ import annotations

import sys
from pathlib import Path
from dataclasses import dataclass
import threading
from PIL import Image
from PySide6.QtCore import QObject, QRect, Qt, QThreadPool, QTimer, Signal, Slot
from PySide6.QtGui import QColor, QCursor, QIcon, QImage, QKeySequence, QPainter, QPen, QShortcut
from PySide6.QtWidgets import (QApplication, QComboBox, QFrame, QHBoxLayout, QLabel,
    QPlainTextEdit, QProgressBar, QPushButton, QVBoxLayout, QWidget, QTabWidget,
    QListWidget, QListWidgetItem, QLineEdit, QSizePolicy)

from community_models import Manager, ModelError
from portable_shortcuts import Shortcuts
from language_labels import tr_name, turkish_languages
from layout import Line, drag, hit, highlight_rects, scan, scan_region, sentence, span

STYLE = """
QWidget { background: #f6f8fd; color: #172342; font-size: 14px; }
QLabel { background: transparent; }
#title { font-weight: 700; font-size: 23px; }
#direction { font-weight: 600; color: #123f42; font-size: 16px; }
#muted { color: #4e6081; font-size: 13px; }
#status { border-radius: 14px; background: #182749; color: white; padding: 8px 16px; }
QFrame#card { background: #f6f8fd; border: 1px solid #d5ddee; border-radius: 16px; }
QComboBox, QPlainTextEdit { border: 1px solid #ced7e8; background: white; border-radius: 8px; padding: 7px; }
QPlainTextEdit:focus, QComboBox:focus { border-color: #445ba8; }
QPushButton { background: #e3e9fa; color: #283d78; font-weight: 600; padding: 9px 13px; border-radius: 8px; }
QPushButton:hover { background: #d0ddfb; }
QPushButton#primary { background: #3653a2; color: white; }
QPushButton#primary:hover { background: #2d468d; }
QPushButton:disabled { background: #edf0f5; color: #7b849e; }
QPlainTextEdit#answer { background: #e8f5f1; color: #13574d; border: 0; font-size: 17px; }
QToolTip { background: #182749; color: white; }
"""


def label(text, name=''):
    obj = QLabel()
    obj.setTextFormat(Qt.PlainText)
    obj.setObjectName(name)
    obj.setWordWrap(True)
    obj.setText(text)
    return obj


def button(text, callback, primary=False):
    obj = QPushButton(text)
    if primary:
        obj.setObjectName('primary')
    obj.clicked.connect(callback)
    return obj


class Tasks(QObject):
    """Keep model loading and OCR off the GUI thread."""
    ready = Signal(object, object)
    progress = Signal(int)

    def __init__(self, parent):
        super().__init__(parent)
        self.ready.connect(self.deliver, Qt.QueuedConnection)

    @Slot(object, object)
    def deliver(self, callback, result):
        callback(result)

    def run(self, work, callback):
        def compute():
            try:
                result = work()
            except Exception as exc:
                result = exc
            self.ready.emit(callback, result)
        QThreadPool.globalInstance().start(compute)


def pixels(pixmap):
    image = pixmap.toImage().convertToFormat(QImage.Format_RGB888)
    if image.isNull():
        raise ModelError('Ekran alınamadı. Ekran kaydı iznini kontrol edin.')
    return Image.frombytes('RGB', (image.width(), image.height()), bytes(image.constBits()),
                           'raw', 'RGB', image.bytesPerLine(), 1)


def card_position(region, width, height, screen_width, screen_height):
    left, top, right, bottom = region
    x, y = right + 100, top - 12
    if x + width > screen_width - 12:
        x = left - 100 - width
    if x < 12:
        x = screen_width - width - 12
        if bottom + height + 20 <= screen_height:
            y = bottom + 12
        elif top >= height + 20:
            y = top - height - 12
    return max(8, int(x)), max(8, min(int(y), screen_height - height - 8))


class DirectionLabel(QLabel):
    """Retain both endpoints on a single line, even for long language names."""
    def __init__(self, pair):
        super().__init__()
        self.setTextFormat(Qt.PlainText)
        self.setWordWrap(False)
        self.setObjectName('direction')
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.setToolTip(pair.label)
        self.setAccessibleName(pair.label)
        parts = pair.label.split(' → ')
        short = [pair.source.upper(), pair.target.upper()]
        if len(parts) == 3:
            short.insert(1, 'EN')
        self.captions = [pair.label, ' → '.join(short)]
        self.setText(pair.label)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        metrics = self.fontMetrics()
        width = self.contentsRect().width()
        full, compact = self.captions
        caption = full if metrics.horizontalAdvance(full) <= width else compact
        self.setText(metrics.elidedText(caption, Qt.ElideMiddle, width))


class Editor(QPlainTextEdit):
    accepted = Signal()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter) and not event.modifiers() & Qt.ShiftModifier:
            self.accepted.emit()
        else:
            super().keyPressEvent(event)


class Overlay(QWidget):
    def __init__(self, launcher, screen, frame, ocr, pair):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.owner, self.tasks = launcher, launcher.tasks
        self.frame, self.image = frame, pixels(frame)
        self.pair, self.ocr = pair, ocr
        self.setScreen(screen)
        self.setGeometry(screen.geometry())
        self.setMouseTracking(True)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.closed = False
        self.revision = 0
        self.rows, self.selected = [], []
        self.hover = self.start = self.region = None
        self.dragging = False
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(300)
        self.timer.timeout.connect(self.translate)
        self.exit_key = QShortcut(QKeySequence('Esc'), self)
        self.exit_key.activated.connect(self.close)
        self.tip = label('Ekrandaki metin okunuyor…', 'status')
        self.tip.setParent(self)
        self.tip.setWordWrap(False)
        self.tip.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.make_card()
        self.tasks.run(lambda: scan(self.image, **ocr), self.recognized)

    def make_card(self):
        self.card = QFrame(self)
        self.card.setObjectName('card')
        layout = QVBoxLayout(self.card)
        layout.setContentsMargins(16, 16, 16, 16)
        top = QHBoxLayout()
        mark = QLabel()
        mark.setAccessibleName('Sozly')
        icon = QIcon(str(Path(__file__).resolve().parent / 'docs/assets/mark.svg'))
        if icon.isNull():
            mark.setText('Sozly')
        else:
            mark.setPixmap(icon.pixmap(30, 30))
        top.addWidget(mark)
        self.direction_label = DirectionLabel(self.pair)
        top.addWidget(self.direction_label, 1)
        top.addWidget(button('Diller', self.languages))
        layout.addLayout(top)
        self.editor = Editor()
        self.editor.setAccessibleName('Düzenlenebilir kaynak metin')
        self.editor.setPlaceholderText('Metni düzenleyin')
        self.editor.textChanged.connect(self.changed)
        self.editor.accepted.connect(self.translate)
        layout.addWidget(self.editor)
        layout.addWidget(label('Yazdıkça çevrilir. Enter ile hemen çevirin.', 'muted'))
        self.answer = QPlainTextEdit()
        self.answer.setReadOnly(True)
        self.answer.setObjectName('answer')
        self.answer.setAccessibleName('Çeviri')
        layout.addWidget(self.answer)
        self.copy = button('Çeviriyi kopyala', self.copy_answer, True)
        layout.addWidget(self.copy)
        self.card.hide()

    def copy_answer(self):
        QApplication.clipboard().setText(self.answer.toPlainText())
        self.copy.setText('Kopyalandı')

    def changed(self):
        self.timer.stop()
        self.revision += 1
        self.copy.setEnabled(False)
        self.copy.setText('Çeviriyi kopyala')
        self.answer.clear()
        self.answer.setPlaceholderText('')
        if self.editor.toPlainText().strip():
            self.timer.start()

    def translate(self):
        self.timer.stop()
        text = self.editor.toPlainText().strip()
        if not text:
            return
        self.revision += 1
        revision = self.revision
        self.answer.setPlaceholderText('Çevriliyor…')

        def work():
            if not self.closed and revision == self.revision:
                return self.owner.manager.translate(text, self.pair.source, self.pair.target)

        def done(value):
            if self.closed or revision != self.revision:
                return
            self.answer.setPlaceholderText('')
            self.answer.setPlainText(str(value))
            self.copy.setEnabled(bool(value) and not isinstance(value, Exception))

        self.tasks.run(work, done)

    def recognized(self, rows):
        if self.closed:
            return
        self.rows = rows if isinstance(rows, list) else []
        if not self.region:
            self.message('Tek tık kelime  ·  Çift tık cümle  ·  Satır sonuna tıklayın  ·  Shift ile alan seçin'
                         if self.rows else 'Yazı bulunamadı. Okumak istediğiniz alanı sürükleyerek seçin.')

    def message(self, text):
        self.tip.setText(text + '    ·    Esc')
        self.tip.adjustSize()
        self.tip.move(max(6, (self.width() - self.tip.width()) // 2), self.height() - self.tip.height() - 16)
        self.update()

    def showEvent(self, event):
        self.message('Ekrandaki metin okunuyor…')
        super().showEvent(event)

    def languages(self):
        self.owner.one_shot = False
        self.close()

    def closeEvent(self, event):
        self.closed = True
        self.timer.stop()
        self.owner.overlay = None
        if self.owner.one_shot:
            QApplication.quit()
            super().closeEvent(event)
            return
        self.owner.show()
        self.owner.raise_()
        self.owner.activateWindow()
        super().closeEvent(event)

    def point(self, event):
        pos = event.position()
        return (round(pos.x() * self.image.width / self.width()),
                round(pos.y() * self.image.height / self.height()))

    def rectangle(self, x, y, right, bottom):
        sx, sy = self.width() / self.image.width, self.height() / self.image.height
        # Transform *edges*, not dimensions. Otherwise fractional DPR can move
        # the last painted pixel one row away from its corresponding glyph.
        x1, x2 = sorted((round(x*sx), round(right*sx)))
        y1, y2 = sorted((round(y*sy), round(bottom*sy)))
        return QRect(x1, y1, x2-x1, y2-y1)

    def paintEvent(self, event):
        p = QPainter(self)
        p.drawPixmap(self.rect(), self.frame)
        p.fillRect(self.rect(), QColor(12, 24, 60, 52))
        p.setRenderHint(QPainter.Antialiasing)
        selected = []
        for active, items in ((True, self.selected), (False, [self.hover] if self.hover else [])):
            for x, y, width, height in highlight_rects(items):
                rect = self.rectangle(x, y, x+width, y+height)
                if active:
                    selected.append(rect)
                elif any(rect.intersects(r) for r in selected):
                    continue
                # Restore contrast before tinting the full line band. The
                # accent is drawn in the padding, clear of the descenders.
                rect.adjust(-2, -2, 2, 2)
                p.save()
                p.setClipRect(rect)
                p.drawPixmap(self.rect(), self.frame)
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(255, 193, 48, 78 if active else 48))
                p.drawRoundedRect(rect, 3, 3)
                p.fillRect(rect.left()+1, rect.bottom()-1, rect.width()-2, 2, QColor('#de9518' if active else '#edae38'))
                p.restore()
        if self.region:
            p.setPen(QPen(QColor('#435fc2'), 2))
            p.drawRect(self.rectangle(*self.region))
        p.end()

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton or (self.card.isVisible() and self.card.geometry().contains(event.pos())):
            return
        self.revision += 1
        self.timer.stop()
        self.card.hide()
        self.hover = self.region = None
        self.dragging = False
        x, y = self.start = self.point(event)
        self.row, self.item = hit(self.rows, x, y)
        if event.modifiers() & Qt.ShiftModifier:
            self.item = None
        self.selected = [self.item] if self.item else []
        self.update()

    def mouseDoubleClickEvent(self, event):
        self.mousePressEvent(event)
        if self.start and self.item and not isinstance(self.item, Line):
            self.selected = sentence(self.rows, self.row, self.item)
            self.update()

    def mouseMoveEvent(self, event):
        x, y = self.point(event)
        if not self.start:
            self.hover = hit(self.rows, x, y)[1]
        elif not self.item:
            self.region = (*self.start, x, y)
        elif (self.dragging or abs(x - self.start[0]) * self.width() > 6*self.image.width
              or abs(y - self.start[1]) * self.height() > 6*self.image.height):
            self.dragging = True
            self.selected = (drag(self.rows, self.row, y) if isinstance(self.item, Line)
                             else span(self.rows, self.row, self.item, x, y))
        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.LeftButton or not self.start:
            return
        self.mouseMoveEvent(event)
        self.start = None
        if not self.region:
            self.display(self.selected)
            return
        region = self.region
        rect = self.rectangle(*region)
        if min(rect.width(), rect.height()) < 7:
            self.region = None
            self.update()
            return
        self.message('Seçili alan okunuyor…')
        revision = self.revision

        def done(rows):
            if not self.closed and revision == self.revision:
                self.region = None
                self.display(rows if isinstance(rows, list) else [])

        self.tasks.run(lambda: scan_region(self.image, *region, **self.ocr), done)

    def display(self, rows):
        self.selected = rows
        if not rows:
            self.update()
            self.message('Bu alanda metin bulunamadı. Shift ile yeniden seçin.')
            return
        self.message('Başka bir metin seçebilir veya düzenleyebilirsiniz.')
        rect = self.rectangle(min(w.x for w in rows), min(w.y for w in rows),
                              max(w.right for w in rows), max(w.y+w.h for w in rows))
        width, height = min(428, self.width()-20), min(372, self.height()-40)
        x, y = card_position(rect.getCoords(), width, height, self.width(), self.height())
        self.card.setGeometry(x, y, width, height)
        self.editor.setPlainText(' '.join(w.text for w in rows))
        self.card.show()
        self.card.raise_()
        self.translate()
        self.update()


@dataclass
class Direction:
    source: str
    target: str
    label: str

    @property
    def key(self):
        return self.source + '-' + self.target


class Launcher(QWidget):
    def __init__(self, manager, one_shot=False):
        super().__init__()
        self.manager, self.one_shot = manager, one_shot
        self.tasks = Tasks(self)
        self.overlay = self.cancel = None
        self.setWindowTitle('Sozly • Masaüstü önizlemesi')
        self.setMinimumWidth(495)
        self.resize(560, 565)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(22, 18, 22, 18)
        outer.addWidget(label('Sozly', 'title'))
        outer.addWidget(label('Yerel ekran çevirisi   ·   Masaüstü önizlemesi', 'muted'))
        self.tabs = QTabWidget()
        outer.addWidget(self.tabs)
        page = QWidget()
        self.tabs.addTab(page, 'Çeviri')
        layout = QVBoxLayout(page)
        layout.setSpacing(12)
        row = QHBoxLayout()
        self.source, self.target = QComboBox(), QComboBox()
        for title, field in [('Kaynak dil', self.source), ('Çeviri dili', self.target)]:
            field.setAccessibleName(title)
            group = QVBoxLayout()
            group.addWidget(label(title, 'muted'))
            group.addWidget(field)
            row.addLayout(group, 1)
        layout.addLayout(row)
        self.names = dict(turkish_languages(manager.languages()))
        for code, name in self.names.items():
            if any(p.source == code for p in manager.pairs.values()):
                self.source.addItem(f'{name} ({code})', code)
        self.source.setCurrentIndex(max(0, self.source.findData(manager.settings['source'])))
        self.source.currentIndexChanged.connect(self.refresh_targets)
        self.target.currentIndexChanged.connect(self.status)
        downloads = QHBoxLayout()
        self.model = button('Çeviri modeli indir', lambda: self.download('pair'))
        self.ocr = button('Kaynak OCR indir', lambda: self.download('ocr'))
        downloads.addWidget(self.model)
        downloads.addWidget(self.ocr)
        layout.addLayout(downloads)
        self.info = label('', 'muted')
        self.info.setMinimumHeight(48)
        layout.addWidget(self.info)
        layout.addStretch()
        self.start = button('Ekrandaki metni seç', self.capture, True)
        layout.addWidget(self.start)
        self.key_hint = label('Seçimden çıkmak için Esc', 'muted')
        layout.addWidget(self.key_hint)
        self.packages_tab()
        self.shortcuts = Shortcuts(self, one_shot)
        self.tabs.addTab(self.shortcuts, 'Kısayol')
        self.tabs.currentChanged.connect(self.change_tab)
        self.progress = QProgressBar()
        self.progress.hide()
        self.tasks.progress.connect(self.progress.setValue, Qt.QueuedConnection)
        outer.addWidget(self.progress)
        self.stop = button('İndirmeyi iptal et', self.stop_download)
        self.stop.hide()
        outer.addWidget(self.stop)
        self.refresh_targets()

    def change_tab(self, index):
        self.shortcuts.local.setEnabled(index == 0 and getattr(self.shortcuts, 'mode', '') == 'local')

    def nativeEvent(self, event_type, message):
        shortcuts = getattr(self, 'shortcuts', None)
        if shortcuts and shortcuts.matches(message):
            if self.tabs.currentIndex() != 2:
                QTimer.singleShot(0, self.capture)
            return True, 0
        return super().nativeEvent(event_type, message)

    def packages_tab(self):
        page = QWidget()
        self.tabs.addTab(page, 'Dil paketleri')
        layout = QVBoxLayout(page)
        layout.addWidget(label('En az iki dil seçin. Üç veya daha fazla dilde İngilizce ara dil olarak kullanılır.', 'muted'))
        search = QLineEdit()
        search.setPlaceholderText('Dil adı veya dil kodu ara')
        search.setAccessibleName('Dil ara')
        layout.addWidget(search)
        self.package_list = QListWidget()
        self.package_list.setAccessibleName('İndirilecek diller')
        self.items = {}
        checked = self.manager.settings.get('languages') or [self.manager.settings['source'], self.manager.settings['target']]
        for code, name in self.names.items():
            item = QListWidgetItem(f'{name} ({code})', self.package_list)
            item.setCheckState(Qt.Checked if code in checked else Qt.Unchecked)
            self.items[code] = item
        layout.addWidget(self.package_list)
        def filter_languages(query):
            visible = dict(turkish_languages(self.manager.languages(), query))
            for code, item in self.items.items():
                item.setHidden(code not in visible)
        search.textChanged.connect(filter_languages)
        self.summary = label('', 'muted')
        layout.addWidget(self.summary)
        self.install_many = button('Seçilen dilleri indir', lambda: self.download('many'), True)
        layout.addWidget(self.install_many)
        self.package_list.itemChanged.connect(self.plan_languages)
        self.plan_languages()

    def plan_languages(self):
        selected = [code for code, item in self.items.items() if item.checkState() == Qt.Checked]
        self.bundle = None
        if len(selected) >= 2:
            plan = self.manager.plan(languages=selected)
            if plan['unavailable']:
                message = 'Bu dil grubunda desteklenmeyen yönler var.'
            else:
                self.bundle = plan
                count = sum(not self.manager.installed(p.source, p.target) for p in plan['models'])
                message = f"{len(selected)} dil   ·   {count} eksik çeviri modeli   ·   {len(plan['ocr'])} OCR dili kontrol edilecek."
        else:
            message = 'İki veya daha fazla dil işaretleyin.'
        self.summary.setText(message)
        self.install_many.setEnabled(bool(self.bundle))

    def refresh_targets(self):
        target = self.target.currentData() or self.manager.settings['target']
        source = self.source.currentData()
        self.target.blockSignals(True)
        self.target.clear()
        for code, name in self.names.items():
            if code == source or not self.manager.route(source, code, installed_only=False):
                continue
            ready = '✓ ' if self.manager.can_translate(source, code) else ''
            self.target.addItem(f'{ready}{name} ({code})', code)
        self.target.setCurrentIndex(max(0, self.target.findData(target)))
        self.target.blockSignals(False)
        self.status()

    def pair(self):
        a, b = self.source.currentData(), self.target.currentData()
        path = self.manager.route(a,b) or self.manager.route(a,b,installed_only=False)
        return Direction(a,b,' → '.join(self.names[c] for c in path))

    def status(self):
        pair = self.pair()
        installed = self.manager.can_translate(pair.source, pair.target)
        self.model.setText('Model hazır' if installed else 'Çeviri modeli indir')
        self.model.setEnabled(not installed)
        route = self.manager.route(pair.source, pair.target) or self.manager.route(pair.source, pair.target, installed_only=False)
        message = 'İngilizce üzerinden iki adımda çevrilir.' if len(route)==3 else 'Doğrudan çeviri.'
        self.info.setText(message + (' Metin cihazda işlenir.' if installed else ' Gerekli model dosyalarını indirin.'))
        self.start.setEnabled(installed)

    def stop_download(self):
        if self.cancel:
            self.cancel.set()

    def download(self, kind):
        pair = self.pair()
        plan = self.bundle if kind == 'many' else self.manager.plan(pairs=[(pair.source, pair.target)])
        if not plan or plan['unavailable']:
            return
        self.cancel = threading.Event()
        self.stop.show()
        self.progress.setValue(0)
        self.progress.show()
        self.tabs.setEnabled(False)
        message = self.summary if kind == 'many' else self.info
        message.setText('Paketler kontrol ediliyor ve eksikler indiriliyor…')

        def progress(done, total):
            if total:
                self.tasks.progress.emit(min(100, int(done * 100 / total)))

        def work():
            if kind != 'ocr':
                for model in plan['models']:
                    a,b = model.source, model.target
                    if self.cancel.is_set():
                        return
                    if not self.manager.installed(a,b):
                        self.manager.install(a,b,progress=progress,cancel=self.cancel)
            if kind != 'pair':
                for code in plan['ocr']:
                    if self.cancel.is_set():
                        return
                    if not self.manager.ocr_installed(code):
                        self.manager.install_ocr(code,progress=progress,cancel=self.cancel)
            if kind == 'many' and not self.cancel.is_set():
                self.manager.remember_languages(plan['ocr'])

        def done(result):
            stopped = self.cancel.is_set()
            self.cancel = None
            self.stop.hide()
            self.progress.hide()
            self.tabs.setEnabled(True)
            self.refresh_targets()
            self.plan_languages()
            message.setText(str(result) if isinstance(result, Exception) else
                            ('İndirme iptal edildi.' if stopped else 'Paketler hazır. Çeviri sekmesinden yön seçin.'))

        self.tasks.run(work, done)

    def capture(self):
        if self.cancel or not self.isVisible() or self.overlay:
            return
        try:
            pair = self.pair()
            self.manager.select(pair.source, pair.target)
            ocr = self.manager.ocr_spec(pair.source)
        except (OSError, ModelError) as exc:
            self.info.setText(str(exc))
            return
        screen = QApplication.screenAt(QCursor.pos()) or self.screen()
        self.hide()

        def grab():
            try:
                frame = screen.grabWindow(0)
                self.overlay = Overlay(self, screen, frame, ocr, pair)
                self.overlay.show()
                self.overlay.raise_()
                self.overlay.activateWindow()
            except Exception as exc:
                self.overlay = None
                self.info.setText(str(exc))
                self.show()
        QTimer.singleShot(350, grab)

    def closeEvent(self, event):
        if self.cancel:
            self.cancel.set()
        self.shortcuts.release()
        QApplication.quit()
        super().closeEvent(event)


def main(capture=False):
    app = QApplication(sys.argv[:1])
    app.setApplicationName('Sozly')
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(STYLE)
    launcher = Launcher(Manager(), one_shot=capture)
    launcher.show()
    if capture:
        QTimer.singleShot(0,launcher.capture)
    return app.exec()


if __name__ == '__main__':
    sys.exit(main(capture='--capture' in sys.argv[1:]))
