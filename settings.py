"""GTK language settings. The model/OCR engine lives in community_models.py."""
import threading
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk, GLib
from community_models import Manager, ModelError, OCR_CODES
from language_labels import tr_name, turkish_languages

class SettingsWindow(Gtk.Window):
    def __init__(self, manager=None, parent=None, on_change=None, show=True):
        super().__init__(title='Sozly · Diller')
        if parent: self.set_transient_for(parent)
        self.manager=manager or Manager(); self.on_change=on_change
        self.selected_languages=list(self.manager.settings.get('languages',[self.manager.settings['source'],self.manager.settings['target']]))
        self.set_default_size(830,700);self.set_border_width(20)
        self.cancel=threading.Event();self.busy=False;self.closed=False
        self.connect('destroy',self.close)
        self.notebook=Gtk.Notebook();self.add(self.notebook)
        outer=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);outer.set_border_width(12);self.notebook.append_page(outer,Gtk.Label(label='Diller'))
        title=Gtk.Label(xalign=0);title.set_markup('<big><b>Sozly · Çevrimdışı diller</b></big>');outer.pack_start(title,False,False,0)
        tip=Gtk.Label(label='Bir kaynak ve hedef seçin. Yalnız seçtiğiniz model indirilir; ekran yazısı cihazınızda kalır.',xalign=0)
        tip.set_line_wrap(True);outer.pack_start(tip,False,False,0)
        columns=Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL,spacing=24);outer.pack_start(columns,True,True,0)
        left=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8);left.set_size_request(238,-1);columns.pack_start(left,False,False,0)
        self.search=Gtk.SearchEntry();self.search.set_placeholder_text('Dil veya kod ara…');self.search.connect('search-changed',lambda *_:self.fill_languages());left.pack_start(self.search,False,False,0)
        self.count=Gtk.Label(xalign=0);left.pack_start(self.count,False,False,0)
        scroll=Gtk.ScrolledWindow();scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC);left.pack_start(scroll,True,True,0)
        self.languages=Gtk.ListBox();self.languages.set_selection_mode(Gtk.SelectionMode.SINGLE);self.languages.connect('row-selected',self.language_selected);scroll.add(self.languages)
        self.group_count=Gtk.Label(xalign=0);self.group_count.set_line_wrap(True);left.pack_start(self.group_count,False,False,0)
        group_actions=Gtk.Box(spacing=6);left.pack_start(group_actions,False,False,0)
        self.plan_button=self.button(group_actions,'Planı göster',self.show_group_plan)
        self.group_download=self.button(group_actions,'Seçili dilleri indir',self.download_group)
        right=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12);columns.pack_start(right,True,True,0)
        grid=Gtk.Grid(column_spacing=10,row_spacing=8);right.pack_start(grid,False,False,0)
        self.source=Gtk.ComboBoxText();self.target=Gtk.ComboBoxText()
        for index,(caption,combo) in enumerate([('Kaynak dil',self.source),('Hedef dil',self.target)]):
            grid.attach(Gtk.Label(label=caption,xalign=0),0,index,1,1);combo.set_hexpand(True);grid.attach(combo,1,index,1,1)
            combo.connect('changed',lambda *_:self.update())
        self.swap=Gtk.Button(label='⇄ Yönü değiştir');self.swap.connect('clicked',self.reverse);grid.attach(self.swap,1,2,1,1)
        self.model_title=Gtk.Label(xalign=0);self.model_title.set_line_wrap(True);right.pack_start(self.model_title,False,False,0)
        self.model_status=Gtk.Label(xalign=0);self.model_status.set_line_wrap(True);right.pack_start(self.model_status,False,False,0)
        actions=Gtk.Box(spacing=8);right.pack_start(actions,False,False,0)
        self.download=self.button(actions,'Model indir',self.download_model)
        self.verify=self.button(actions,'Doğrula',self.verify_model)
        self.remove_button=self.button(actions,'Kaldır',self.remove_model)
        self.use=self.button(right,'Bu çifti kullan',self.use_pair)
        right.pack_start(Gtk.Separator(),False,False,0)
        self.ocr_status=Gtk.Label(xalign=0);self.ocr_status.set_line_wrap(True);right.pack_start(self.ocr_status,False,False,0)
        ocr_actions=Gtk.Box(spacing=8);right.pack_start(ocr_actions,False,False,0)
        self.ocr_download=self.button(ocr_actions,'Kaynak OCR indir',self.download_ocr)
        self.ocr_remove=self.button(ocr_actions,'OCR kaldır',self.remove_ocr)
        note=Gtk.Label(label='OCR: Tesseract tessdata_fast (Apache-2.0). Çeviri modeli her yön için ayrı indirilir. Gerekirse İngilizce ara dil kullanılır; iki aşama çeviri kalitesini düşürebilir.',xalign=0)
        note.set_line_wrap(True);right.pack_start(note,False,False,0)
        self.progress=Gtk.ProgressBar();outer.pack_start(self.progress,False,False,0)
        self.message=Gtk.Label(xalign=0);self.message.set_line_wrap(True);outer.pack_start(self.message,False,False,0)
        bottom=Gtk.Box(spacing=10);outer.pack_start(bottom,False,False,0)
        self.refresh=self.button(bottom,'Resmî kataloğu güncelle',self.refresh_catalog)
        self.stop=self.button(bottom,'İndirmeyi iptal et',lambda:self.cancel.set());self.stop.set_sensitive(False)
        bottom.pack_start(Gtk.Label(),True,True,0)
        self.button(bottom,'Kapat',self.destroy)
        from shortcuts import shortcut_page
        self.notebook.append_page(shortcut_page(),Gtk.Label(label='Kısayol'))
        self.fill_combos();self.fill_languages();self.update()
        if show:self.show_all()

    def button(self,parent,title,action):
        button=Gtk.Button(label=title);button.connect('clicked',lambda *_:action());parent.pack_start(button,False,False,0);return button
    def close(self,*_): self.closed=True;self.cancel.set()
    def fill_combos(self):
        source=self.source.get_active_id() or self.manager.settings['source'];target=self.target.get_active_id() or self.manager.settings['target']
        for combo,selected in [(self.source,source),(self.target,target)]:
            combo.remove_all()
            for code,name in turkish_languages(self.manager.languages()): combo.append(code,f'{name} ({code})')
            combo.set_active_id(selected)
    def fill_languages(self):
        for row in self.languages.get_children():row.destroy()
        languages=turkish_languages(self.manager.languages(),self.search.get_text())
        self.count.set_text(f'{len(languages)} dil · çoklu indirme için işaretleyin')
        for code,name in languages:
            row=Gtk.ListBoxRow();row.code=code
            check=Gtk.CheckButton(label=f'{name}  ·  {code}');check.set_active(code in self.selected_languages)
            check.set_margin_top(4);check.set_margin_bottom(4)
            check.connect('toggled',lambda button,c=code:self.toggle_language(c,button.get_active()))
            row.add(check);self.languages.add(row)
        self.group_count.set_text(str(len(self.selected_languages))+' dil seçili · 3+ dilde İngilizce merkezli bağlantılar')
        self.languages.show_all()
    def toggle_language(self,code,active):
        if active and code not in self.selected_languages:self.selected_languages.append(code)
        elif not active and code in self.selected_languages:self.selected_languages.remove(code)
        self.group_count.set_text(str(len(self.selected_languages))+' dil seçili · 3+ dilde İngilizce merkezli bağlantılar')
    def language_selected(self,box,row):
        if row and not self.busy:self.source.set_active_id(row.code)
    def values(self):return self.source.get_active_id(),self.target.get_active_id()
    def reverse(self,*_):
        a,b=self.values();self.source.set_active_id(b);self.target.set_active_id(a)
    def update(self):
        if not hasattr(self,'use'):return
        source,target=self.values()
        path=(self.manager.route(source,target) or self.manager.route(source,target,False)) if source and target and source!=target else []
        present=bool(path and self.manager.can_translate(source,target))
        direct=bool(source and target and self.manager.installed(source,target))
        if path:
            title=tr_name(source)+' → '+tr_name(target)
            self.model_title.set_markup('<b>'+GLib.markup_escape_text(title)+'</b>')
            current=self.manager.settings.get('source')==source and self.manager.settings.get('target')==target
            route='İngilizce üzerinden · kalite düşebilir' if len(path)>2 else 'Doğrudan model'
            self.model_status.set_text(route+' · '+('Hazır'+(' · Seçili' if current else '') if present else 'Eksik modeller indirilmeli'))
        else:
            self.model_title.set_text('Bu yön desteklenmiyor.')
            self.model_status.set_text('Listeden farklı iki kaynak / hedef seçin.')
        for button,allowed in [(self.download,bool(path)),(self.verify,present),(self.remove_button,direct),(self.use,present)]:button.set_sensitive(allowed and not self.busy)
        code=OCR_CODES.get(source);ocr=bool(source and self.manager.ocr_installed(source))
        self.ocr_status.set_text(f'Kaynak OCR · {code or "eşleme yok"} · '+('Hazır' if ocr else 'İndirilmesi gerekiyor'))
        self.ocr_download.set_sensitive(bool(code) and not self.busy)
        self.ocr_remove.set_sensitive(bool(code and (self.manager.ocr_dir/(code+'.traineddata')).exists()) and not self.busy)
        for widget in [self.source,self.target,self.swap,self.refresh,self.search,self.languages,self.plan_button,self.group_download]:widget.set_sensitive(not self.busy)
    def set_progress(self,done,total):
        def apply():
            if self.closed:return False
            if total:self.progress.set_fraction(min(1,done/total));self.progress.set_text(f'{done/1048576:.1f} / {total/1048576:.1f} MiB')
            else:self.progress.pulse();self.progress.set_text(f'{done/1048576:.1f} MiB indirildi')
            self.progress.set_show_text(True);return False
        GLib.idle_add(apply)
    def run(self,work,success):
        if self.busy:return
        self.busy=True;self.cancel.clear();self.stop.set_sensitive(True);self.progress.set_fraction(0);self.message.set_text('İşlem sürüyor…');self.update()
        def worker():
            try:result=work();error=None
            except Exception as exc:result=None;error=str(exc) if isinstance(exc,ModelError) else 'İşlem tamamlanamadı: '+type(exc).__name__+'. Ağ bağlantısını ve model desteğini kontrol edin.'
            def done():
                if self.closed:return False
                self.busy=False;self.stop.set_sensitive(False);self.message.set_text(error or success);self.update();return False
            GLib.idle_add(done)
        threading.Thread(target=worker,daemon=True).start()
    def download_model(self):
        source,target=self.values()
        plan=self.manager.plan(pairs=[(source,target)])
        self.run(lambda:self.install_plan(plan),'Gerekli modeller indirildi. Kullanmak için “Bu çifti kullan” düğmesine basın.')
    def verify_model(self):
        source,target=self.values()
        def work():
            path=self.manager.route(source,target)
            if not path or not all(self.manager.verify(a,b) for a,b in zip(path,path[1:])):raise ModelError('Model doğrulanamadı. Yeniden indirin.')
        self.run(work,'Yerel dosyaların SHA-256 bütünlüğü doğrulandı. Katalog yayıncı hash değeri sağlamaz.')
    def remove_model(self):
        self.manager.remove(*self.values());self.message.set_text('Seçilen model kaldırıldı.');self.update()
    def use_pair(self):
        source,target=self.values()
        self.manager.select(source,target)
        if self.on_change:self.on_change(source,target)
        self.message.set_text('Dil çifti kaydedildi.');self.update()
    def download_ocr(self):
        source,_=self.values();self.run(lambda:self.manager.install_ocr(source,self.set_progress,self.cancel),'Kaynak dilin OCR verisi indirildi.')
    def remove_ocr(self):
        self.manager.remove_ocr(self.values()[0]);self.message.set_text('Uygulamanın indirdiği OCR verisi kaldırıldı.');self.update()
    def install_plan(self,plan,with_ocr=False):
        if plan['unavailable']:raise ModelError('Bazı yönler desteklenmiyor: '+', '.join(plan['unavailable']))
        for pair in plan['models']:
            if self.cancel.is_set():raise ModelError('İndirme iptal edildi.')
            GLib.idle_add(self.message.set_text,pair.label+' · model kontrolü / indirme')
            if not self.manager.installed(pair.source,pair.target) or not self.manager.verify(pair.source,pair.target):
                self.manager.install(pair.source,pair.target,self.set_progress,self.cancel)
        if with_ocr:
            for code in plan['ocr']:
                if self.cancel.is_set():raise ModelError('İndirme iptal edildi.')
                if not self.manager.ocr_installed(code):
                    GLib.idle_add(self.message.set_text,tr_name(code)+' · OCR indiriliyor')
                    self.manager.install_ocr(code,self.set_progress,self.cancel)
    def show_group_plan(self):
        try:plan=self.manager.plan(languages=self.selected_languages)
        except ModelError as exc:self.message.set_text(str(exc));return
        from sozly import describe_plan
        import contextlib,io
        stream=io.StringIO()
        with contextlib.redirect_stdout(stream):describe_plan(plan,self.manager)
        dialog=Gtk.Window(title='Sozly · İndirme planı');dialog.set_transient_for(self);dialog.set_default_size(660,470);dialog.set_border_width(12)
        scroll=Gtk.ScrolledWindow();view=Gtk.TextView();view.set_editable(False);view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR);view.get_buffer().set_text(stream.getvalue())
        scroll.add(view);dialog.add(scroll);dialog.show_all()
    def download_group(self):
        codes=list(self.selected_languages)
        try:plan=self.manager.plan(languages=codes)
        except ModelError as exc:self.message.set_text(str(exc));return
        def work():
            self.install_plan(plan,with_ocr=True);self.manager.select(*plan['default']);self.manager.remember_languages(codes)
            def changed():
                self.source.set_active_id(plan['default'][0]);self.target.set_active_id(plan['default'][1])
                if self.on_change:self.on_change(*plan['default'])
            GLib.idle_add(changed)
        self.run(work,'Seçilen diller ve gerekli bağlantılar hazır. İlk iki dil varsayılan yön olarak kaydedildi.')
    def refresh_catalog(self):
        def refresh():
            self.manager.refresh_catalog(self.set_progress,self.cancel)
            GLib.idle_add(self.fill_combos);GLib.idle_add(self.fill_languages)
        self.run(refresh,'Resmî katalog güncellendi. Hiçbir model otomatik indirilmedi.')

def show_settings(parent=None,on_change=None,manager=None):
    return SettingsWindow(manager=manager,parent=parent,on_change=on_change)

if __name__=='__main__':
    window=show_settings();window.connect('destroy',lambda *_:Gtk.main_quit());Gtk.main()
