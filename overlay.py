"""Linux GTK screen selection and editable local translation card."""
import ctypes
import ctypes.util
import io
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import time
import gi
gi.require_version('Gtk','3.0');gi.require_version('Gdk','3.0');gi.require_version('PangoCairo','1.0')
from gi.repository import Gtk,Gdk,GLib,GdkPixbuf,Pango,PangoCairo
from PIL import Image,ImageGrab
from community_models import Manager,ModelError,APP_ID
from layout import scan,scan_region,highlight_rects,hit,span,sentence,Line
from settings import show_settings
from language_labels import tr_name


def async_task(work,callback):
    def run():
        try:value=work();error=None
        except ModelError as exc:value=None;error=str(exc)
        except Exception:value=None;error='İşlem tamamlanamadı. Sistem bağımlılıklarını ve OCR dilini kontrol edin.'
        GLib.idle_add(callback,value,error)
    threading.Thread(target=run,daemon=True).start()


def capture_screen():
    """Capture locally, delete the temporary image immediately after reading."""
    spectacle=shutil.which('spectacle');grim=shutil.which('grim')
    if spectacle or (os.getenv('WAYLAND_DISPLAY') and grim):
        with tempfile.TemporaryDirectory(prefix='sozly-screen-') as directory:
            path=Path(directory)/'screen.png'
            command=[spectacle,'-b','-n','-m','-o',str(path)] if spectacle else [grim,str(path)]
            subprocess.run(command,check=True,capture_output=True,timeout=20)
            with Image.open(path) as image:return image.convert('RGB')
    if os.getenv('WAYLAND_DISPLAY'):
        raise ModelError('Wayland ekran yakalama için KDE Spectacle veya wlroots grim gerekli. Diğer masaüstlerinde taşınabilir arayüzü deneyin.')
    try:return ImageGrab.grab().convert('RGB')
    except Exception as exc:raise ModelError('Ekran yakalanamadı. Ekran iznini ve masaüstü desteğini kontrol edin.') from exc


def draw_highlight(context, pixels, selected, hover):
    """Use one level band per line and keep text legible on light and dark pages."""
    bounds = highlight_rects(selected)
    for active, rects in ((True, bounds), (False, highlight_rects([hover]) if hover else [])):
        for x, y, width, height in rects:
            if not active and any(x < a+w and a < x+width and y < b+h and b < y+height
                                  for a, b, w, h in bounds):
                continue
            context.save()
            context.rectangle(x-2, y-2, width+4, height+4)
            context.clip()
            Gdk.cairo_set_source_pixbuf(context, pixels, 0, 0)
            context.paint()
            radius = min(3, width/2+2, height/2+2)
            context.set_source_rgba(1, .76, .19, .31 if active else .19)
            left, right = x-2+radius, x+width+2-radius
            top, bottom = y-2+radius, y+height+2-radius
            for i, (cx, cy) in enumerate(((right, top), (right, bottom), (left, bottom), (left, top))):
                context.arc(cx, cy, radius, (i-1)*1.570796327, i*1.570796327)
            context.close_path()
            context.fill()
            context.set_source_rgba(.87, .58, .09, 1 if active else .70)
            context.rectangle(x-1, y+height, width+2, 2)
            context.fill()
            context.restore()


class Selection(Gtk.Window):
    def __init__(self,image,manager,callback):
        super().__init__(title='Sozly · Ekran seçimi')
        self.manager=manager;self.callback=callback;self.completed=False
        self.set_decorated(False);self.set_app_paintable(True)
        display=Gdk.Display.get_default();monitor=display.get_primary_monitor() or display.get_monitor(0)
        geometry=monitor.get_geometry();self.sw,self.sh=geometry.width,geometry.height
        self.image=image.resize((self.sw,self.sh),Image.Resampling.LANCZOS) if image.size!=(self.sw,self.sh) else image
        self.pixbuf=GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(self.image.tobytes()),GdkPixbuf.Colorspace.RGB,False,8,self.sw,self.sh,self.sw*3)
        self.set_default_size(self.sw,self.sh);self.fullscreen()
        library=ctypes.util.find_library('gtk-layer-shell')
        if library:
            try:
                shell=ctypes.CDLL(library);shell.gtk_layer_is_supported.restype=ctypes.c_int
                if shell.gtk_layer_is_supported():
                    window=ctypes.c_void_p(hash(self));shell.gtk_layer_init_for_window(window);shell.gtk_layer_set_layer(window,3)
                    shell.gtk_layer_set_keyboard_mode(window,1);shell.gtk_layer_set_exclusive_zone(window,-1)
                    for side in range(4):shell.gtk_layer_set_anchor(window,side,1)
                    self.shell=shell
            except (OSError,AttributeError):pass
        self.rows=[];self.selected=[];self.hover=None;self.anchor=None;self.area=None;self.dragging=False
        self.pending=None
        self.message='Ekran yerel olarak okunuyor…'
        self.canvas=Gtk.DrawingArea();self.add(self.canvas)
        self.canvas.add_events(Gdk.EventMask.POINTER_MOTION_MASK|Gdk.EventMask.BUTTON1_MOTION_MASK|Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.BUTTON_RELEASE_MASK)
        for event,handler in [('draw',self.draw),('motion-notify-event',self.motion),('button-press-event',self.down),('button-release-event',self.up)]:self.canvas.connect(event,handler)
        self.connect('key-press-event',self.key);self.connect('destroy',self.closed)
        self.show_all();self.present()
        async_task(lambda:scan(self.image,**manager.ocr_spec(manager.settings['source'])),self.ready)
    def ready(self,value,error):
        if self.completed:return False
        self.rows=value or [];self.message=error or 'Kelimeye tıkla · Cümle için çift tıkla · Satırları veya boş alanda bir bölgeyi sürükle · Esc çıkış'
        self.canvas.queue_draw();return False
    def key(self,window,event):
        if event.keyval==Gdk.KEY_Escape:self.destroy();return True
        return False
    def closed(self,*_):
        if self.pending:GLib.source_remove(self.pending);self.pending=None
        if not self.completed:self.completed=True;self.callback(None,None)
    def draw(self,widget,context):
        Gdk.cairo_set_source_pixbuf(context,self.pixbuf,0,0);context.paint()
        context.set_source_rgba(.04,.08,.16,.25);context.paint()
        draw_highlight(context,self.pixbuf,self.selected,None if self.anchor else self.hover)
        if self.area:
            x,y,r,b=self.area;context.set_source_rgba(.3,.6,1,.23);context.rectangle(min(x,r),min(y,b),abs(r-x),abs(b-y));context.fill_preserve()
            context.set_source_rgba(.3,.65,1,.95);context.set_line_width(2);context.stroke()
        layout=widget.create_pango_layout(self.message);layout.set_font_description(Pango.FontDescription('Sans 11'));layout.set_width((self.sw-100)*Pango.SCALE);layout.set_wrap(Pango.WrapMode.WORD_CHAR)
        width,height=layout.get_pixel_size();x=(self.sw-width)/2;y=self.sh-height-30
        context.set_source_rgba(.06,.1,.2,.97);context.rectangle(x-15,y-10,width+30,height+20);context.fill()
        context.set_source_rgb(1,1,1);context.move_to(x,y);PangoCairo.show_layout(context,layout)
        return False
    def motion(self,widget,event):
        if self.anchor:
            if abs(event.x-self.start[0])+abs(event.y-self.start[1])>10:self.dragging=True
            if self.dragging:self.selected=span(self.rows,*self.anchor,event.x,event.y)
        elif self.area:self.area=(*self.start,event.x,event.y)
        else:_,self.hover=hit(self.rows,event.x,event.y)
        self.canvas.queue_draw()
    def down(self,widget,event):
        if event.button==3:self.destroy();return
        if event.button!=1:return
        if self.pending:GLib.source_remove(self.pending);self.pending=None
        row,item=hit(self.rows,event.x,event.y);self.start=(event.x,event.y);self.dragging=False;self.double=event.type==Gdk.EventType.DOUBLE_BUTTON_PRESS
        self.hover=None
        if row and item and not event.state & Gdk.ModifierType.SHIFT_MASK:
            self.anchor=(row,item)
            self.selected=sentence(self.rows,row,item) if self.double else (item.words if isinstance(item,Line) else [item])
        else:self.anchor=None;self.selected=[];self.area=(*self.start,event.x,event.y)
        self.canvas.queue_draw()
    def up(self,widget,event):
        if event.button!=1:return
        if self.anchor:
            if self.dragging:self.selected=span(self.rows,*self.anchor,event.x,event.y)
            text=' '.join(word.text for word in self.selected)
            if not self.dragging and not self.double and not isinstance(self.anchor[1],Line):
                delay=Gtk.Settings.get_default().get_property('gtk-double-click-time')+30
                def complete_click():
                    self.pending=None;self.finish(text,None);return False
                self.pending=GLib.timeout_add(delay,complete_click)
            else:self.finish(text,None)
        elif self.area:
            rectangle=(*self.start,event.x,event.y);self.area=None
            if abs(event.x-self.start[0])<5 or abs(event.y-self.start[1])<5:return
            self.message='Seçili bölge yerel olarak okunuyor…';self.canvas.queue_draw()
            async_task(lambda:scan_region(self.image,*rectangle,**self.manager.ocr_spec(self.manager.settings['source'])),self.area_read)
    def area_read(self,rows,error):
        if self.completed:return False
        text=' '.join(row.text for row in (rows or []));self.finish(text,error or (None if text else 'Bu bölgede okunabilir metin bulunamadı.'));return False
    def finish(self,text,error):
        if self.completed:return
        if self.pending:GLib.source_remove(self.pending);self.pending=None
        self.completed=True;self.callback(text,error);self.destroy()


class App(Gtk.Window):
    def __init__(self,manager=None):
        super().__init__(title='Sozly')
        self.manager=manager or Manager();self.generation=0;self.settings_window=None
        self.set_wmclass(APP_ID,APP_ID);self.set_default_size(590,470);self.set_border_width(18)
        self.connect('destroy',lambda *_:Gtk.main_quit())
        self.connect('key-press-event',self.key)
        outer=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);self.add(outer)
        header=Gtk.Box(spacing=10);outer.pack_start(header,False,False,0)
        title=Gtk.Label(xalign=0);title.set_markup('<big><b>Sozly</b></big>');header.pack_start(title,False,False,0)
        self.direction=Gtk.Label(xalign=0)
        self.direction.set_single_line_mode(True)
        self.direction.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
        self.direction.connect('size-allocate', self.fit_direction)
        header.pack_start(self.direction,True,True,0)
        gear=Gtk.Button.new_from_icon_name('emblem-system-symbolic',Gtk.IconSize.BUTTON);gear.set_tooltip_text('Diller ve indirmeler');gear.connect('clicked',lambda *_:self.settings());header.pack_start(gear,False,False,0)
        row=Gtk.Box(spacing=8);outer.pack_start(row,False,False,0)
        screen=Gtk.Button(label='Ekrandan seç');screen.connect('clicked',lambda *_:self.capture());row.pack_start(screen,True,True,0)
        swap=Gtk.Button(label='⇄');swap.set_tooltip_text('İndirilmiş ters yöne geç');swap.connect('clicked',lambda *_:self.swap());row.pack_start(swap,False,False,0)
        self.input=Gtk.TextView();self.input.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.input.get_buffer().connect('changed',lambda *_:self.edited())
        self.add_text(outer,self.input,'Kaynak metin · düzenlenebilir',125)
        self.translate_button=Gtk.Button(label='Yerel olarak çevir');self.translate_button.connect('clicked',lambda *_:self.translate());outer.pack_start(self.translate_button,False,False,0)
        self.output=Gtk.TextView();self.output.set_editable(False);self.output.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.add_text(outer,self.output,'Çeviri',125)
        self.status=Gtk.Label(label='Ekran yazısı ve OCR sonucu ağa gönderilmez.',xalign=0);self.status.set_line_wrap(True);outer.pack_start(self.status,False,False,0)
        copy=Gtk.Button(label='Çeviriyi kopyala');copy.connect('clicked',lambda *_:self.copy());outer.pack_start(copy,False,False,0)
        self.update_direction();self.show_all()
    def add_text(self,parent,view,title,height):
        parent.pack_start(Gtk.Label(label=title,xalign=0),False,False,0)
        scroll=Gtk.ScrolledWindow();scroll.set_policy(Gtk.PolicyType.AUTOMATIC,Gtk.PolicyType.AUTOMATIC);scroll.set_min_content_height(height);scroll.add(view);parent.pack_start(scroll,True,True,0)
    def text(self,view):
        buffer=view.get_buffer();return buffer.get_text(buffer.get_start_iter(),buffer.get_end_iter(),False)
    def key(self,window,event):
        if event.state&Gdk.ModifierType.CONTROL_MASK and event.state&Gdk.ModifierType.SHIFT_MASK and event.keyval in (Gdk.KEY_s,Gdk.KEY_S):self.capture();return True
        if event.state&Gdk.ModifierType.CONTROL_MASK and event.keyval==Gdk.KEY_Return:self.translate();return True
        return False
    def edited(self):self.generation+=1
    def fit_direction(self, label, allocation):
        full, compact = self.direction_captions
        width = label.create_pango_layout(full).get_pixel_size()[0]
        value = full if width <= allocation.width else compact
        if label.get_text() != value:
            label.set_text(value)

    def update_direction(self):
        source,target=self.manager.settings['source'],self.manager.settings['target']
        installed = self.manager.route(source, target)
        route = installed or self.manager.route(source, target, False) or [source, target]
        title = ' → '.join(tr_name(code) for code in route)
        compact = ' → '.join(code.upper() for code in route)
        status = '' if installed else ' · model indir ⚙'
        self.direction_captions = (title + status, compact + status)
        self.direction.set_tooltip_text(title + (' · yerel model hazır' if installed else status))
        self.direction.get_accessible().set_name(title)
        self.fit_direction(self.direction, self.direction.get_allocation())

    def settings(self):
        if self.settings_window and not self.settings_window.closed:self.settings_window.present();return
        self.settings_window=show_settings(parent=self,manager=self.manager,on_change=lambda *_:self.settings_changed())
    def settings_changed(self):self.generation+=1;self.update_direction()
    def swap(self):
        source,target=self.manager.settings['source'],self.manager.settings['target']
        try:self.manager.select(target,source);self.settings_changed()
        except ModelError as exc:self.status.set_text(str(exc))
    def translate(self):
        text=self.text(self.input).strip()
        if not text:return
        self.generation+=1;token=self.generation;source=self.manager.settings['source'];target=self.manager.settings['target']
        self.translate_button.set_sensitive(False);self.status.set_text('Çeviri cihazınızda hesaplanıyor…')
        def done(value,error):
            self.translate_button.set_sensitive(True)
            if token!=self.generation:return False
            if error:self.status.set_text(error)
            else:self.output.get_buffer().set_text(value or '');self.status.set_text('Yerel çeviri tamamlandı.')
            return False
        async_task(lambda:self.manager.translate(text,source,target),done)
    def copy(self):
        text=self.text(self.output)
        if not text:return
        clipboard=Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD);clipboard.set_text(text,-1);clipboard.store();self.status.set_text('Çeviri panoya kopyalandı.')
    def capture(self):
        source=self.manager.settings['source'];target=self.manager.settings['target']
        if not self.manager.can_translate(source,target):self.status.set_text('Önce ⚙ Diller bölümünden bir model indirin ve seçin.');self.settings();return
        try:self.manager.ocr_spec(source)
        except ModelError as exc:self.status.set_text(str(exc));self.settings();return
        self.hide()
        def begin():
            def done(image,error):
                if error:self.show_all();self.present();self.status.set_text(error)
                else:self.selection=Selection(image,self.manager,self.selected)
                return False
            async_task(capture_screen,done);return False
        GLib.timeout_add(250,begin)
    def selected(self,text,error):
        self.show_all();self.present()
        if error:self.status.set_text(error)
        elif text:self.input.get_buffer().set_text(text);self.translate()


def main(capture=False):
    app=App()
    if capture:GLib.timeout_add(150,lambda:(app.capture(),False)[1])
    Gtk.main()

if __name__=='__main__':main()
