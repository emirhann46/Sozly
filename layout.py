"""Screen OCR and independent reading columns."""
import re,statistics
from dataclasses import dataclass
from screen_ocr import recognize

@dataclass
class Word:
    x:int
    y:int
    w:int
    h:int
    text:str
    @property
    def right(self):return self.x+self.w
    @property
    def cy(self):return self.y+self.h/2
    def rect(self):return (self.x,self.y,self.w,self.h)
class Line(Word):
    def __init__(self,parts):
        self.words=parts
        x=parts[0].x;y=min(w.y for w in parts)
        super().__init__(x,y,max(w.right for w in parts)-x,max(w.y+w.h for w in parts)-y,' '.join(w.text for w in parts))
        self.edge=max(55,min(82,self.h*4))
        # A short word and an accented neighbour share one visual text
        # band. Keep the original ink boxes intact for OCR and hit testing.
        group=object()
        for index,word in enumerate(parts):
            word._highlight=(group,index,self.y,self.h)
    def zone(self,x,y):
        if not self.y-4<=y<=self.y+self.h+4:return None
        if self.right<x<=self.right+self.edge:return self
        if self.x-4<=x<=self.right:
            w=min(self.words,key=lambda w:max(0,w.x-x,x-w.right))
            if w.x-4<=x<=w.right+4:return w
        return None
def highlight_rects(items):
    """Group contiguous selected words on a line into one unpadded box.

    The band's top and bottom remain stationary while extending a selection.
    Use the original line and word index so neither a skipped word nor a
    separate column is painted. Line and standalone Word objects also work.
    """
    runs=[]
    last=None
    for item in items:
        band=getattr(item,'_highlight',None)
        if band is None:
            runs.append(item.rect())
        else:
            row,index,top,height=band
            if last is not None and row==last[0] and index==last[1]+1:
                left,_,width,_=runs[-1]
                runs[-1]=(left,top,max(left+width,item.right)-left,height)
            else:
                runs.append((item.x,top,item.w,height))
        last=band
    return runs

def lines(words):
    rows=[]
    for w in sorted(words,key=lambda w:w.cy):
        for row in reversed(rows[-5:]):
            avg=statistics.median(i.cy for i in row)
            height=statistics.median(i.h for i in row)
            # A short x-height word can sit entirely inside the height
            # of a capital or a word with both an accent and a descender.
            tolerance=max(4,min(w.h,height)*.48,min(abs(w.h-height)/2,min(w.h,height)*.65))
            if abs(w.cy-avg)<=tolerance:
                row.append(w);break
        else:rows.append([w])
    result=[]
    for row in rows:
        groups=[[]]
        for w in sorted(row,key=lambda i:i.x):
            prev=groups[-1][-1] if groups[-1] else None
            if prev and w.x-prev.right>min(46,max(18,1.65*min(prev.h,w.h))):groups.append([])
            groups[-1].append(w)
        chunks=[Line(q) for q in groups]
        for a,b in zip(chunks,chunks[1:]):a.edge=min(a.edge,b.x-a.right-6)
        result+=chunks
    return sorted(result,key=lambda r:(r.cy,r.x))
def hit(rows,x,y):
    options=[r for r in rows if r.x-5<=x<=r.right+r.edge and abs(r.cy-y)<=r.h/2+5]
    # A line ending's generous click area may overlap the next column
    # when its baseline is offset. Prefer actual text over a line handle.
    def rank(r):
        inside=r.x<=x<=r.right
        vertical=max(0,r.y-y,y-r.y-r.h)
        return (not inside,vertical,abs(r.cy-y))
    for r in sorted(options,key=rank):
        item=r.zone(x,y)
        if item:return r,item
    return None,None
def drag(rows,anchor,y):
    """Follow one reading column from either end, including short final lines."""
    sign=1 if y>anchor.cy else -1
    selected=[anchor]
    # A wide first line can overlap several unrelated labels below it.
    # Compare left edges and choose one candidate per baseline. Ranking also
    # prevents a slightly taller sidebar label from winning by its y alone.
    bands=[]
    for r in sorted(rows,key=lambda r:sign*(r.cy-anchor.cy)):
        dy=sign*(r.cy-anchor.cy)
        if dy<max(5,min(anchor.h,r.h)*.6) or dy>abs(y-anchor.cy)+r.h*.55:continue
        indent=abs(r.x-anchor.x)
        if indent>max(54,min(88,3.2*max(anchor.h,r.h))):continue
        if not bands or abs(r.cy-bands[-1][0].cy)>max(5,min(r.h,bands[-1][0].h)*.6):
            bands.append([])
        bands[-1].append(r)
    for band in bands:
        prev=selected[-1]
        r=min(band,key=lambda row:(abs(row.x-anchor.x)+abs(row.x-prev.x),abs(row.h-anchor.h)))
        step=sign*(r.cy-prev.cy)
        if step>max(56,3.1*max(prev.h,r.h)):break
        if step>=max(5,min(prev.h,r.h)*.6):selected.append(r)
    return sorted(selected,key=lambda r:r.cy)

def _touching_rows(first,second):
    """Wrap lines within one paragraph, not across headings or blank rows."""
    a=statistics.median(w.h for w in first.words)
    b=statistics.median(w.h for w in second.words)
    height=max(a,b)
    if height>max(1.75*min(a,b),min(a,b)+5):return False
    if second.cy-first.cy>max(22,2.6*height):return False
    # An unpunctuated, narrow standalone heading is usually its own block.
    if len(first.words)==1 and first.w<3*height and first.w<second.w*.35:
        return first.text.endswith((',',':','-'))
    return True

_ABBREVIATIONS={
    'dr','mr','mrs','ms','prof','sr','jr','st','vs','fig','no','e.g','i.e',
    'doç','yrd','sn','av','bkz','vb','vd','örn','mah','cad','sok','tel',
}

def _ends(text,following):
    token=text.rstrip('”’"\')]}»')
    if token.endswith(('!','?','…','...','。','！','？')):return True
    if not token.endswith('.'):return False
    head=token[:-1]
    if head.lower() in _ABBREVIATIONS:return False
    if following:
        # Names and initials, and numbers in dates or ordinal expressions.
        if re.fullmatch(r'(?:[A-ZÇĞİÖŞÜ]\.)*[A-ZÇĞİÖŞÜ]',head) and following[0].isupper():return False
        if head.isdigit() and following[0].islower():return False
    return True

def sentence(rows,row,item):
    """Return the sentence surrounding a clicked word in reading order."""
    if row is None or item is None:return []
    if isinstance(item,Line):item=row.words[-1]
    above=drag(rows,row,-1)
    below=drag(rows,row,max(r.cy for r in rows))
    start=len(above)-1
    while start and _touching_rows(above[start-1],above[start]):start-=1
    stop=1
    while stop<len(below) and _touching_rows(below[stop-1],below[stop]):stop+=1
    words=[w for r in above[start:-1]+below[:stop] for w in r.words]
    a=words.index(item);b=a+1
    while a and not _ends(words[a-1].text,words[a].text):a-=1
    while b<len(words) and not _ends(words[b-1].text,words[b].text):b+=1
    return words[a:b]

def span(rows,row,item,x,y):
    """Select an inclusive word range; constrain the endpoint to the anchor column."""
    if row is None or item is None:return []
    chosen=drag(rows,row,y)
    if isinstance(item,Line):return [w for line in chosen for w in line.words]
    end=chosen[-1] if y>=row.cy else chosen[0]
    target=min(end.words,key=lambda w:max(0,w.x-x,x-w.right))
    ordered=[w for r in chosen for w in r.words]
    a,b=sorted((ordered.index(item),ordered.index(target)))
    return ordered[a:b+1]

def scan(image,**options):
    return lines([Word(*record) for record in recognize(image,**options)])

def scan_region(image,x1,y1,x2,y2,**options):
    """Re-read the selected rectangle from the original image at higher zoom."""
    left,right=sorted((round(x1),round(x2)))
    top,bottom=sorted((round(y1),round(y2)))
    left=max(0,left);top=max(0,top)
    right=min(image.width,right);bottom=min(image.height,bottom)
    if right-left<3 or bottom-top<3:return []
    crop=image.crop((left,top,right,bottom))
    words=[]
    for x,y,w,h,text in recognize(crop,region=True,**options):
        x0=max(0,x);y0=max(0,y)
        x_end=min(crop.width,x+w);y_end=min(crop.height,y+h)
        if x_end>x0 and y_end>y0:
            words.append(Word(left+x0,top+y0,x_end-x0,y_end-y0,text))
    return lines(words)
