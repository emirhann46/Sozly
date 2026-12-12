"""Offline tests for text selection geometry, independent of Tesseract versions."""
import unittest
from unittest.mock import patch
from PIL import Image,ImageDraw
from layout import Word,Line,lines,hit,highlight_rects
from screen_ocr import _Token,_read,_merge,_tighten_vertical


class AlignmentTests(unittest.TestCase):
    def test_high_and_low_letters_share_band(self):
        for factor in (1,1.25,1.5,2):
            scale=lambda n:round(n*factor)
            def at(x,y,w,h,text):
                return Word(scale(x),scale(y),scale(w),scale(h),text)
            words=[at(10,10,48,24,'İğne'),at(65,18,16,12,'ve'),
                   at(87,14,32,20,'iplik'),at(250,12,64,18,'Menu')]
            body,menu=sorted(lines(words),key=lambda r:r.x)
            self.assertEqual(body.text,'İğne ve iplik')
            self.assertEqual(highlight_rects(body.words),[body.rect()])
            x,y,w,h=highlight_rects([body.words[1]])[0]
            self.assertEqual((y,h),(body.y,body.h))
            self.assertEqual((x,w),(words[1].x,words[1].w))
            self.assertEqual(highlight_rects(body.words+menu.words),[body.rect(),menu.rect()])
            self.assertEqual(len(highlight_rects([words[0],words[2]])),2)
            self.assertEqual(highlight_rects([body]),[body.rect()])

    def test_label_beats_adjacent_line_handle(self):
        left=Line([Word(10,30,76,20,'Left')])
        right=Line([Word(126,31,58,26,'Right')])
        self.assertIs(hit([left,right],131,40)[1],right.words[0])
        self.assertIs(hit([left,right],90,40)[1],left)

    def test_mapped_edges_share_bottom(self):
        with patch('screen_ocr.subprocess.run') as run:
            run.return_value.returncode=0
            run.return_value.stdout=(b'5\t1\t1\t1\t1\t1\t5\t11\t29\t19\t90\tAnna\n'
                                     b'5\t1\t1\t1\t1\t2\t41\t10\t31\t20\t90\tBird\n')
            words=_read(Image.new('L',(123,85)),2,11,'test',None,'eng')
            self.assertEqual([w.bottom for w in words],[15,15])

    def test_ink_edges_and_internal_gap(self):
        frame=Image.new('L',(140,70),248)
        draw=ImageDraw.Draw(frame)
        whole=_Token(10,10,100,36,'Testing',92)
        parts=[_Token(10,12,36,30,'Te',91),_Token(76,12,34,30,'ng',90)]
        draw.rectangle((10,12,45,41),fill=0)
        draw.rectangle((76,12,109,41),fill=0)
        self.assertEqual(len(_merge(parts,[whole],frame)),2)
        draw.rectangle((50,12,71,41),fill=0)
        self.assertEqual(_merge(parts,[whole],frame),[(10,12,100,30,'Testing')])
        draw.point((20,10),fill=8)
        draw.point((80,45),fill=8)
        self.assertEqual(_tighten_vertical(frame,whole),whole)
