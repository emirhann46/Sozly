"""Opt-in KDE shortcut for Sozly. Other desktops use their own settings UI."""
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

from community_models import APP_ID

DESKTOP = APP_ID + '.Capture.desktop'
MARK = 'X-Sozly-Managed=true'
SUGGESTED = 'Ctrl+Alt+Y'
MODS = {'Ctrl': 0x04000000, 'Alt': 0x08000000,
        'Shift': 0x02000000, 'Meta': 0x10000000}
KEY_LABELS = {'control': 'Ctrl', 'super': 'Meta', 'win': 'Meta'}
ARGV = [os.path.abspath(sys.executable), str(Path(__file__).resolve().with_name('sozly.py')),
        'run', '--capture']


def parse(text):
    parts = [x.strip() for x in text.split('+')]
    mods = [KEY_LABELS.get(x.lower(), x.title()) for x in parts[:-1]]
    key = parts[-1].upper()
    if (not mods or len(set(mods)) != len(mods) or any(x not in MODS for x in mods)
            or not re.fullmatch(r'[A-Z0-9]|F(?:[1-9]|1[0-2])', key)):
        raise ValueError('Ctrl, Alt, Shift veya Meta ile bir harf, rakam ya da F1–F12 kullanın.')
    code = ord(key) if len(key) == 1 else 0x0100002F + int(key[1:])
    label = '+'.join([x for x in MODS if x in mods] + [key])
    return label, code | sum(MODS[x] for x in mods)


def desktop_path():
    return Path(os.environ.get('XDG_DATA_HOME', Path.home()/'.local/share'))/'applications'/DESKTOP


def desktop_content(combo):
    def quoted(arg):
        if any(ord(c) < 32 for c in arg):
            raise ValueError('Uygulama yolunda desteklenmeyen karakter var.')
        arg = re.sub(r'(["`$\\])', r'\\\1', arg)
        return '"' + arg.replace('\\', '\\\\').replace('%', '%%') + '"'
    cmd = ' '.join(quoted(s) for s in ARGV)
    return ('[Desktop Entry]\nType=Application\nName=Sozly Screen Selection\n'
            'Name[tr]=Sozly Ekran Seçimi\nIcon=accessories-dictionary\n'
            f'Exec={cmd}\nTerminal=false\nCategories=Utility;\nStartupNotify=false\n'
            f'{MARK}\nX-KDE-Shortcuts={combo}\n')


def _key(method, signature, *values):
    from gi.repository import Gio, GLib
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    result = bus.call_sync('org.kde.kglobalaccel', '/kglobalaccel', 'org.kde.KGlobalAccel',
                           method, GLib.Variant(signature, values), None,
                           Gio.DBusCallFlags.NO_AUTO_START, 1800, None)
    return result.unpack()


def registrations(code):
    return _key('getGlobalShortcutsByKey','(i)',code)[0]


def owned(entry):
    return entry[0] == '_launch' and entry[2] == DESKTOP


def configured():
    path = desktop_path()
    if path.is_symlink():
        raise ValueError('Bağlantı olan masaüstü girdisi değiştirilmedi.')
    if not path.exists():
        return ''
    lines = path.read_text(encoding='utf-8').splitlines()
    if MARK not in lines:
        raise ValueError('Mevcut masaüstü girdisi Sozly tarafından oluşturulmamış. Değiştirilmedi.')
    return next((x.partition('=')[2] for x in lines if x.startswith('X-KDE-Shortcuts=')), '')


def install_entry(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', dir=path.parent, encoding='utf-8', delete=False) as f:
        f.write(text)
    os.replace(f.name,path)


def apply_kde(text):
    """Check for a collision before writing. Never reassign another action."""
    combo, code = parse(text) if text else ('', 0)
    tool = shutil.which('kbuildsycoca6') or shutil.which('kbuildsycoca5')
    if not tool:
        raise ValueError('KDE araçları bulunamadı. Komutu sistem ayarlarından ekleyin.')
    path = desktop_path()
    previous = configured()
    old_code = parse(previous)[1] if previous else 0
    if not code and not old_code:
        return 'Sozly kısayolu kapalı.'
    if code:
        conflicts = [r for r in registrations(code) if not owned(r)]
        if conflicts:
            raise ValueError(f'{combo} kullanımda ({conflicts[0][1]}). Başka bir tuş seçin.')
    old = path.read_text(encoding='utf-8') if path.exists() else None
    if old_code:
        current = registrations(old_code)
        if any(not owned(r) for r in current):
            raise ValueError('Önceki atama başka bir uygulamada. KDE ayarlarını kontrol edin.')
    install_entry(path, desktop_content(combo))

    def refresh():
        subprocess.run([tool], capture_output=True, timeout=10, check=True)

    def matches():
        active = not code or any(owned(r) for r in registrations(code))
        stale = old_code and old_code!=code and any(owned(r) for r in registrations(old_code))
        return active and not stale

    try:
        refresh()
        for retry in range(12):
            if matches():
                return f'KDE kısayolu etkin · {combo}' if combo else 'Sozly kısayolu kapatıldı.'
            if retry==4 and old is not None:
                if code and any(not owned(r) for r in registrations(code)):
                    raise ValueError('Kısayol artık kullanımda.')
                # KDE can retain a previous action after a desktop file update.
                # Only address our own registered action and re-check the result.
                action = [DESKTOP,'_launch','Sozly Screen Selection','Sozly Screen Selection']
                _key('setForeignShortcut','(asai)',action,[code] if code else [])
            time.sleep(.14)
        raise ValueError('KDE atamayı doğrulamadı. Klavye ayarlarını kontrol edin.')
    except Exception:
        if old is None:
            if path.exists() and path.read_text(encoding='utf-8')==desktop_content(combo):
                path.unlink()
        else:
            install_entry(path,old)
        refresh()
        raise


def _settings_command():
    for program,option in [('systemsettings','kcm_keys'),('systemsettings5','kcm_keys'),
                           ('gnome-control-center','keyboard'),('xfce4-keyboard-settings',''),
                           ('cinnamon-settings','keyboard'),('mate-keybinding-properties','')]:
        if shutil.which(program):
            yield [program,option] if option else [program]


def shortcut_page():
    import gi
    gi.require_version('Gtk','3.0')
    from gi.repository import Gtk, Gdk, GLib
    import threading
    desktops = os.getenv('XDG_CURRENT_DESKTOP','').upper().split(':')
    kde = 'KDE' in desktops
    page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12)
    page.set_border_width(14)

    def add(child,box=page,grow=False):
        box.pack_start(child,grow,grow,0)
        return child

    def label(text):
        item=add(Gtk.Label(label=text,xalign=0))
        item.set_line_wrap(True)
        item.set_max_width_chars(65)
        return item

    def button(row,text,fn):
        b=add(Gtk.Button(label=text),row)
        b.connect('clicked',fn)
        return b

    label('Ekrandan seçim kısayolu')
    status=label('')
    if kde:
        label('Bir kombinasyon yazın veya kutudayken tuşlara birlikte basın. Uygula ile yalnızca Sozly için KDE ataması yapılır.')
        row=add(Gtk.Box(spacing=8))
        entry=add(Gtk.Entry(),row,True)
        entry.set_placeholder_text(SUGGESTED)
        try:
            previous=configured()
            entry.set_text(previous)
            status.set_text('Kayıtlı tercih · '+previous if previous else 'Henüz bir kısayol seçilmedi.')
        except (ValueError,OSError) as error:
            status.set_text(str(error))
        def pressed(widget,event):
            key=Gdk.keyval_name(event.keyval) or ''
            mods=[name for name,flag in [('Ctrl',Gdk.ModifierType.CONTROL_MASK),
                    ('Alt',Gdk.ModifierType.MOD1_MASK),('Shift',Gdk.ModifierType.SHIFT_MASK),
                    ('Meta',Gdk.ModifierType.SUPER_MASK)] if event.state & flag]
            if not mods or (mods==['Shift'] and len(key)==1):return False
            try:value,_=parse('+'.join(mods+[key]))
            except ValueError:return False
            entry.set_text(value)
            return True
        entry.connect('key-press-event',pressed)

        def save(text):
            try:value=parse(text)[0] if text else ''
            except ValueError as error:status.set_text(str(error));return
            row.set_sensitive(False)
            status.set_text('KDE ataması kontrol ediliyor…')
            def complete(message,ok):
                row.set_sensitive(True)
                if ok:entry.set_text(value)
                status.set_text(message)
                return False
            def work():
                try:message=apply_kde(value)
                except ValueError as exc:GLib.idle_add(complete,str(exc),False)
                except Exception:GLib.idle_add(complete,'Atama doğrulanamadı. Sistem klavye ayarlarını kontrol edin.',False)
                else:GLib.idle_add(complete,message,True)
            threading.Thread(target=work,daemon=True).start()
        button(row,'Uygula',lambda *_:save(entry.get_text().strip()))
        button(row,'Sıfırla',lambda *_:entry.set_text(SUGGESTED)).set_tooltip_text('Öneriyi geri getirir. Kaydetmek için Uygula düğmesine basın.')
        button(row,'Kapat',lambda *_:save('')).set_tooltip_text('Sozly kısayolunu devre dışı bırakır.')
    label('Elle kurulum için komutu kopyalayın. Sistem ayarlarında Klavye → Özel kısayollar bölümünde yeni bir kısayol oluşturun, komutu yapıştırın ve boş bir tuş birleşimi seçin. Elle eklenen kısayolu aynı bölümden değiştirebilir veya kaldırabilirsiniz.')
    command=shlex.join(ARGV)
    field=add(Gtk.Entry());field.set_text(command);field.set_editable(False)
    options=add(Gtk.Box(spacing=8))
    def copy(*_):
        cb=Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        cb.set_text(command,-1);cb.store()
        status.set_text('Komut kopyalandı. Sistem ayarlarından atamayı tamamlayın.')
    def launch(*_):
        for cmd in _settings_command():
            if kde != cmd[0].startswith('systemsettings'):continue
            try:subprocess.Popen(cmd)
            except OSError:continue
            status.set_text('Kısayolu sistem ayarlarından ekleyin.')
            return
        status.set_text('Klavye ayarlarını masaüstü menüsünden açın.')
    button(options,'Komutu kopyala',copy)
    button(options,'Klavye ayarlarını aç',launch)
    return page
