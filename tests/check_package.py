"""Run before release and on a new clone with python -B tests/check_package.py."""
import sys,json,hashlib,re,copy,unittest
from pathlib import Path
REPO=Path(__file__).resolve().parents[1]
NAME='workshop-codex-for-marketing-1'
PLUGIN=REPO/'plugins'/NAME
SKILL=PLUGIN/'skills/workshop-1'
sys.path.insert(0,str(SKILL/'scripts'))
import workshop as cli
from setup import read,digest,VOICE
class Package(unittest.TestCase):
 def test_registration(self):
  listed=read(REPO/'.agents/plugins/marketplace.json')['plugins']
  self.assertEqual([i['name'] for i in listed],[NAME])
  self.assertEqual(REPO/listed[0]['source']['path'],PLUGIN)
  manifest=read(PLUGIN/'.codex-plugin/plugin.json')
  self.assertEqual(manifest['name'],NAME)
  self.assertEqual(list((PLUGIN/manifest['skills']).glob('*/SKILL.md')),[SKILL/'SKILL.md'])
 def test_gallery(self):
  looks=cli.LOOKS
  self.assertEqual(list(looks),['%02d'%i for i in range(1,11)])
  methods={m for v in looks.values() for m in v['methods']}
  self.assertEqual(methods,{'S','T','G','GS','R1','R4','R6'})
  self.assertEqual(set(read(cli.ASSETS/'stories.json')),methods)
  for code in ['01','03','04','07','08','09','10','board']:
   self.assertTrue((cli.ASSETS/'gallery'/(code+'.jpg')).read_bytes().startswith(b'\xff\xd8'))
 def test_native_modules(self):
  import sources
  self.assertEqual(len(sources.CARDS),6)
  self.assertEqual({cli.LOOKS[k]['engine'] for k in sources.CARDS.values()},set(sources.SOURCES))
  for key,spec in sources.SOURCES.items():
   for path in spec['read']:
    self.assertTrue(sources.checked(sources.archive(key,path),spec['checks'][path]),path)
  self.assertEqual(cli.LOOKS['01']['mode'],cli.LOOKS['02']['mode'])
  self.assertEqual({cli.LOOKS[n]['engine'] for n in ('04','05','06')},{'town'})
  self.assertFalse((cli.ASSETS/'stage/world.js').exists())
  self.assertFalse((SKILL/'scripts/render.py').exists())
  for card,k in sources.CARDS.items():
   plan=read(SKILL/'examples/first.json');plan.update(look=card,method=cli.LOOKS[k]['methods'][0])
   self.assertEqual(cli.validate(plan)['look'],k)
  cli.validate(read(SKILL/'examples/town/story.json'))
 def test_voices(self):
  files={v['file'] for row in cli.BANK.values() for v in row['tracks'].values()}
  files.update(v for _,v in cli.VARIANTS)
  self.assertEqual(len(cli.VARIANTS),60)
  self.assertEqual(len(files),109)
  self.assertEqual(len(cli.BANK),24)
  self.assertEqual(files,{f.name for f in VOICE.glob('*.flac')})
  index=read(VOICE/'integrity.json')
  self.assertEqual(set(index),{f.name for f in VOICE.iterdir()}-{'integrity.json'})
  for f,h in index.items():self.assertEqual(digest(VOICE/f),h,f)
  for k in cli.BANK:
   if k[0] in 'mf':self.assertIn(k+'-voice.mp3',index)
  self.assertEqual(len({index[f] for f in files}),109)
 def test_scripts(self):
  plan=read(SKILL/'examples/first.json')
  cli.validate(plan)
  for look in cli.LOOKS.values():
   for method in look['methods']:
    cli.validate(dict(plan,look=look['look'],method=method))
  for patch in [{'look':'11'},{'method':'G'},{'provider':'other'},{'fps':0},{'seconds':-1}]:
   with self.assertRaises(ValueError):cli.validate(dict(plan,**patch))
  for key,value in [('variant','../x.wav'),('voice','none'),('mood','unknown'),('pause',-2),('audio','x.wav')]:
   test=copy.deepcopy(plan);test['lines'][0][key]=value
   with self.assertRaises(ValueError):cli.validate(test)
 def test_links(self):
  for file in REPO.rglob('*.md'):
   for link in re.findall(r'\]\(([^)\n]+)\)',file.read_text('utf8')):
    if not link.startswith(('https://','#')):
     self.assertTrue((file.parent/link.split('#')[0]).exists(),link)
if __name__=='__main__':unittest.main()
