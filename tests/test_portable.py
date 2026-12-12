"""No desktop capture or downloads. Run with requirements-portable.txt."""
import importlib.util
import os
import tempfile
import unittest

qt = importlib.util.find_spec('PySide6.QtWidgets') if importlib.util.find_spec('PySide6') else None


@unittest.skipUnless(qt, 'Requires PySide6-Essentials')
class PortableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
        import portable
        cls.ui = portable
        cls.app = portable.QApplication.instance() or portable.QApplication([])

    def test_pair_picker_and_disabled_launch(self):
        with tempfile.TemporaryDirectory() as root:
            manager = self.ui.Manager(config_home=root, data_home=root)
            launcher = self.ui.Launcher(manager)
            for index in range(launcher.source.count()):
                launcher.source.setCurrentIndex(index)
                source = launcher.source.currentData()
                supported = {c for c, _ in manager.languages() if c != source and manager.route(source, c, installed_only=False)}
                self.assertEqual(supported, {launcher.target.itemData(i) for i in range(launcher.target.count())})
                self.assertFalse(launcher.start.isEnabled())
            launcher.deleteLater()

    def test_position_and_high_dpi_pixels(self):
        from PySide6.QtGui import QPixmap
        image = QPixmap(73, 38)
        image.fill(self.ui.QColor('#336699'))
        image.setDevicePixelRatio(2.0)
        pixels = self.ui.pixels(image)
        self.assertEqual(pixels.size, (73, 38))
        self.assertEqual(pixels.getpixel((72, 37)), (51, 102, 153))
        for left in range(0, 1450, 30):
            x, y = self.ui.card_position((left, 800, left + 75, 840), 420, 350, 1536, 864)
            self.assertGreaterEqual(x, 0)
            self.assertLessEqual(x + 420, 1536)
            self.assertLessEqual(y + 350, 864)

    def test_shortcuts_and_seven_languages(self):
        from portable_shortcuts import validate, DEFAULT
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QKeySequence
        from unittest.mock import patch
        for key in ('Ctrl+X','Ctrl+W','Alt+F4','Ctrl+Alt+Delete','Meta+D','D','Esc','Enter'):
            with self.assertRaises(ValueError):
                validate(QKeySequence(key))
        with self.assertRaises(ValueError):
            validate(QKeySequence('Ctrl+D'), True)
        self.assertEqual(validate(QKeySequence('Ctrl+Alt+D'),True),'Ctrl+Alt+D')
        with tempfile.TemporaryDirectory() as root:
            manager = self.ui.Manager(config_home=root, data_home=root)
            launcher = self.ui.Launcher(manager)
            settings = launcher.shortcuts
            settings.editor.setKeySequence(QKeySequence('Ctrl+Shift+G'))
            settings.apply(True)
            self.assertEqual(settings.local.key(),QKeySequence('Ctrl+Shift+G'))
            settings.scope.setCurrentIndex(settings.scope.findData('off'))
            settings.apply(True)
            self.assertFalse(settings.local.isEnabled())
            settings.reset()
            self.assertEqual(settings.local.key(),QKeySequence(DEFAULT))
            self.assertTrue(settings.local.isEnabled())
            for code in ['tr','en','es','fr','de','it','ja']:
                launcher.items[code].setCheckState(Qt.Checked)
            self.assertEqual(len(launcher.bundle['models']),12)
            self.assertEqual(launcher.bundle['routes']['tr-fr'],['tr','en','fr'])
            with patch.object(settings,'register_windows',return_value=False):
                settings.scope.addItem('Simulated conflict','global')
                settings.scope.setCurrentIndex(settings.scope.count()-1)
                settings.editor.setKeySequence(QKeySequence('Ctrl+Alt+G'))
                settings.apply(True)
                self.assertIn('Windows',settings.note.text())
                self.assertEqual(settings.local.key(),QKeySequence(DEFAULT))
                settings.reset()
            with patch.object(manager,'installed',side_effect=lambda a,b:(a,b) in [('tr','en'),('en','fr')]):
                launcher.source.setCurrentIndex(launcher.source.findData('tr'))
                launcher.target.setCurrentIndex(launcher.target.findData('fr'))
                self.assertTrue(launcher.start.isEnabled())
                self.assertIn('İngilizce',launcher.pair().label)
            launcher.deleteLater()

    def test_single_line_route(self):
        from portable import Direction, DirectionLabel
        assert self.ui.tr_name('en') == 'İngilizce'
        assert self.ui.tr_name('tr') == 'Türkçe'
        for route, width, expected in [
            (Direction('en','tr','İngilizce → Türkçe'), 275, 'İngilizce → Türkçe'),
            (Direction('pb','zt','Portekizce (Brezilya) → İngilizce → Çince (Geleneksel)'), 155, 'PB → EN → ZT'),
        ]:
            widget = DirectionLabel(route)
            widget.resize(width, 38)
            widget.show()
            self.app.processEvents()
            self.assertFalse(widget.wordWrap())
            self.assertEqual(widget.text(), expected)
            self.assertEqual(widget.toolTip(), route.label)
            widget.close()

    def test_fractional_display_maps_both_edges_and_reverse_drags(self):
        from types import SimpleNamespace
        from portable import Overlay
        for ratio in (1.0, 1.25, 1.5, 1.75, 2.0):
            width, height = 960, 694
            image = SimpleNamespace(width=round(width * ratio), height=round(height * ratio))
            screen = SimpleNamespace(image=image, width=lambda: width, height=lambda: height)
            sx, sy = width / image.width, height / image.height
            for y in range(10, 210):
                box = Overlay.rectangle(screen, 103, y, 285, y+17)
                self.assertEqual(box, Overlay.rectangle(screen, 285, y+17, 103, y))
                self.assertEqual(box.getCoords(), (round(103*sx), round(y*sy),
                                                    round(285*sx)-1, round((y+17)*sy)-1))
