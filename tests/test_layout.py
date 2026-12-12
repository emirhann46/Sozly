"""Offline geometry tests with synthetic words, no desktop or OCR model needed."""
import unittest
import layout


def tokens(row):
    return ' '.join(w.text for w in row)

class GeometryTests(unittest.TestCase):
    def fixture(self):
        words=[]
        for i,text in enumerate(['This is one. We met Dr. Smith',
                                 'in May. It cost 3.50 euros!',
                                 'Did he pay? Yes.']):
            x=330;y=30+24*i
            for w in text.split():
                words.append(layout.Word(x,y+(x%3),len(w)*8,15,w))
                x+=len(w)*8+6
            words.extend([layout.Word(10,y,36,13,'File'),layout.Word(670,y,66,14,'Details')])
        rows=layout.lines(words)
        return rows,[r for r in rows if r.x==330]

    def test_wrapped_sentence(self):
        rows,(first,second,third)=self.fixture()
        for row,item in [(first,first.words[-1]),(second,second.words[0])]:
            self.assertEqual(tokens(layout.sentence(rows,row,item)),'We met Dr. Smith in May.')
        self.assertEqual(tokens(layout.sentence(rows,second,second.words[-1])),'It cost 3.50 euros!')
        self.assertEqual(tokens(layout.sentence(rows,third,third.words[0])),'Did he pay?')
        self.assertEqual(tokens(layout.sentence(rows,third,third)),'Yes.')

    def test_precise_range(self):
        rows,(first,second,third)=self.fixture()
        a=first.words[-2];b=second.words[1]
        self.assertEqual(tokens(layout.span(rows,first,a,b.x+2,b.cy)),'Dr. Smith in May.')
        self.assertEqual(tokens(layout.span(rows,second,b,a.x+2,a.cy)),'Dr. Smith in May.')
        self.assertEqual(tokens(layout.span(rows,first,a,first.x+1,first.cy)),'This is one. We met Dr.')
        self.assertEqual(tokens(layout.span(rows,third,third,680,first.cy)),
                         ' '.join([first.text,second.text,third.text]))
        self.assertEqual(tokens(layout.span(rows,first,a,670,first.cy)),'Dr. Smith')

    def test_blank_region(self):
        from PIL import Image
        frame=Image.new('L',(220,70),240)
        self.assertEqual(layout.scan_region(frame,20,4,180,32),[])
        self.assertEqual(layout.scan_region(frame,-40,4,-10,32),[])


if __name__=='__main__':
    unittest.main()
