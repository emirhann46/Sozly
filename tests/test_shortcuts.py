"""KDE control tests. No real session bus, keyboard, or home directory used."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import shortcuts as s


class KDEPreferences(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(s.parse('Ctrl + d'), ('Ctrl+D', 67108932))
        self.assertEqual(s.parse('shift + alt + ctrl + f2')[0], 'Ctrl+Alt+Shift+F2')
        for bad in ['a', 'Meta', 'Ctrl+Ctrl+y', 'Ctrl+D\nExec=bad', 'Ctrl+Alt+ZZ']:
            with self.assertRaises(ValueError):
                s.parse(bad)

    def test_conflict_preserves_original(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)/s.DESKTOP
            previous=s.desktop_content('Ctrl+Alt+Y')
            p.write_text(previous)
            with patch.object(s,'desktop_path',return_value=p), \
                 patch.object(s.shutil,'which',return_value='test'), \
                 patch.object(s,'_key',return_value=([('_launch','Other app','other.desktop')],)) as call, \
                 patch.object(s.subprocess,'run') as proc:
                with self.assertRaisesRegex(ValueError,'Other app'):
                    s.apply_kde('Ctrl+D')
                call.assert_called_once_with('getGlobalShortcutsByKey','(i)',67108932)
                proc.assert_not_called()
                self.assertEqual(p.read_text(),previous)

    def test_unmanaged_entry(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)/s.DESKTOP
            p.write_text('[Desktop Entry]\nName=Test\n')
            with patch.object(s,'desktop_path',return_value=p), \
                 patch.object(s.shutil,'which',return_value='test'), patch.object(s,'_key') as call:
                with self.assertRaises(ValueError):
                    s.apply_kde('Ctrl+D')
                call.assert_not_called()
                self.assertEqual(p.read_text(),'[Desktop Entry]\nName=Test\n')


if __name__=='__main__':
    unittest.main()
