"""Install independent original tools at pinned revisions behind one workshop skill."""
import argparse,hashlib,json,os,shutil,subprocess as sp,tempfile,zipfile
from pathlib import Path
from setup import HOME,ROOT,read

SOURCES=read(ROOT/'assets/sources.json')
LOOKS={i['look']:i for i in read(ROOT/'assets/looks.json')}
STORIES=read(ROOT/'assets/stories.json')
CARDS={'M1':'01','M2':'04','M3':'07','M4':'08','M5':'09','M6':'10','M7':'11'}
BASE=HOME/'engines'
def archive(key,name):
 return ROOT/'assets/upstream'/key/(name.replace('/','--')+'.txt')
def checked(file,expect):
 # A deep Codex cache can put bundled guides beyond the Windows legacy path limit.
 if os.name=='nt' and len(str(file))>=260:
  path=str(file.absolute())
  if not path.startswith('\\\\?\\'):
   file=Path('\\\\?\\UNC\\'+path[2:] if path.startswith('\\\\') else '\\\\?\\'+path)
 if not file.is_file():return False
 data=file.read_bytes()
 if file.suffix.lower() not in ('.ttf','.zip'):data=data.replace(b'\r\n',b'\n')
 return hashlib.sha256(data).hexdigest()==expect
def verify(key,folder):
 spec=SOURCES[key]
 for path,sha in spec['checks'].items():
  if not checked(folder/path,sha):raise ValueError('Missing or modified native file: '+str(folder/path))
  if path in spec['read'] and not checked(archive(key,path),sha):
   raise ValueError('Bundled instructions failed integrity check: '+path)
 return folder
def git(folder,*args):
 return sp.check_output(['git','-c','core.autocrlf=false','-c','core.longpaths=true','-c','credential.helper=','-C',str(folder),*args],text=True,encoding='utf8',env=dict(os.environ,GIT_TERMINAL_PROMPT='0',GCM_INTERACTIVE='never')).strip()
def source(key,install=False):
 spec=SOURCES[key];rev=spec['commit']
 override=os.getenv('WORKSHOP_'+key.upper()+'_ROOT')
 if key=='town' and not override:override=os.getenv('TOWN_STORY_ENGINE')
 if override:return verify(key,Path(override).expanduser().resolve())
 folder=BASE/(key+'-'+rev[:12])
 if 'bundle' in spec:
  bundle=ROOT/'assets/upstream'/key/spec['bundle']
  if not checked(bundle,rev):raise ValueError('Invalid native archive: '+key)
  if not folder.is_dir():
   if not install:raise ValueError('Missing native module '+key+'. Run install.py first.')
   BASE.mkdir(parents=True,exist_ok=True)
   with tempfile.TemporaryDirectory(dir=BASE) as tmp,zipfile.ZipFile(bundle) as z:
    if sorted(z.namelist())!=sorted(spec['checks']):raise ValueError('Unexpected native files: '+key)
    work=Path(tmp)/'kit'
    for name in spec['checks']:
     dst=(work/name).resolve()
     if work.resolve() not in dst.parents:raise ValueError('Invalid native file path')
     dst.parent.mkdir(parents=True,exist_ok=True)
     dst.write_bytes(z.read(name))
    verify(key,work)
    work.rename(folder)
  return verify(key,folder)
 if not folder.is_dir():
  if not install:raise ValueError('Missing native module '+key+'. Run install.py first.')
  if not shutil.which('git'):raise ValueError('Install Git or specify WORKSHOP_'+key.upper()+'_ROOT')
  BASE.mkdir(parents=True,exist_ok=True)
  print('Installing',key,rev[:12],flush=True)
  with tempfile.TemporaryDirectory(dir=BASE) as tmp:
   work=Path(tmp)/'checkout';work.mkdir()
   git(work,'init','-q')
   git(work,'remote','add','origin',spec['repo'])
   git(work,'fetch','-q','--no-tags','--depth=1','origin',rev)
   git(work,'checkout','-q','--detach',rev)
   if git(work,'rev-parse','HEAD')!=rev:raise ValueError('Incorrect revision for '+key)
   verify(key,work)
   work.rename(folder)
 if git(folder,'rev-parse','HEAD')!=rev:raise ValueError('Changed module revision: '+str(folder))
 return verify(key,folder)
def visual_card(look):
 return next(card for card,base in CARDS.items() if LOOKS[base]['engine']==LOOKS[look]['engine'])
def resolve_story(data):
 """Normalize old project IDs and bind the narrative before writing or speaking."""
 look=data.get('look')
 if not isinstance(look,str):raise ValueError('เลือกภาพ M1–M7 หรือรหัสเดิม 01–11')
 look=look.strip().upper()
 look=CARDS.get(look,look)
 if look not in LOOKS:raise ValueError('เลือกภาพ M1–M7 หรือรหัสเดิม 01–11')
 style=data.get('story_style',visual_card(look))
 if not isinstance(style,str) or style.strip().upper() not in CARDS:
  raise ValueError('เลือกวิธีเล่าเรื่อง M1–M7')
 style=style.strip().upper()
 methods=LOOKS[CARDS[style]]['methods']
 series=data.get('series',data.get('method')=='GS')
 if type(series) is not bool:raise ValueError('series must be a boolean')
 method='GS' if series and 'GS' in methods else methods[0]
 if 'method' in data and data['method']!=method:
  raise ValueError('รหัส method ไม่ตรงกับชุดเขียนเรื่องหรือจำนวนตอน ให้ตรวจ story_style และละ method เพื่อใช้วิธีของชุดนั้น')
 if 'brief' in data and (not isinstance(data['brief'],str) or not data['brief'].strip()):
  raise ValueError('brief must be nonempty text')
 return dict(data,look=look,story_style=style,method=method,series=series)
def route(look,*,series=False,story_style=None):
 data=dict(look=look,series=series)
 if story_style is not None:data['story_style']=story_style
 choice=resolve_story(data)
 row=LOOKS[choice['look']];key=row['engine'];spec=SOURCES[key]
 writer=LOOKS[CARDS[choice['story_style']]]['engine'];writing=SOURCES[writer]
 story_folder=source(writer)
 folder=story_folder if writer==key else source(key)
 guides=writing.get('series_story',writing['story']) if series else writing['story']
 story_files=[str(story_folder/f) for f in guides]
 # Some entry guides cover both writing and production. In a mixed pairing,
 # keep the shared entry guide but omit the visual kit's dedicated writing guides.
 files=[str(folder/f) for f in spec['read']
        if writer==key or f not in spec['story'] or f in ('SKILL.md','skill/SKILL.md')]
 return dict(**choice,visual_style=visual_card(choice['look']),engine=key,revision=spec['commit'],root=str(folder),
             story_engine=writer,story_revision=writing['commit'],story_root=str(story_folder),
             story_guides={f:writing['checks'][f] for f in guides},
             story_name=STORIES[choice['method']]['name'],story_instructions=story_files,
             visual_instructions=files,instructions=list(dict.fromkeys(story_files+files)),
             mode=row['mode'],entry=row['entry'])
def project_route(data):
 choice=resolve_story(data)
 return route(choice['look'],series=choice['series'],story_style=choice['story_style'])
SELECTION='workshop-selection.json'
KEYS=('look','method','series','engine','revision','story_style','story_engine','story_revision')
def story_context(topic=None,direction=None):
 for value in (topic,direction):
  if value is not None and (not isinstance(value,str) or not value.strip()):
   raise ValueError('ระบุข้อความหัวข้อหรือรายละเอียดที่ผู้เรียนต้องการ')
 return dict(mode='guided' if direction else 'native',topic=topic,direction=direction)
def select_project(folder,look=None,series=None,*,show=None,topic=None,direction=None,reset=False,story_style=None,keep_story=False):
 """Remember the choice in this episode only, before there is a script."""
 saved=folder/SELECTION
 prior={}
 if saved.is_file():prior=resolve_story(read(saved))
 elif (folder/'story.json').is_file():
  old=read(folder/'story.json')
  if 'look' in old:prior=resolve_story(old)
  elif 'series' in old:prior['series']=old['series']
 if keep_story and (not prior.get('story_style') or story_style is not None):
  raise ValueError('ต้องเลือกวิธีเล่าก่อน หรือระบุ --story-style M1 ถึง M7')
 if story_style is None and (not look or keep_story):story_style=prior.get('story_style')
 selected=route(look or prior.get('look') or story_style,series=prior.get('series',False) if series is None else series,story_style=story_style)
 if ROOT==folder or ROOT in folder.parents:raise ValueError('Use a separate project folder')
 folder.mkdir(parents=True,exist_ok=True)
 previous=prior.get('story_context',{})
 if topic is None:topic=previous.get('topic')
 if direction is None and not reset and topic==previous.get('topic'):
  direction=previous.get('direction')
 selected['story_context']=story_context(topic,direction)
 fields={k:selected[k] for k in (*KEYS,'story_context')}
 if show:
  show_guides(selected,show)
  fields['story_guides']=selected['story_guides']
 elif all(prior.get(k)==selected[k] for k in KEYS) and prior.get('story_guides')==selected['story_guides']:
  fields['story_guides']=prior['story_guides']
 saved.write_text(json.dumps(fields,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 return selected
def load_project(path):
 data=read(path)
 saved=path.parent/SELECTION
 if not saved.is_file() or not isinstance(data,dict):return data
 expected=resolve_story(read(saved))
 data.setdefault('look',expected['look'])
 data.setdefault('series',expected['series'])
 data.setdefault('story_style',expected['story_style'])
 plan=resolve_story(data)
 if any(plan[k]!=expected[k] for k in ('look','story_style','method','series')):
  raise ValueError('บทไม่ตรงกับภาพหรือวิธีเล่า ให้เทียบกับ workshop-selection.json และแก้เฉพาะส่วนที่ผู้เรียนเปลี่ยน')
 return plan
def show_guides(selected,show):
 print(json.dumps(selected,ensure_ascii=False,indent=2))
 print('วิธีเล่า',selected['story_style'],'· ภาพ',selected['visual_style'])
 for path in selected['instructions' if show=='full' else 'story_instructions']:
  role='เขียนเรื่อง' if path in selected['story_instructions'] else 'สร้างภาพและกำกับช็อตเท่านั้น'
  print('\n---',role,path,'---\n',Path(path).read_text(encoding='utf8'))
 context=selected['story_context']
 print('\n--- วิธีใช้คู่มือต้นฉบับกับโจทย์นี้ ---')
 print('ใช้พรอมต์',selected['story_style'],'คิดพล็อตและเขียนบท ใช้',selected['visual_style'],'จัดฉากและผลิตภาพ')
 print('คงโครงเรื่องของชุดเขียนบทเมื่อปรับช็อตให้สร้างได้จริง ห้ามเปลี่ยนชุดตามแนวเรื่องเอง')
 if context['mode']=='native':
  print('ใช้พรอมต์หลักคิดและเสนอพล็อตได้ทันทีเมื่อมีหัวข้อ ไม่ต้องขอบท เหตุการณ์หรือตอนจบล่วงหน้า')
 else:
  print('ใช้พรอมต์หลักเป็นฐาน ให้ AI ช่วยเรียบเรียงและเติมส่วนที่เปิดไว้ รักษาสิ่งที่ผู้เรียนระบุไว้ทุกข้อ')
 print('ข้อมูลโจทย์จากผู้เรียน',json.dumps(context,ensure_ascii=False))
 # Apply only after the selected native writing guide. Never substitute a plot.
 audio=ROOT/'references/voice-direction.md'
 print('\n--- กำกับเสียงทุกคู่ภาพและบท ·',audio,'---\n',audio.read_text(encoding='utf8'))
def checked_story(folder,data):
 # Check that this project opened the correct guides, not who authored the prose.
 selected=project_route(data)
 saved=folder/SELECTION
 record=read(saved) if saved.is_file() else {}
 if not isinstance(record,dict) or any(record.get(k)!=selected[k] for k in (*KEYS,'story_guides')):
  raise ValueError('เปิดคู่มือของชุดที่เลือกก่อน ใช้ sources.py select <ภาพ> --project <โฟลเดอร์ตอน> --story')
 context=record.get('story_context')
 if not isinstance(context,dict) or context!=story_context(context.get('topic'),context.get('direction')):
  raise ValueError('เรียก select --project <โฟลเดอร์ตอน> --story อีกครั้งเพื่อตรวจโจทย์ที่เลือก')
 selected['story_context']=context
 return selected
def all_sources(install=False):
 for key in SOURCES:
  folder=source(key,install)
  print('OK',key,SOURCES[key]['commit'][:12],folder,flush=True)
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('action',choices=['install','check','select'])
 parser.add_argument('look',nargs='?')
 parser.add_argument('--project',type=Path,help='Save or resume the choice in an episode folder')
 parser.add_argument('--series',action=argparse.BooleanOptionalAction,help='Plan a connected series using the selected skill')
 pairing=parser.add_mutually_exclusive_group()
 pairing.add_argument('--story-style',type=str.upper,choices=list(CARDS),help='Writing style, defaults to the visual style')
 pairing.add_argument('--keep-story',action='store_true',help='Change only the visuals in an existing project')
 parser.add_argument('--topic',help='Topic or genre for the selected native writing guide')
 edits=parser.add_mutually_exclusive_group()
 edits.add_argument('--direction',help='Explicit story requirements from the learner')
 edits.add_argument('--clear-direction',action='store_true',help='Return to native pitching for this topic')
 show=parser.add_mutually_exclusive_group()
 show.add_argument('--full',action='store_true')
 show.add_argument('--story',action='store_true',help='Open the original writing guides for this project')
 a=parser.parse_args()
 if a.action=='select':
  mode='full' if a.full else 'story' if a.story else None
  if a.keep_story and not a.project:parser.error('--keep-story requires --project')
  if a.topic is not None or a.direction is not None or a.clear_direction or a.story_style or a.keep_story:mode=mode or 'story'
  if a.project:
   selected=select_project(a.project.resolve(),a.look,a.series,show=mode,topic=a.topic,direction=a.direction,reset=a.clear_direction,story_style=a.story_style,keep_story=a.keep_story)
  else:
   selected=route(a.look or a.story_style,series=bool(a.series),story_style=a.story_style)
   selected['story_context']=story_context(a.topic,a.direction)
   if mode:show_guides(selected,mode)
  if not mode:print(json.dumps(selected,ensure_ascii=False,indent=2))
 else:all_sources(a.action=='install')
if __name__=='__main__':
 try:main()
 except ValueError as err:raise SystemExit(str(err))
