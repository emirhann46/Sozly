"""Local screen recognition. Pixel data stays in memory and goes to Tesseract via stdin."""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter,defaultdict
from dataclasses import dataclass,replace
from pathlib import Path
import io
import os
import shutil
import subprocess
from PIL import Image, ImageFilter, ImageOps

_TOOL=shutil.which(os.getenv('TESSERACT_CMD','tesseract')) or os.getenv('TESSERACT_CMD','tesseract')
_DATA=None

@dataclass(frozen=True)
class _Token:
    x:int
    y:int
    w:int
    h:int
    text:str
    confidence:float

    @property
    def right(self):return self.x+self.w
    @property
    def bottom(self):return self.y+self.h

def _read(gray,scale,mode,tool,data,languages):
    width=max(1,round(gray.width*scale))
    height=max(1,round(gray.height*scale))
    method=Image.Resampling.BICUBIC if mode==11 else Image.Resampling.LANCZOS
    resized=gray.resize((width,height),method)
    stream=io.BytesIO()
    resized.save(stream,'PPM')
    args=[str(tool),'stdin','stdout']
    if data is not None:args+=['--tessdata-dir',str(data)]
    args+=['-l',languages,'--psm',str(mode),'--dpi','144','-c','tessedit_create_tsv=1']
    result=subprocess.run(args,input=stream.getvalue(),capture_output=True,
                          env=dict(os.environ,OMP_THREAD_LIMIT='1'),timeout=26)
    if result.returncode:raise RuntimeError('OCR')
    # Tesseract reports pixel edges in the rounded, resized raster. Map
    # each edge once, using its actual axis ratio. Independently rounding
    # top + height can move a baseline by one pixel, even for adjacent words.
    sx,sy=gray.width/width,gray.height/height
    tokens=[]
    for line in result.stdout.decode(errors='replace').splitlines():
        p=line.split('\t',11)
        if len(p)!=12 or p[0]!='5':continue
        text=p[11].strip()
        if not text:continue
        score=float(p[10])
        left,top,box_width,box_height=map(int,p[6:10])
        x,y=max(0,round(left*sx)),max(0,round(top*sy))
        w=min(gray.width,round((left+box_width)*sx))-x
        h=min(gray.height,round((top+box_height)*sy))-y
        if w<1 or h<1:continue
        tokens.append(_Token(x,y,w,h,text,score))
    return _join_punctuation(tokens)

def _join_punctuation(tokens):
    words=[]
    for i,w in enumerate(tokens):
        if not any(ch.isalnum() for ch in w.text):
            # A single tall stroke is often read as a vertical bar. Only
            # accept it as the pronoun in unambiguous leading contexts.
            if (w.text=='|' and i+1<len(tokens) and tokens[i+1].text.lower() in
                    ('am','have','will','can','was','would','do','did','think')
                    and 0<=tokens[i+1].x-w.right<=w.h and abs(tokens[i+1].y-w.y)<w.h):
                w=replace(w,text='I')
            elif words and w.text in ('.',',','!','?',':',';','…','%','?!'):
                prev=words[-1]
                if (0<=w.x-prev.right<=max(4,.4*prev.h) and prev.y-2<=w.y<=prev.bottom+2
                    and not prev.text.endswith(w.text)):
                    words[-1]=replace(prev,w=w.right-prev.x,text=prev.text+w.text)
                continue
            else:continue
        if w.h>=4 and (w.confidence>=10 or len(w.text)>=3):words.append(w)
    return words

def _overlap(a,b):
    dx=min(a.right,b.right)-max(a.x,b.x)
    dy=min(a.bottom,b.bottom)-max(a.y,b.y)
    return dx>.48*min(a.w,b.w) and dy>.48*min(a.h,b.h)

_FOLD=str.maketrans('çğıöşüİÇĞÖŞÜ','cgiosuiCGOSU')
def _prefer(primary,alternate):
    a,b=primary.text,alternate.text
    # Restore punctuation and a leading glyph lost by sparse segmentation,
    # but only when the other pass sees the very same word and its edge
    # actually extends into a larger box.
    if alternate.confidence>=80 and alternate.w>=primary.w:
        if b.rstrip('.!?…,:;”»')==a and len(b)>len(a):return True
        if (b.endswith(a) and len(b)==len(a)+1 and b[0].isalpha()
                and alternate.x<primary.x and abs(primary.right-alternate.right)<4
                and alternate.w-primary.w<=primary.h*1.25):return True
    if abs(primary.w-alternate.w)>max(4,.24*primary.w):return False
    if alternate.confidence>=75:
        # Prefer a retained diacritic over an otherwise identical spelling.
        same=a.translate(_FOLD).casefold()==b.translate(_FOLD).casefold()
        if same and a.isascii()!=b.isascii():return not b.isascii()
        if b.strip('%').isdigit() and '%' in b and a.isdigit():
            if a.endswith(b.strip('%')):return True
        if same and b[0].isupper() and not a[0].isupper() and alternate.confidence>primary.confidence:
            return True
    return alternate.confidence>max(75,primary.confidence+10)

def _continuous_ink(gray,whole,parts):
    """Recover a split label only if another pass sees the missing glyphs."""
    if gray is None or len(parts)!=2 or whole.confidence<85:return False
    left,right=sorted(parts,key=lambda w:w.x)
    if not (whole.text.startswith(left.text) and whole.text.endswith(right.text)
            and len(whole.text)>len(left.text)+len(right.text)
            and abs(whole.x-left.x)<=2 and abs(whole.right-right.right)<=2
            and left.right+max(3,.2*whole.h)<right.x):
        return False
    # Do not join words separated by whitespace, even if the second pass
    # has classified the entire area as a single word.
    gap=gray.crop((left.right,whole.y,right.x,whole.bottom))
    low,high=gap.getextrema()
    if high-low<48:return False
    columns,_=gap.point(lambda v:255 if v<(low+high)/2 else 0).getprojection()
    blank=0
    for column in columns:
        blank=0 if column else blank+1
        if blank>max(2,.22*whole.h):return False
    return True

def _tighten_vertical(gray,word):
    # Tesseract may include a few empty rows on either side of one word.
    # Trim only uniform paper on the contrast-normalized background. Never
    # infer an offset from the font or alter descenders and accents.
    if gray is None or word.h<10 or word.w<8:return word
    ink=gray.crop((word.x,word.y,word.right,word.bottom))
    low,high=ink.getextrema()
    if high-low<45:return word
    _,rows=ink.point([255 if i<high-10 else 0 for i in range(256)]).getprojection()
    if not any(rows):return word
    limit=min(4,word.h//5)
    above=min(limit,rows.index(1))
    below=min(limit,rows[::-1].index(1))
    if not above and not below:return word
    return replace(word,y=word.y+above,h=word.h-above-below)

def _merge(sparse,block,gray=None):
    # Sparse segmentation keeps menus and separate columns independent.
    # Block segmentation recovers very short labels, isolated digits and
    # cases where the sparse pass has fused a short word into its neighbor.
    # Bin by vertical bands so a long page does not require comparing
    # every pair of words. Never replace two sparse words with one box.
    bands=defaultdict(list)
    for b in block:
        for band in range(b.y//32,b.bottom//32+1):bands[band].append(b)
    matches=[]
    claimed=Counter()
    parts=defaultdict(list)
    for a in sparse:
        neighbors={b for band in range(a.y//32,a.bottom//32+1) for b in bands[band]}
        overlap=[b for b in neighbors if _overlap(a,b)]
        matches.append(overlap)
        claimed.update(overlap)
        for b in overlap:parts[b].append(a)
    # Large type with diacritics can be split into a full-size baseline
    # and multiple tiny overlapping boxes above it. Reunite those glyphs
    # only on strong whole-word evidence from the second pass.
    output=[]
    fragments=set()
    for b,candidates in parts.items():
        if b.h<20 or b.confidence<85 or len(candidates)<2:continue
        if any(w in fragments for w in candidates):continue
        if _continuous_ink(gray,b,candidates):
            output.append(b)
            fragments.update(candidates)
            continue
        if len(candidates)<3:continue
        if any(w.x<b.x-4 or w.right>b.right+4 or w.bottom>b.bottom+4 for w in candidates):continue
        marks=[w for w in candidates if w.h<.45*b.h and w.y<b.y+.35*b.h]
        body=sorted((w for w in candidates if w.h>=.55*b.h),key=lambda w:w.x)
        if not marks or len(body)<2:continue
        if any(v.x-u.right>.18*b.h for u,v in zip(body,body[1:])):continue
        if abs(sum(len(w.text) for w in body)-len(b.text))>1:continue
        output.append(b)
        fragments.update(candidates)
    for a,matching in zip(sparse,matches):
        if a in fragments:continue
        if not matching or any(claimed[b]>1 for b in matching):
            output.append(a)
            continue
        if len(matching)==1:
            b=matching[0]
            if _prefer(a,b):
                a=b
        elif all(b.confidence>=10 for b in matching):
            pieces=sorted(matching,key=lambda w:w.x)
            if (all(b.right<=c.x for b,c in zip(pieces,pieces[1:]))
                and ''.join(b.text for b in pieces).casefold()==a.text.casefold()):
                output.extend(pieces)
                continue
        output.append(a)
    for b in block:
        if b not in claimed and b.confidence>=42 and b.h<120 and b.w<max(64,b.h*len(b.text)*2):
            output.append(b)
    tight=(_tighten_vertical(gray,w) for w in output)
    return [(w.x,w.y,w.w,w.h,w.text) for w in tight]

def recognize(image,*,tool=_TOOL,data=_DATA,languages='eng',region=False):
    gray=image.convert('L')
    lo,hi=gray.getextrema()
    if hi-lo<15:return []
    # Invert dark surfaces independently so a dark side panel on a light
    # page doesn't force a choice of one theme for the entire screen.
    mask=gray.filter(ImageFilter.BoxBlur(24)).point(lambda x:255*(x<128))
    if mask.getbbox():gray=Image.composite(ImageOps.invert(gray),gray,mask)
    if region:
        gray=ImageOps.expand(ImageOps.autocontrast(gray),border=8,fill=255)
    cap=min(3400/gray.width,2300/gray.height)
    zoom=4.0 if region else 2.0
    with ThreadPoolExecutor(max_workers=2) as pool:
        tasks=[pool.submit(_read,gray,scale,mode,tool,data,languages)
               for mode,scale in ((11,min(zoom,cap)),(6,min(zoom*.875,3000/gray.width,2000/gray.height)))]
        results=[]
        for task in tasks:
            try:results.append(task.result())
            except (OSError,RuntimeError,subprocess.TimeoutExpired):results.append([])
    records=_merge(*results,gray=gray)
    if region:return [(x-8,y-8,w,h,text) for x,y,w,h,text in records]
    return records
