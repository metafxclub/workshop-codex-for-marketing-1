"""python -B tests/check_pacing.py. Run with the installed voice Python for the audio test."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]/'plugins/workshop-codex-for-marketing-1/skills/workshop-1'
sys.path.insert(0,str(SKILL/'scripts'))
import native, pacing, town_native, workshop

def cue(text='ไปกันเถอะ', **opts):
    return dict({'voice':'f02','text':text,'mood':'normal'}, **opts)

def plan(*lines, **opts):
    return workshop.validate(dict(title='ประตู', look='M2', fps=24, lines=list(lines), **opts))

class Timing(unittest.TestCase):
    def test_situations(self):
        p=plan(cue(),cue(pace='wonder',beat='reaction'),cue(mood='urgent',beat='link'),
               cue(mood='horror',beat='reveal'),cue(mood='sad'),cue(pace='auto'),pace='bright')
        actual=[pacing.direction(p,i) for i in range(6)]
        self.assertEqual([d['pace'] for d in actual],['bright','wonder','urgent','suspense','tender','balanced'])
        self.assertEqual([d['pause'] for d in actual],[.18,.54,.09,1.05,.42,.7])
        self.assertEqual(actual[2]['rate'],1)
        self.assertAlmostEqual(pacing.speech_speed(p['lines'][2],1.,actual[2]['rate']),1.085)
        self.assertEqual(pacing.speech_speed(cue(speed=.75),1.,1.04),.75)
        for pace in pacing.PACINGS:
            self.assertEqual(pacing.direction(plan(cue(pace=pace)),0)['pace'],pace)

    def test_manual_and_auto(self):
        p=plan(cue('ถึงหรือยังครับ'),cue(),cue(voice='m11',pause=0,beat='reveal'))
        self.assertEqual([pacing.direction(p,i)['reason'] for i in range(3)],['question','speaker','manual'])
        self.assertEqual(pacing.direction(p,2)['pause'],0)
        self.assertEqual(pacing.inserted(.1,70,40,1000),0)
        self.assertEqual(pacing.inserted(.1,70,40,1000,True),100)

    def test_break_validation(self):
        valid=cue('หยุด ฟัง ก่อน',breaks=[dict(after='หยุด',pause=.28),dict(after='ฟัง',pause=.12)])
        self.assertEqual(pacing.phrases(valid,1),[('หยุด',.28),('ฟัง',.12),('ก่อน',0)])
        for row in [cue(beat='x'),cue(pace=1),cue(pace='x'),cue(breaks={}),
                    cue('รอ รอ นะ',breaks=[dict(after='รอ',pause=.5)]),
                    cue('รอนะ',breaks=[dict(after='รอ',pause=.5)]),
                    cue('รอ นะ',breaks=[dict(after='นะ',pause=.5)]),
                    *[cue('รอ นะ',breaks=[dict(after='รอ',pause=x)]) for x in (True,-.01,11,None)]]:
            with self.assertRaises(ValueError):plan(row)
        with self.assertRaises(ValueError):plan(cue(),pace='no')

    def test_town(self):
        row=dict(text='ก ข ค',start=.12,end=2)
        self.assertEqual(len(list(town_native.word_timings(row))),3)
        row['parts']=[dict(text='ก ข',start=.12,end=1),dict(text='ค',start=1.35,end=2)]
        spans=list(town_native.word_timings(row))
        self.assertEqual([s[0] for s in spans],row['text'].split())
        self.assertAlmostEqual(spans[2][1][0]-spans[1][1][1],.35)

    def test_shadow(self):
        film=dict(lines=[dict(text='รอ',start=.12,dur=1),dict(text='นะ',start=1.37,dur=1)],
                  scenes=[dict(name='a',start=0,end=1.37),dict(name='b',start=1.37,end=2.62)],
                  marks={'a.stop':1.245},sfx=[dict(t=1.37)],end=2.62)
        data=dict(lines=[dict(text='รอ',start=.12,end=1.12),dict(text='นะ',start=1.22,end=2.22)],duration=3.)
        native.sync_shadow(film,data)
        self.assertAlmostEqual(film['marks']['a.stop'],1.17)
        self.assertAlmostEqual(film['sfx'][0]['t'],1.22)
        self.assertAlmostEqual(film['scenes'][0]['end'],film['lines'][1]['start'])
        self.assertEqual(film['scenes'][-1]['end'],3.)
        data['lines'][0]['text']='เปลี่ยนบท'
        with self.assertRaises(ValueError):native.sync_shadow(film,data)

    def test_audio(self):
        try:
            import speak, numpy as np, soundfile as sf
        except ModuleNotFoundError as e:
            self.skipTest(f'Use the OmniVoice interpreter for audio tests ({e.name})')
        p=plan(cue('หยุด ฟัง',mood='sad',breaks=[dict(after='หยุด',pause=.35)],speed=.95,
                   pace='bright',caption='หยุดฟัง'),cue(pause=.25),cue(pause=0))
        takes=[[] for _ in p['lines']]
        sr=speak.RATE
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            path=folder/'tone.wav'
            sf.write(path,np.r_[np.zeros(sr*4//100),np.ones(sr//2)*.1,np.zeros(sr*7//100)],sr)
            for i,row,ref in speak.requests(p):
                takes[i].append((path,ref))
            self.assertEqual([r['text'] for _,r in takes[0]],['[sigh] หยุด','ฟัง'])
            speak.assemble(folder,p,takes)
            a,b,c=json.loads((folder/'timeline.json').read_text('utf8'))['lines']
            self.assertEqual(a['delivery']['speed'],.95)
            self.assertAlmostEqual(a['parts'][1]['start']-a['parts'][0]['end'],.35)
            self.assertAlmostEqual(b['start']-a['end'],.07)
            self.assertAlmostEqual(c['start']-b['end'],.25)
            self.assertEqual(c['delivery']['inserted'],0)
            self.assertEqual(sf.info(folder/'voices.wav').frames,round(p['duration']*sr))
            srt=(folder/'dialogue.srt').read_text('utf-8-sig')
            self.assertIn('หยุดฟัง',srt)
            self.assertEqual(srt.count('-->'),3)
            p['seconds']=1
            with self.assertRaisesRegex(ValueError,'No dialogue was cut'):
                speak.assemble(folder,p,takes)

if __name__=='__main__':
    unittest.main()
