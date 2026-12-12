"""Offline translation and explicit, isolated model/OCR downloads.

Only catalog/model/OCR requests use the network. Screen text is never uploaded.
Third-party packages and models are installed separately, never vendored here.
"""
from __future__ import annotations
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import subprocess
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
import zipfile

APP_ID = 'io.github.emirhann46.Sozly'
CATALOG_URL = 'https://raw.githubusercontent.com/argosopentech/argospm-index/main/index.json'
CATALOG_SOURCE = 'https://github.com/argosopentech/argospm-index'
ROOT = Path(__file__).resolve().parent
MAX_DOWNLOAD = 512 * 1024 * 1024
MAX_UNPACKED = 1024 * 1024 * 1024
OCR_CODES = dict(zip(
    'ar az bg bn ca cs da de el en eo es et eu fa fi fr ga gl he hi hu id it ja ko ky lt lv ms nb nl pb pl pt ro ru sk sl sq sv sw th tl tr uk ur vi zh zt'.split(),
    'ara aze bul ben cat ces dan deu ell eng epo spa est eus fas fin fra gle glg heb hin hun ind ita jpn kor kir lit lav msa nor nld por pol por ron rus slk slv sqi swe swa tha tgl tur ukr urd vie chi_sim chi_tra'.split()))

class ModelError(RuntimeError):
    pass

class DownloadCancelled(ModelError):
    pass

def _default_dirs():
    home=Path.home()
    if os.name=='nt':
        return (Path(os.getenv('APPDATA',home/'AppData/Roaming'))/APP_ID,
                Path(os.getenv('LOCALAPPDATA',home/'AppData/Local'))/APP_ID)
    if sys.platform=='darwin':
        base=home/'Library/Application Support'/APP_ID
        return base/'config',base/'data'
    return (Path(os.getenv('XDG_CONFIG_HOME',home/'.config'))/APP_ID,
            Path(os.getenv('XDG_DATA_HOME',home/'.local/share'))/APP_ID)

def _file_hash(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def _json_write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    temp.replace(path)

def _check_url(url):
    parsed = urllib.parse.urlsplit(url)
    allowed = parsed.hostname == 'argos-net.com' and parsed.path.startswith('/v1/')
    allowed |= parsed.hostname == 'raw.githubusercontent.com' and (
        parsed.path == '/argosopentech/argospm-index/main/index.json' or
        re.fullmatch(r'/tesseract-ocr/tessdata_fast/main/[a-z_]+\.traineddata', parsed.path) is not None)
    if parsed.scheme != 'https' or parsed.username or parsed.password or parsed.port not in (None, 443) or not allowed:
        raise ModelError('İndirme adresi izin verilen resmî HTTPS kaynağında değil.')
    return url

class _OfficialRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        _check_url(newurl)
        return super().redirect_request(request, fp, code, msg, headers, newurl)

def _download(url, destination, *, progress=None, cancel=None, limit=MAX_DOWNLOAD, sha256=None):
    _check_url(url)
    digest = hashlib.sha256()
    total_read = 0
    request = urllib.request.Request(url, headers={'User-Agent': 'Sozly/0.1'})
    try:
        opener = urllib.request.build_opener(_OfficialRedirects)
        with opener.open(request, timeout=30) as response, destination.open('wb') as output:
            _check_url(response.geturl())
            total = int(response.headers.get('Content-Length') or 0)
            if total > limit:
                raise ModelError('İndirme izin verilen boyut sınırını aşıyor.')
            while True:
                if cancel and cancel.is_set():
                    raise DownloadCancelled('İndirme iptal edildi.')
                chunk = response.read(256 * 1024)
                if not chunk:
                    break
                total_read += len(chunk)
                if total_read > limit:
                    raise ModelError('İndirme izin verilen boyut sınırını aşıyor.')
                output.write(chunk)
                digest.update(chunk)
                if progress:
                    progress(total_read, total)
            if total and total_read != total:
                raise ModelError('İndirme eksik; yeniden deneyin.')
        actual = digest.hexdigest()
        if sha256 and actual.lower() != sha256.lower():
            raise ModelError('Modelin SHA-256 doğrulaması başarısız oldu.')
        return actual
    except (urllib.error.URLError, OSError) as exc:
        destination.unlink(missing_ok=True)
        raise ModelError('İndirme tamamlanamadı. Ağ bağlantısını ve boş alanı kontrol edin.') from exc
    except BaseException:
        destination.unlink(missing_ok=True)
        raise

@dataclass(frozen=True)
class Pair:
    source: str
    target: str
    source_name: str
    target_name: str
    version: str
    url: str
    sha256: str | None = None
    @property
    def key(self): return self.source + '-' + self.target
    @property
    def label(self): return f'{self.source_name} → {self.target_name}'

class Manager:
    def __init__(self, *, config_home=None, data_home=None):
        self.config_dir = Path(config_home or os.getenv('SOZLY_CONFIG_HOME') or
            _default_dirs()[0])
        self.data_dir = Path(data_home or os.getenv('SOZLY_DATA_HOME') or
            _default_dirs()[1])
        self.model_dir = self.data_dir/'models'
        self.ocr_dir = self.data_dir/'tessdata'
        self._cache = {}
        self._lock = threading.RLock()
        try:
            self.settings = json.loads((self.config_dir/'settings.json').read_text())
        except (OSError, ValueError):
            self.settings = {'source': 'en', 'target': 'tr'}
        self._read_catalog()
        codes={code for code,_ in self.languages()}
        if not isinstance(self.settings,dict) or self.settings.get('source') not in codes or self.settings.get('target') not in codes:
            self.settings={'source':'en','target':'tr'}

    def _read_catalog(self):
        path = self.data_dir/'catalog.json'
        if not path.exists(): path = ROOT/'data/catalog.json'
        try:
            rows = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(rows, list) or len(rows) > 2000: raise ValueError()
            pairs = {}
            for row in rows:
                a, b = row['from_code'], row['to_code']
                if not re.fullmatch(r'[a-z]{2,3}', a) or not re.fullmatch(r'[a-z]{2,3}', b): continue
                urls = [u for u in row['links'] if u.startswith('https://argos-net.com/v1/')]
                if not urls: continue
                _check_url(urls[0])
                pair = Pair(a, b, str(row['from_name'])[:70], str(row['to_name'])[:70],
                    str(row['package_version'])[:20], urls[0], row.get('sha256'))
                pairs[pair.key] = pair
            if not pairs: raise ValueError()
            self.pairs = pairs
        except (OSError, KeyError, TypeError, ValueError) as exc:
            raise ModelError('Model kataloğu okunamadı; resmî listeyi güncelleyin.') from exc

    def refresh_catalog(self, progress=None, cancel=None):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=self.data_dir, prefix='.catalog-') as temp:
            path = Path(temp)/'catalog.json'
            _download(CATALOG_URL, path, progress=progress, cancel=cancel, limit=2*1024*1024)
            # Validate before replacing the last usable catalog.
            rows = json.loads(path.read_text())
            if not isinstance(rows, list) or not rows or len(rows)>2000:
                raise ModelError('Resmî katalog beklenen biçimde değil.')
            backup = (self.data_dir/'catalog.json').read_bytes() if (self.data_dir/'catalog.json').exists() else None
            shutil.copyfile(path, self.data_dir/'catalog.json')
            try: self._read_catalog()
            except Exception:
                if backup is not None: (self.data_dir/'catalog.json').write_bytes(backup)
                else: (self.data_dir/'catalog.json').unlink(missing_ok=True)
                raise
        return len(self.pairs)

    def languages(self, search=''):
        names = {}
        for pair in self.pairs.values():
            names[pair.source] = pair.source_name
            names[pair.target] = pair.target_name
        query = search.casefold().strip()
        return sorted([(code, name) for code, name in names.items()
            if query in code.casefold() or query in name.casefold()], key=lambda x:x[1].casefold())

    def pair(self, source, target):
        try: return self.pairs[source+'-'+target]
        except KeyError: raise ModelError('Bu yön için doğrudan bir model katalogda yok. Başka bir çift seçin.') from None

    def installed(self, source, target):
        if not re.fullmatch(r'[a-z]{2,3}',source) or not re.fullmatch(r'[a-z]{2,3}',target): return False
        path = self.model_dir/(source+'-'+target)
        return (path/'model/model.bin').is_file() and ((path/'sentencepiece.model').is_file() or (path/'bpe.model').is_file()) and (path/'installed.json').is_file()

    def installed_pairs(self):
        if not self.model_dir.exists(): return []
        out = []
        for path in self.model_dir.iterdir():
            try:
                info = json.loads((path/'installed.json').read_text())
                if self.installed(info['source'],info['target']): out.append(info)
            except (OSError, KeyError, ValueError): continue
        return out

    def language_name(self, code):
        return dict(self.languages()).get(code,code)

    def route(self, source, target, installed_only=True):
        if source==target:return [source]
        def available(a,b):
            return self.installed(a,b) if installed_only else a+'-'+b in self.pairs
        if available(source,target):return [source,target]
        if source!='en' and target!='en' and available(source,'en') and available('en',target):
            return [source,'en',target]
        return []

    def can_translate(self, source, target):
        return bool(self.route(source,target))

    def installed_routes(self):
        codes=sorted({row[key] for row in self.installed_pairs() for key in ('source','target')})
        return [{'source':a,'target':b,'via':self.route(a,b),
            'label':self.language_name(a)+' → '+self.language_name(b)}
            for a in codes for b in codes if a!=b and self.route(a,b)]

    def plan(self, pairs=None, languages=None, both=False):
        """Pure local download plan. Three or more languages use an English hub.

        models contains deduplicated physical Pair objects, routes contains
        requested logical directions, ocr contains only selected input languages.
        No data is downloaded or written by this method.
        """
        known={code for code,_ in self.languages()}
        languages=list(dict.fromkeys(code.lower().strip() for code in (languages or [])))
        if any(code not in known for code in languages):raise ModelError('Bilinmeyen dil kodu. Seçenekler: setup --list')
        if languages and len(languages)<2:raise ModelError('En az iki farklı dil seçin.')
        explicit=[]
        for pair in pairs or []:
            if isinstance(pair,str):pair=pair.lower().split('-')
            if len(pair)!=2 or pair[0] not in known or pair[1] not in known or pair[0]==pair[1]:
                raise ModelError('Geçersiz dil çifti. Örnek: --pair tr-en')
            explicit.append(tuple(pair))
        requested=list(explicit)
        if both:requested.extend((b,a) for a,b in explicit)
        group=[(a,b) for a in languages for b in languages if a!=b]
        requested=list(dict.fromkeys(requested+group))
        if not requested:raise ModelError('Bir dil çifti veya en az iki dil seçin.')
        physical={};routes={};unavailable=[]
        for a,b in requested:
            if len(languages)>=3 and (a,b) in group:
                path=[a,b] if 'en' in (a,b) else [a,'en',b]
                if not all(x+'-'+y in self.pairs for x,y in zip(path,path[1:])):path=[]
            else:path=self.route(a,b) or self.route(a,b,installed_only=False)
            if not path:
                unavailable.append(a+'-'+b);continue
            routes[a+'-'+b]=path
            for x,y in zip(path,path[1:]):physical[x+'-'+y]=self.pair(x,y)
        return {'models':list(physical.values()),'ocr':list(dict.fromkeys(a for a,b in requested)),
            'routes':routes,'unavailable':unavailable,'requested':requested,
            'default':explicit[0] if explicit else (languages[0],languages[1])}

    def select(self, source, target):
        if not self.can_translate(source,target) or source==target:
            raise ModelError('Bu yön için doğrudan model veya iki İngilizce ara dil modeli önce indirilmeli.')
        self.settings = dict(self.settings,source=source,target=target)
        _json_write(self.config_dir/'settings.json', self.settings)

    def remember_languages(self, languages):
        self.settings['languages']=list(dict.fromkeys(languages))
        _json_write(self.config_dir/'settings.json',self.settings)

    def install(self, source, target, progress=None, cancel=None):
        pair = self.pair(source, target)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=self.model_dir, prefix='.download-') as temp:
            temp = Path(temp)
            archive = temp/'package.zip'
            digest = _download(pair.url, archive, progress=progress, cancel=cancel, sha256=pair.sha256)
            stage = temp/'stage'
            stage.mkdir()
            total = 0
            root_name = None
            with zipfile.ZipFile(archive) as package:
                infos = package.infolist()
                if len(infos)>20000: raise ModelError('Model arşivinde çok fazla dosya var.')
                for info in infos:
                    path = PurePosixPath(info.filename)
                    if path.is_absolute() or '..' in path.parts or '\\' in info.filename or stat.S_ISLNK(info.external_attr>>16):
                        raise ModelError('Güvensiz model arşivi reddedildi.')
                    if len(path.parts)<2: continue
                    if root_name is None: root_name=path.parts[0]
                    if path.parts[0]!=root_name: raise ModelError('Model arşivinin kök dizini geçersiz.')
                    relative = PurePosixPath(*path.parts[1:])
                    # Never unpack executables, bundled Python, Stanza, or arbitrary extra files.
                    keep = (relative.parts and relative.parts[0]=='model' and len(relative.parts)==2 and
                        relative.name in {'model.bin','config.json','shared_vocabulary.txt','source_vocabulary.txt','target_vocabulary.txt','vocabulary.json'})
                    keep |= len(relative.parts)==1 and (relative.name in {'sentencepiece.model','bpe.model','metadata.json'} or
                        relative.name.lower().startswith(('license','copying','readme')))
                    if not keep or info.is_dir(): continue
                    total += info.file_size
                    if info.file_size>768*1024*1024 or total>MAX_UNPACKED:
                        raise ModelError('Açılan model boyut sınırını aşıyor.')
                    if cancel and cancel.is_set(): raise DownloadCancelled('İndirme iptal edildi.')
                    destination = stage/str(relative)
                    destination.parent.mkdir(parents=True,exist_ok=True)
                    with package.open(info) as inp, destination.open('wb') as out:
                        shutil.copyfileobj(inp,out,1024*1024)
            try: metadata=json.loads((stage/'metadata.json').read_text())
            except (OSError,ValueError) as exc: raise ModelError('Model metadata bilgisi eksik.') from exc
            if metadata.get('from_code')!=source or metadata.get('to_code')!=target:
                raise ModelError('İndirilen model seçilen dil yönüyle eşleşmiyor.')
            if not (stage/'model/model.bin').is_file() or not ((stage/'sentencepiece.model').is_file() or (stage/'bpe.model').is_file()):
                raise ModelError('Bu modelin biçimi desteklenmiyor (CTranslate2 ve SentencePiece/BPE gerekli).')
            files = {str(p.relative_to(stage)):_file_hash(p) for p in stage.rglob('*') if p.is_file()}
            info = {'source':source,'target':target,'label':pair.label,'version':pair.version,
                'package_sha256':digest,'upstream_hash_verified':bool(pair.sha256),'files':files}
            _json_write(stage/'installed.json',info)
            target_path = self.model_dir/pair.key
            with self._lock:
                self._cache.pop(pair.key,None)
                old = temp/'previous'
                if target_path.exists(): target_path.rename(old)
                try: stage.rename(target_path)
                except BaseException:
                    if old.exists(): old.rename(target_path)
                    raise
        return info

    def verify(self, source, target):
        if not self.installed(source,target): return False
        path=self.model_dir/(source+'-'+target)
        info=json.loads((path/'installed.json').read_text())
        return all((path/name).is_file() and _file_hash(path/name)==expected
            for name,expected in info['files'].items())

    def remove(self, source, target):
        self.pair(source,target)
        with self._lock:
            self._cache.pop(source+'-'+target,None)
            shutil.rmtree(self.model_dir/(source+'-'+target),ignore_errors=True)

    def ocr_installed(self, language):
        code=OCR_CODES.get(language)
        if not code: return False
        if (self.ocr_dir/(code+'.traineddata')).is_file(): return True
        try:
            tool=shutil.which(os.getenv('TESSERACT_CMD','tesseract'))
            if not tool:return False
            result=subprocess.run([tool,'--list-langs'],capture_output=True,text=True,timeout=10)
            return code in result.stdout.splitlines()
        except (OSError,subprocess.TimeoutExpired): return False

    def install_ocr(self, language, progress=None, cancel=None):
        code=OCR_CODES.get(language)
        if not code: raise ModelError('Bu dil için OCR eşlemesi mevcut değil.')
        self.ocr_dir.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=self.ocr_dir,prefix='.download-') as temp:
            path=Path(temp)/(code+'.traineddata')
            digest=_download('https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/'+code+'.traineddata',
                path,progress=progress,cancel=cancel,limit=64*1024*1024)
            if path.stat().st_size<1024: raise ModelError('OCR verisi beklenen biçimde değil.')
            path.replace(self.ocr_dir/(code+'.traineddata'))
        return digest

    def remove_ocr(self, language):
        code=OCR_CODES.get(language)
        if code: (self.ocr_dir/(code+'.traineddata')).unlink(missing_ok=True)

    def ocr_spec(self, language):
        code=OCR_CODES.get(language)
        if not self.ocr_installed(language):
            raise ModelError('Kaynak dilin OCR verisi yok. Ayarlar → Kaynak OCR indir seçeneğini kullanın.')
        tool=shutil.which(os.getenv('TESSERACT_CMD','tesseract'))
        if not tool: raise ModelError('Tesseract sistemde kurulu değil; README bağımlılıklarına bakın.')
        return {'tool':tool,'data':str(self.ocr_dir) if (self.ocr_dir/(code+'.traineddata')).is_file() else None,'languages':code}

    def translate(self, text, source=None, target=None):
        source=source or self.settings['source'];target=target or self.settings['target']
        if not isinstance(text,str) or not text.strip(): return ''
        if len(text)>10000: raise ModelError('Bir seferde en fazla 10.000 karakter çevirilebilir.')
        if source==target: return text
        route=self.route(source,target)
        if not route:raise ModelError('Seçili yön için doğrudan veya İngilizce ara dil modelleri eksik. Ayarlar bölümünden indirin.')
        if len(route)==3:
            return self.translate(self.translate(text,route[0],route[1]),route[1],route[2])
        key=source+'-'+target
        with self._lock:
            if key not in self._cache:
                try:
                    import ctranslate2
                    import sentencepiece
                except ImportError as exc:
                    raise ModelError('Çeviri bağımlılıkları eksik. README içindeki sanal ortam adımlarını tamamlayın.') from exc
                path=self.model_dir/key
                if not self.verify(source,target): raise ModelError('Model dosyaları değişmiş veya eksik. Modeli yeniden indirin.')
                if (path/'sentencepiece.model').is_file():
                    processor=sentencepiece.SentencePieceProcessor(model_file=str(path/'sentencepiece.model'))
                    encode=lambda s:processor.encode(s,out_type=str)
                    decode=lambda t:processor.decode(t).replace('▁',' ')
                else:
                    try:
                        from sacremoses import MosesTokenizer,MosesDetokenizer,MosesPunctNormalizer
                        from subword_nmt.apply_bpe import BPE
                    except ImportError as exc: raise ModelError('BPE modeli için sacremoses ve subword-nmt gerekli.') from exc
                    moses=MosesTokenizer(lang=source); normalizer=MosesPunctNormalizer(lang=source)
                    detokenizer=MosesDetokenizer(lang=target)
                    with (path/'bpe.model').open() as stream: bpe=BPE(stream)
                    encode=lambda s:bpe.segment_tokens(moses.tokenize(normalizer.normalize(s)))
                    decode=lambda t:detokenizer.detokenize(' '.join(t).replace('@@ ','').split())
                engine=ctranslate2.Translator(str(path/'model'),device='cpu',compute_type='int8',inter_threads=1,intra_threads=min(4,os.cpu_count() or 1))
                while len(self._cache)>=2:self._cache.pop(next(iter(self._cache)))
                self._cache[key]=(engine,encode,decode)
            engine,encode,decode=self._cache[key]
            # Deliberately local splitting: no Stanza/spaCy model downloads on first use.
            lines=[]
            for paragraph in text.strip().splitlines():
                if not paragraph.strip(): lines.append(''); continue
                segments=re.split(r'(?<=[.!?。！？])\s+',paragraph.strip())
                batches=[]
                for segment in segments:
                    tokens=encode(segment)
                    batches.extend(tokens[i:i+256] for i in range(0,len(tokens),256))
                outputs=engine.translate_batch(batches,beam_size=4,max_decoding_length=512)
                lines.append(' '.join(decode(o.hypotheses[0]).strip() for o in outputs))
            return '\n'.join(lines)
