"""Run on a new clone with python -B tests/check_package.py. Add --native after installation."""
import sys,json,hashlib,re,copy,unittest,tempfile
from unittest.mock import patch
from pathlib import Path
REPO=Path(__file__).resolve().parents[1]
NAME='workshop-codex-for-marketing-1'
PLUGIN=REPO/'plugins'/NAME
SKILL=PLUGIN/'skills/workshop-1'
sys.path.insert(0,str(SKILL/'scripts'))
import workshop as cli
import sources
from setup import read,digest,VOICE
NATIVE='--native' in sys.argv
if NATIVE:sys.argv.remove('--native')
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
  self.assertEqual(list(looks),['%02d'%i for i in range(1,12)])
  methods={m for v in looks.values() for m in v['methods']}
  self.assertEqual(methods,{'S','T','G','GS','R1','R4','R6','C'})
  self.assertEqual(set(read(cli.ASSETS/'stories.json')),methods)
  for code in ['01','03','04','07','08','09','10','11','board']:
   self.assertTrue((cli.ASSETS/'gallery'/(code+'.jpg')).read_bytes().startswith(b'\xff\xd8'))
 def test_native_modules(self):
  self.assertEqual(len(sources.CARDS),7)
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
 def test_crime_bundle(self):
  with tempfile.TemporaryDirectory() as d,patch.object(sources,'BASE',Path(d)):
   root=sources.source('crime',install=True)
   self.assertEqual(sources.source('crime'),root)
   self.assertTrue((root/'engine/main.js').is_file())
   self.assertFalse(list(root.rglob('*.mp3')))
   self.assertIn('นักสืบ',(root/'templates/script-template.txt').read_text('utf8'))
   self.assertIn('หักมุม',(root/'templates/script-template.txt').read_text('utf8'))
   (root/'engine/main.js').write_bytes(b'broken')
   with self.assertRaises(ValueError):sources.source('crime')
 def test_install_menu(self):
  import io,contextlib
  out=io.StringIO()
  with contextlib.redirect_stdout(out):cli.welcome()
  items=cli.menu_rows()
  self.assertEqual(list(items),list(sources.CARDS))
  self.assertIn('choose.html',out.getvalue())
  self.assertIn('ใช้ภาพ M2 เล่าแบบ M1',out.getvalue())
  self.assertEqual(out.getvalue().count(cli.choice_guide()),1)
  self.assertIn(cli.choice_guide(),(REPO/'README.md').read_text('utf8'))
  self.assertIn('| หมายเลข | สไตล์ภาพ | วิธีเล่าเรื่อง | เหมาะกับเรื่อง |',out.getvalue())
  self.assertEqual(len(re.findall(r'^\| M[1-7] \|',out.getvalue(),re.M)),7)
  self.assertLess(out.getvalue().index('| M7 |'),out.getvalue().index('**วิธีเลือก**'))
  self.assertLess(out.getvalue().index('**วิธีเลือก**'),out.getvalue().index('board.jpg'))
  for example in ('เลือก M1 เรื่องผีโรงพยาบาล','คงบทเดิม เปลี่ยนเฉพาะภาพเป็น M4','49 แบบ','m08-voice.mp3','f02-voice.mp3'):
   self.assertIn(example,out.getvalue())
  for code,item in items.items():
   self.assertTrue(item['summary'] and item['fits'])
   self.assertIn('| '+code+' | '+item['name']+' | '+item['summary']+' | '+item['fits']+' |',out.getvalue())
   for pic in item['pics']:self.assertTrue((cli.ASSETS/'gallery'/(pic+'.jpg')).is_file())
 @unittest.skipUnless(sys.platform=='win32','Windows extended paths')
 def test_long_cache_guide(self):
  with tempfile.TemporaryDirectory() as tmp:
   note=Path(tmp)/('workshop-'+'a'*103)/('module-'+'b'*103)/'references--story-engine.md.txt'
   self.assertGreater(len(str(note)),260)
   extended=Path('\\\\?\\'+str(note))
   extended.parent.mkdir(parents=True)
   try:
    extended.write_bytes(b'guide\r\n')
    self.assertTrue(sources.checked(note,hashlib.sha256(b'guide\n').hexdigest()))
    self.assertFalse(sources.checked(note,'modified'))
   finally:
    extended.unlink(missing_ok=True)
    extended.parent.rmdir()
    extended.parent.parent.rmdir()
 def test_all_pairings(self):
  visual=['motion','town','cartoon','paper','ghost','shadow','crime']
  styles=['S','T','R4','R6','G','R1','C']
  def matrix():
   for i,v in enumerate(sources.CARDS):
    for j,w in enumerate(sources.CARDS):
     for series in (False,True):
      sel=sources.route(v,story_style=w,series=series)
      self.assertEqual((sel['engine'],sel['story_engine']),(visual[i],visual[j]))
      self.assertEqual(sel['method'],'GS' if j==4 and series else styles[j])
      for group,root in [('story_instructions','story_root'),('visual_instructions','root')]:
       self.assertTrue(sel[group])
       for path in sel[group]:
        self.assertIn(Path(sel[root]),Path(path).parents)
        if NATIVE:self.assertTrue(Path(path).is_file())
      self.assertEqual(sel['story_revision'],sources.SOURCES[visual[j]]['commit'])
      self.assertEqual(sel['revision'],sources.SOURCES[visual[i]]['commit'])
      if NATIVE:
       import contextlib,io
       out=io.StringIO()
       with contextlib.redirect_stdout(out):
        sources.show_guides(dict(sel,story_context=sources.story_context('ประตูต่างโลก')),'full' if series else 'story')
       voice=(SKILL/'references/voice-direction.md').read_text('utf8').strip()
       self.assertEqual(out.getvalue().count(voice),1)
       self.assertTrue(out.getvalue().strip().endswith(voice))
       for path in sel['story_instructions']:
        self.assertIn(Path(path).read_text('utf8').strip(),out.getvalue())
      if i!=j:
       unused=set(sources.SOURCES[visual[i]]['story'])-{'SKILL.md','skill/SKILL.md'}
       self.assertFalse({str(Path(sel['root'])/p) for p in unused}&set(sel['instructions']))
  if NATIVE:matrix()
  else:
   with patch.object(sources,'source',side_effect=lambda k:Path(k)):matrix()
 def test_change_picture_or_story_alone(self):
  with tempfile.TemporaryDirectory() as d,patch.object(sources,'source',side_effect=lambda k:Path(k)),patch.object(sources,'show_guides'):
   folder=Path(d)
   def choose(look=None,**kw):return sources.select_project(folder,look,show='story',**kw)
   with self.assertRaises(ValueError):choose('M2',keep_story=True)
   start=choose('M1',topic='ผีโรงพยาบาล',direction='ขอจบซึ้ง')
   mixed=choose('06',keep_story=True)
   self.assertEqual((mixed['mode'],mixed['story_style'],mixed['method']),('cctv','M1','S'))
   self.assertEqual(mixed['story_context'],start['story_context'])
   self.assertEqual(choose(),mixed)
   newer=choose(story_style='m5',series=True)
   self.assertEqual((newer['mode'],newer['method']),('cctv','GS'))
   story=folder/'story.json'
   sample=read(SKILL/'examples/first.json')
   sample.pop('look')
   story.write_text(json.dumps(sample),encoding='utf8')
   resolved=cli.validate(sources.load_project(story))
   self.assertEqual(sources.checked_story(folder,resolved)['story_engine'],'ghost')
   story.write_text(json.dumps(dict(sample,story_style='M1')),encoding='utf8')
   with self.assertRaises(ValueError):sources.load_project(story)
   self.assertEqual(choose('M3')['story_style'],'M3')
   self.assertEqual(choose('03',story_style='M2')['mode'],'personkit')
   with self.assertRaises(ValueError):choose('M1',story_style='M8')
 def test_native_story_choices(self):
  expected={'M1':('motion','S'),'M2':('town','T'),'M3':('cartoon','R4'),
            'M4':('paper','R6'),'M5':('ghost','G'),'M6':('shadow','R1'),'M7':('crime','C')}
  example=read(SKILL/'examples/first.json')
  self.assertNotIn('method',example)
  with patch.object(sources,'source',side_effect=lambda key:Path('native')/key):
   for card,(engine,method) in expected.items():
    for series in [True,False]:
     plan=cli.validate(dict(example,look=card.lower(),series=series))
     selected=sources.project_route(plan)
     self.assertEqual(plan['brief'],example['brief'])
     self.assertEqual((selected['engine'],selected['method']),(engine,'GS' if card=='M5' and series else method))
     guides=selected['story_instructions']
     self.assertTrue(guides)
     self.assertEqual(guides,selected['instructions'][:len(guides)])
     for path in guides:
      self.assertIn(Path(path).relative_to(Path('native')/engine).as_posix(),sources.SOURCES[engine]['checks'])
     if card=='M5':
      names=[Path(f).name for f in guides]
      self.assertIn('story-engine.md',names)
      self.assertEqual('series-engine.md' in names,series)
      if series:self.assertLess(names.index('series-engine.md'),names.index('story-engine.md'))
   for number,method in enumerate(('S','S','S','T','T','T','R4','R6','G','R1','C'),1):
    self.assertEqual(cli.validate(dict(example,look='%02d'%number))['method'],method)
   self.assertTrue(cli.validate(dict(example,look='09',method='GS'))['series'])
   for edit in [dict(look='M5',method='G',series=True),dict(look='M2',method='GS'),
                dict(look='M4',series='false'),dict(brief=' '),dict(brief={})]:
    with self.assertRaises(ValueError):cli.validate(dict(example,**edit))
 def test_resume_with_client_brief(self):
  with tempfile.TemporaryDirectory() as d,patch.object(sources,'source',return_value=Path('mock')):
   base=Path(d);a=base/'episode';b=base/'other'
   sources.select_project(a,'M5',True)
   sources.select_project(b,'06')
   self.assertEqual(sources.select_project(a)['method'],'GS')
   self.assertEqual(sources.select_project(b)['mode'],'cctv')
   story=a/'story.json';data=read(SKILL/'examples/first.json');data.pop('look')
   for brief in ['ให้แม่ลูกกลับมาเจอกัน','จบอบอุ่น ให้แม่เป็นคนพูดประโยคสุดท้าย']:
    data['brief']=brief
    story.write_text(json.dumps(data),encoding='utf8')
    resolved=cli.validate(sources.load_project(story))
    self.assertEqual((resolved['method'],resolved['brief']),('GS',brief))
   story.write_text(json.dumps(dict(data,look='M1')),encoding='utf8')
   with self.assertRaises(ValueError):sources.load_project(story)
   sources.select_project(a,'M1',False)
   self.assertEqual(cli.validate(sources.load_project(story))['method'],'S')
   self.assertEqual(sources.select_project(b)['method'],'T')
 def test_topic_first_then_guidance(self):
  with tempfile.TemporaryDirectory() as d,patch.object(sources,'source',return_value=Path('mock')),patch.object(sources,'show_guides'):
   folder=Path(d)
   topic='เรื่องผีเกี่ยวกับโรงพยาบาล'
   req='ให้คนไข้ช่วยพยาบาล จบแบบซึ้ง'
   start=sources.select_project(folder,'M1',show='story',topic=topic)
   self.assertEqual(start['story_context'],dict(topic=topic,direction=None,mode='native'))
   self.assertFalse((folder/'story.json').exists())
   self.assertEqual((start['engine'],start['method']),('motion','S'))
   guided=sources.select_project(folder,show='story',direction=req)
   self.assertEqual(guided['story_context'],dict(topic=topic,direction=req,mode='guided'))
   for k in ('story_instructions','story_guides','method','engine','mode'):
    self.assertEqual(guided[k],start[k])
   self.assertEqual(sources.select_project(folder)['story_context'],guided['story_context'])
   self.assertEqual(sources.select_project(folder,reset=True)['story_context'],start['story_context'])
   sources.select_project(folder,direction=req)
   updated=sources.select_project(folder,topic='ท่องทะเล')
   self.assertEqual(updated['story_context'],dict(mode='native',topic='ท่องทะเล',direction=None))
   with self.assertRaises(ValueError):sources.select_project(folder,direction=' ')
 def test_require_the_native_prompt_not_a_preexisting_script(self):
  with tempfile.TemporaryDirectory() as d,patch.object(sources,'source',return_value=Path('mock')),patch.object(sources,'show_guides'):
   folder=Path(d)
   plan=cli.validate(read(SKILL/'examples/first.json'))
   with self.assertRaises(ValueError):sources.checked_story(folder,plan)
   sources.select_project(folder,'M1')
   with self.assertRaises(ValueError):sources.checked_story(folder,plan)
   sources.select_project(folder,show='story',topic='โรงพยาบาล')
   self.assertEqual(sources.checked_story(folder,plan)['story_context']['mode'],'native')
   saved=folder/sources.SELECTION
   rec=read(saved)
   for k,v in [('engine','ghost'),('story_guides',{}),('revision','old'),('story_context',{'mode':'other'})]:
    saved.write_text(json.dumps(dict(rec,**{k:v})),encoding='utf8')
    with self.assertRaises(ValueError):sources.checked_story(folder,plan)
 if NATIVE:
  def test_installed_guides_and_dispatch(self):
   import native,subprocess,contextlib,io
   with tempfile.TemporaryDirectory() as d:
    for tag in [*sources.CARDS,'02','03','05','06','M5-series']:
     folder=Path(d)/tag
     cmd=[sys.executable,'-B','-X','utf8',SKILL/'scripts/sources.py','select',tag.split('-')[0],'--topic','ผีโรงพยาบาล','--project',folder]
     if tag.endswith('-series'):cmd.append('--series')
     printed=subprocess.check_output(cmd,encoding='utf8')
     selected=sources.select_project(folder)
     self.assertEqual(selected['story_context']['mode'],'native')
     self.assertIn('ใช้พรอมต์หลักคิดและเสนอพล็อต',printed)
     self.assertFalse((folder/'story.json').exists())
     for guide in selected['story_instructions']:
      self.assertIn(Path(guide).read_text('utf8').strip(),printed)
     follow=cmd[:6]+['--project',folder,'--direction','ให้คนไข้เป็นคนช่วยพยาบาล']
     revised=subprocess.check_output(follow,encoding='utf8')
     self.assertIn('ให้ AI ช่วยเรียบเรียง',revised)
     self.assertIn((SKILL/'references/voice-direction.md').read_text('utf8').strip(),revised)
     adjusted=sources.select_project(folder)
     self.assertEqual(adjusted['story_context']['mode'],'guided')
     self.assertEqual(adjusted['story_context']['topic'],'ผีโรงพยาบาล')
     self.assertEqual(adjusted['story_guides'],selected['story_guides'])
     for guide in selected['story_instructions']:
      self.assertIn(Path(guide).read_text('utf8').strip(),revised)
     data=read(SKILL/'examples/first.json')
     data.pop('look')
     story=folder/'story.json'
     story.write_text(json.dumps(data),encoding='utf8')
     plan=cli.validate(sources.load_project(story))
     with contextlib.redirect_stdout(io.StringIO()):
      target=native.prepare(folder,plan)
     dispatch=read(target/'dispatch.json')
     for k in ('look','series','method','engine','mode','revision','story_instructions'):
      self.assertEqual(dispatch[k],selected[k],(tag,k))
     self.assertEqual(dispatch['brief'],data['brief'])
     self.assertEqual(dispatch['story_context'],adjusted['story_context'])
 def test_voices(self):
  files={v['file'] for row in cli.BANK.values() for v in row['tracks'].values()}
  files.update(v for _,v in cli.VARIANTS)
  self.assertEqual(len(cli.VARIANTS),60)
  self.assertEqual(len(files),110)
  self.assertEqual(len(cli.BANK),25)
  self.assertEqual(cli.BANK['m11']['finish'],'studio')
  self.assertEqual(cli.BANK['m11']['tracks']['normal']['file'],'m11-normal.flac')
  self.assertEqual(files,{f.name for f in VOICE.glob('*.flac')})
  index=read(VOICE/'integrity.json')
  self.assertEqual(set(index),{f.name for f in VOICE.iterdir()}-{'integrity.json'})
  for f,h in index.items():self.assertEqual(digest(VOICE/f),h,f)
  for k in cli.BANK:
   if k[0] in 'mf':self.assertIn(k+'-voice.mp3',index)
  self.assertEqual(len({index[f] for f in files}),110)
 def test_scripts(self):
  plan=read(SKILL/'examples/first.json')
  cli.validate(plan)
  for look in cli.LOOKS.values():
   for method in look['methods']:
    cli.validate(dict(plan,look=look['look'],method=method))
  for patch in [{'look':'12'},{'method':'G'},{'provider':'other'},{'fps':0},{'seconds':-1}]:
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
