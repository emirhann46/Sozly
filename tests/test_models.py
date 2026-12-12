import hashlib
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
import zipfile
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import community_models as cm

class Models(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.manager=cm.Manager(config_home=self.root/'config',data_home=self.root/'data')
    def package(self,extra=None,source="en",target="es"):
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,'w') as archive:
            files={'translate/metadata.json':json.dumps({'from_code':source,'to_code':target}),
                   'translate/model/model.bin':b'test model','translate/model/shared_vocabulary.txt':'words',
                   'translate/sentencepiece.model':b'test tokenizer','translate/README.md':'upstream license notice',
                   'translate/stanza/weights.pt':b'excluded','translate/code.py':b'excluded'}
            files.update(extra or {})
            for name,data in files.items():archive.writestr(name,data)
        return stream.getvalue()
    def installer(self,content):
        def download(url,path,**options):
            path.write_bytes(content);return hashlib.sha256(content).hexdigest()
        return patch.object(cm,'_download',download)
    def test_real_catalog_and_language_search_are_local(self):
        self.assertEqual(len(self.manager.languages()),50)
        self.assertGreaterEqual(len(self.manager.pairs),100)
        self.assertEqual(self.manager.languages('tur'),[('tr','Turkish')])
        self.assertEqual(self.manager.pair('tr','en').label,'Turkish → English')
        self.assertFalse(self.manager.data_dir.exists())
    def test_install_verify_remember_remove_and_license(self):
        with self.installer(self.package()):self.manager.install('en','es')
        path=self.manager.model_dir/'en-es'
        self.assertTrue(self.manager.verify('en','es'))
        self.assertTrue((path/'README.md').exists())
        self.assertFalse((path/'stanza').exists());self.assertFalse((path/'code.py').exists())
        self.manager.select('en','es')
        restored=cm.Manager(config_home=self.root/'config',data_home=self.root/'data')
        self.assertEqual(restored.settings,{'source':'en','target':'es'})
        self.assertEqual(len(restored.installed_pairs()),1)
        (path/'model/model.bin').write_bytes(b'changed')
        self.assertFalse(restored.verify('en','es'))
        restored.remove('en','es');self.assertFalse(restored.installed('en','es'))
    def test_unsafe_archive_rejected_and_previous_model_kept(self):
        with self.installer(self.package()):self.manager.install('en','es')
        for extra in [{'translate/../../escape':b'bad'},{'/absolute':b'bad'},{'translate\\escape':b'bad'}]:
            with self.subTest(extra=extra),self.installer(self.package(extra)),self.assertRaises(cm.ModelError):
                self.manager.install('en','es')
            self.assertTrue(self.manager.verify('en','es'))
            self.assertEqual(list(self.manager.model_dir.glob('.download-*')),[])
    def test_unpacked_size_is_limited(self):
        with self.installer(self.package()),patch.object(cm,'MAX_UNPACKED',4),self.assertRaises(cm.ModelError):self.manager.install('en','es')
        self.assertFalse(self.manager.installed('en','es'))
        self.assertEqual(list(self.manager.model_dir.glob('.download-*')),[])
    def test_mismatched_pair_rejected(self):
        wrong=self.package({'translate/metadata.json':json.dumps({'from_code':'tr','to_code':'en'})})
        with self.installer(wrong),self.assertRaises(cm.ModelError):self.manager.install('en','es')
    def test_unknown_pair_does_not_download(self):
        with patch.object(cm,'_download') as download,self.assertRaises(cm.ModelError):self.manager.install('zz','en')
        download.assert_not_called()
    def test_language_plan_is_deduplicated_and_english_is_only_a_hub(self):
        plan=self.manager.plan(languages=['tr','es','de'])
        self.assertEqual(len(plan['models']),6)
        self.assertEqual(len({p.key for p in plan['models']}),6)
        self.assertEqual(plan['routes']['tr-es'],['tr','en','es'])
        self.assertEqual(plan['ocr'],['tr','es','de'])
        self.assertEqual(plan['default'],('tr','es'))
        self.assertFalse(plan['unavailable'])
        self.assertFalse(self.manager.data_dir.exists())
        repeated=self.manager.plan(pairs=['tr-fr','tr-fr'],both=True)
        self.assertEqual(len(repeated['models']),4)
        self.assertEqual(len(repeated['requested']),2)

    def test_installed_indirect_route_and_persistence(self):
        from types import SimpleNamespace
        for a,b in [('tr','en'),('en','es')]:
            with self.installer(self.package(source=a,target=b)):self.manager.install(a,b)
        self.assertEqual(self.manager.route('tr','es'),['tr','en','es'])
        self.assertTrue(self.manager.can_translate('tr','es'))
        self.assertFalse(self.manager.can_translate('es','tr'))
        self.manager.select('tr','es')
        restored=cm.Manager(config_home=self.root/'config',data_home=self.root/'data')
        self.assertEqual(restored.settings['source'],'tr')
        self.assertEqual(restored.settings['target'],'es')
        class Engine:
            def __init__(self,tag):self.tag=tag
            def translate_batch(self,batches,**kwargs):
                return [SimpleNamespace(hypotheses=[[self.tag]+tokens]) for tokens in batches]
        for key in ['tr-en','en-es']:
            self.manager._cache[key]=(Engine(key),lambda s:s.split(),lambda t:' '.join(t))
        self.assertEqual(self.manager.translate('sample','tr','es'),'en-es tr-en sample')
        self.manager.remove('tr','en')
        self.assertFalse(self.manager.can_translate('tr','es'))

    def test_cli_dry_run_does_not_write(self):
        import subprocess,os
        result=subprocess.run([sys.executable,str(Path(cm.__file__).with_name('sozly.py')),'setup',
            '--languages','tr,en,es,de','--dry-run','--refresh'],capture_output=True,text=True,
            env=dict(os.environ,SOZLY_CONFIG_HOME=str(self.root/'config'),SOZLY_DATA_HOME=str(self.root/'data'),PYTHONDONTWRITEBYTECODE='1'))
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('Kuru çalışma',result.stdout)
        self.assertIn('İngilizce ara dil',result.stdout)
        self.assertFalse((self.root/'config').exists());self.assertFalse((self.root/'data').exists())

    def test_url_allowlist(self):
        for url in ['http://argos-net.com/v1/a','https://argos-net.com.evil/v1/a','https://user@argos-net.com/v1/a',
                    'https://raw.githubusercontent.com/other/repo/main/x','https://argos-net.com/other/a']:
            with self.subTest(url=url),self.assertRaises(cm.ModelError):cm._check_url(url)
        cm._check_url(cm.CATALOG_URL)
        cm._check_url('https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/eng.traineddata')
    def test_partial_and_cancelled_downloads_are_cleaned(self):
        class Response(io.BytesIO):
            headers={'Content-Length':'10'}
            def geturl(self):return 'https://argos-net.com/v1/test'
        destination=self.root/'partial'
        for cancelled in [False,True]:
            cancel=threading.Event()
            if cancelled:cancel.set()
            with patch.object(cm.urllib.request,'build_opener') as opener:
                opener.return_value.open.return_value=Response(b'short')
                with self.assertRaises(cm.ModelError):cm._download('https://argos-net.com/v1/test',destination,cancel=cancel)
            self.assertFalse(destination.exists())
    def test_does_not_save_text(self):
        self.assertEqual(self.manager.translate(''),'')
        with self.assertRaises(cm.ModelError):self.manager.translate('private source text','en','es')
        self.assertFalse(self.manager.config_dir.exists())
        self.assertFalse(self.manager.data_dir.exists())

if __name__=='__main__':unittest.main()
