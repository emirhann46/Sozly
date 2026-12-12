#!/usr/bin/env python3
"""Shared setup/translation CLI and platform UI launcher."""
import argparse
import locale
import os
from pathlib import Path
import sys
import threading
from community_models import Manager, ModelError, DownloadCancelled, APP_ID


def show_pairs(manager):
    print('Resmî Argos kataloğundaki doğrudan dil çiftleri (kaynak → hedef):')
    for pair in sorted(manager.pairs.values(),key=lambda p:p.label):
        print(f'  {pair.key:8}  {pair.label}  [model {pair.version}]')
    print(f'\n{len(manager.languages())} dil, {len(manager.pairs)} yön. Her yön ayrı indirilir.')


def progress(done,total):
    suffix=f' / {total/1048576:.1f} MiB' if total else ' MiB'
    print(f'\r  {done/1048576:.1f}'+suffix, end='',file=sys.stderr,flush=True)


def setup_plan(args,manager):
    pairs=args.pair or []
    languages=[code.strip() for code in (args.requested_languages or '').split(',') if code.strip()]
    if args.language_codes:
        if len(args.language_codes)!=2:raise ModelError('Kısa biçim iki kod bekler: setup tr en. Çoklu dil: --languages tr,en,es')
        pairs=pairs+['-'.join(args.language_codes)]
    if not pairs and not languages:
        system=(locale.getlocale()[0] or 'en').split('_')[0].lower()
        suggested=f'{system}-en' if system!='en' and system+'-en' in manager.pairs else 'en-tr'
        if not sys.stdin.isatty():raise ModelError('Bir çift seçin: setup --pair '+suggested+' (tümü: setup --list)')
        print(f'Önerilen çift: {suggested}. Tüm seçenekler için ? yazın.')
        value=input('Dil çifti [ör. tr-en veya tr en]: ').strip().lower()
        if value=='?':show_pairs(manager);value=input('Dil çifti: ').strip().lower()
        pairs=[(value or suggested).replace(' ','-')]
    return manager.plan(pairs=pairs,languages=languages,both=args.both),languages


def describe_plan(plan,manager,no_ocr=False):
    print('İstenen çeviri yönleri:')
    for key,path in plan['routes'].items():
        label=' → '.join(manager.language_name(code)+' ('+code+')' for code in path)
        print('  '+label+(' · İngilizce ara dil; kalite düşebilir' if len(path)>2 else ' · doğrudan'))
    print('Gerekli tekil çeviri paketleri:')
    for pair in plan['models']:
        print('  '+pair.key+' · '+pair.label+' · '+('kurulu, yeniden indirilmez' if manager.installed(pair.source,pair.target) else 'indirilecek'))
    if not no_ocr:
        print('Kaynak OCR dilleri:')
        for code in plan['ocr']:print('  '+manager.language_name(code)+' ('+code+') · '+('hazır' if manager.ocr_installed(code) else 'indirilecek'))
    if plan['unavailable']:print('Desteklenmeyen yönler: '+', '.join(plan['unavailable']))


def setup(args,manager):
    if args.refresh and not args.dry_run:manager.refresh_catalog(progress);print(file=sys.stderr)
    if args.list:show_pairs(manager);return
    try:plan,languages=setup_plan(args,manager)
    except ModelError:
        show_pairs(manager);raise
    describe_plan(plan,manager,args.no_ocr)
    if plan['unavailable']:raise ModelError('Bazı yönler için doğrudan veya İngilizce ara dil modeli yok. Hiçbir model indirilmedi.')
    if args.dry_run:
        print('\nKuru çalışma: ağ isteği yapılmadı; dosya yazılmadı.');return
    cancel=threading.Event()
    try:
        for pair in plan['models']:
            print('\n'+pair.label+' ('+pair.key+')')
            if manager.installed(pair.source,pair.target) and manager.verify(pair.source,pair.target):print('  Çeviri modeli zaten hazır.')
            else:
                manager.install(pair.source,pair.target,progress,cancel);print('\n  Model indirildi ve yerel bütünlük kaydı oluşturuldu.')
        if not args.no_ocr:
            for code in plan['ocr']:
                if manager.ocr_installed(code):print('  '+manager.language_name(code)+' OCR hazır.')
                else:
                    print('  '+manager.language_name(code)+' OCR verisi indiriliyor…')
                    manager.install_ocr(code,progress,cancel);print('\n  Kaynak OCR hazır.')
        manager.select(*plan['default'])
        if languages:manager.remember_languages(languages)
    except KeyboardInterrupt:
        cancel.set();raise ModelError('İndirme iptal edildi; tamamlanmayan geçici dosyalar temizlendi.') from None
    a,b=plan['default']
    print('\nVarsayılan yön: '+manager.language_name(a)+' → '+manager.language_name(b))
    print('Ekran yakalama için Tesseract ve işletim sistemine uygun ekran izni/bağımlılıkları da gerekir.')
    print('Başlat: '+('python' if os.name=='nt' else 'python3')+' sozly.py run')
    print('Çeviri testi: '+('python' if os.name=='nt' else 'python3')+' sozly.py translate --text "Hello"')


def main(argv=None):
    parser=argparse.ArgumentParser(description='Sozly · yerel çeviri ve açık model kurulumu')
    parser.add_argument('--list',action='store_true',help='Gerçek dil çiftlerini listele')
    sub=parser.add_subparsers(dest='command')
    p=sub.add_parser('setup',help='Yalnız seçilen çeviri ve kaynak OCR modellerini indir')
    p.add_argument('language_codes',nargs='*',help='İsteğe bağlı kaynak hedef kodları: tr en')
    p.add_argument('--pair',action='append',help='Kaynak-hedef kodları; tekrarlanabilir: --pair tr-en --pair de-es')
    p.add_argument('--languages',dest='requested_languages',help='Seçilen tüm diller arasında çeviri: tr,en,es,de')
    p.add_argument('--dry-run',action='store_true',help='Gerekli modelleri/OCR/ara dili göster; indirme veya dosya yazma')
    p.add_argument('--both',action='store_true',help='Ters yönü ve onun kaynak OCR verisini de indir')
    p.add_argument('--list',action='store_true');p.add_argument('--refresh',action='store_true',help='Önce resmî katalog metadatasını güncelle')
    p.add_argument('--no-ocr',action='store_true',help='Yalnız çeviri modelini kur (elle metin çevirisi)')
    sub.add_parser('list',help='Gerçek dil çiftlerini listele')
    p=sub.add_parser('translate',help='Seçili yerel modelle çevir; metin ağa gönderilmez')
    p.add_argument('--text',help='Çevrilecek metin; verilmezse stdin okunur')
    p.add_argument('--source');p.add_argument('--target')
    sub.add_parser('models',help='İndirilmiş modelleri göster')
    p=sub.add_parser('remove',help='İndirilen bir modeli kaldır');p.add_argument('--pair',required=True)
    p=sub.add_parser('run',help='Ekran uygulamasını aç');p.add_argument('--ui',choices=['gtk','portable']);p.add_argument('--capture',action='store_true',help='Doğrudan ekran seçimini başlat')
    p=sub.add_parser('settings',help='Dil ayarlarını aç');p.add_argument('--ui',choices=['gtk','portable'])
    args=parser.parse_args(argv)
    try:
        manager=Manager()
        if getattr(args,'list',False) and args.command!='setup':
            show_pairs(manager);return 0
        if args.command in ('list',):show_pairs(manager)
        elif args.command=='setup':setup(args,manager)
        elif args.command=='models':
            rows=manager.installed_pairs()
            for row in rows:print(f'{row["source"]}-{row["target"]}: {row["label"]} · {row["version"]}')
            if not rows:print('Henüz model indirilmedi. sozly.py setup --list')
        elif args.command=='remove':
            parts=args.pair.split('-')
            if len(parts)!=2:raise ModelError('Çift biçimi: tr-en')
            manager.remove(*parts);print('Seçilen model kaldırıldı.')
        elif args.command=='translate':
            if bool(args.source)!=bool(args.target):raise ModelError('--source ve --target birlikte verilmelidir.')
            text=args.text if args.text is not None else sys.stdin.read()
            print(manager.translate(text,args.source,args.target))
        elif args.command in ('run','settings',None):
            ui=getattr(args,'ui',None) or ('gtk' if sys.platform.startswith('linux') else 'portable')
            if ui=='portable':
                from portable import main as run
                run(capture=getattr(args,'capture',False))
            else:
                if args.command=='settings':
                    import gi;gi.require_version('Gtk','3.0')
                    from gi.repository import Gtk
                    from settings import show_settings
                    window=show_settings(manager=manager);window.connect('destroy',lambda *_:Gtk.main_quit());Gtk.main()
                else:
                    from overlay import main as run
                    run(capture=getattr(args,'capture',False))
        return 0
    except (ModelError,DownloadCancelled) as exc:
        print('Hata: '+str(exc),file=sys.stderr)
        if args.command=='setup':print('Desteklenen çiftler: python3 sozly.py setup --list',file=sys.stderr)
        return 2
    except ImportError as exc:
        print('Eksik bağımlılık: '+str(exc)+'. README kurulum adımlarını tamamlayın.',file=sys.stderr);return 2
    except KeyboardInterrupt:
        print('\nİşlem iptal edildi.',file=sys.stderr);return 130

if __name__=='__main__':raise SystemExit(main())
