"""Install independent original tools at pinned revisions. Never register six more global skills."""
import argparse,hashlib,json,os,shutil,subprocess as sp,tempfile
from pathlib import Path
from setup import HOME,ROOT,read

SOURCES=read(ROOT/'assets/sources.json')
LOOKS={i['look']:i for i in read(ROOT/'assets/looks.json')}
STORIES=read(ROOT/'assets/stories.json')
CARDS={'M1':'01','M2':'04','M3':'07','M4':'08','M5':'09','M6':'10'}
BASE=HOME/'engines'
def archive(key,name):
 return ROOT/'assets/upstream'/key/(name.replace('/','--')+'.txt')
def checked(file,expect):
 return file.is_file() and hashlib.sha256(file.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==expect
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
def resolve_story(data):
 """Normalize old project IDs and bind the narrative before writing or speaking."""
 look=data.get('look')
 if not isinstance(look,str):raise ValueError('เลือกภาพ M1–M6 หรือรหัสเดิม 01–10')
 look=look.strip().upper()
 look=CARDS.get(look,look)
 if look not in LOOKS:raise ValueError('เลือกภาพ M1–M6 หรือรหัสเดิม 01–10')
 methods=LOOKS[look]['methods']
 series=data.get('series',data.get('method')=='GS')
 if type(series) is not bool:raise ValueError('series must be a boolean')
 method='GS' if series and 'GS' in methods else methods[0]
 if 'method' in data and data['method']!=method:
  raise ValueError('วิธีเล่าเดิมไม่ตรงกับภาพหรือจำนวนตอน ให้ลบช่อง method แล้วใช้วิธีของภาพที่เลือก')
 if 'brief' in data and (not isinstance(data['brief'],str) or not data['brief'].strip()):
  raise ValueError('brief must be nonempty text')
 return dict(data,look=look,method=method,series=series)
def route(look,*,series=False):
 choice=resolve_story(dict(look=look,series=series))
 look=choice['look']
 row=LOOKS[look];key=row['engine'];spec=SOURCES[key]
 folder=source(key)
 guides=spec['story']
 if series:guides=spec.get('series_story',guides)
 paths=list(dict.fromkeys([*guides,*spec['read']]))
 return dict(**choice,engine=key,revision=spec['commit'],root=str(folder),
             story_guides={f:spec['checks'][f] for f in guides},
             story_name=STORIES[choice['method']]['name'],
             story_instructions=[str(folder/f) for f in guides],
             instructions=[str(folder/f) for f in paths],mode=row['mode'],entry=row['entry'])
def project_route(data):
 choice=resolve_story(data)
 return route(choice['look'],series=choice['series'])
SELECTION='workshop-selection.json'
KEYS=('look','method','series','engine','revision')
def story_context(topic=None,direction=None):
 for value in (topic,direction):
  if value is not None and (not isinstance(value,str) or not value.strip()):
   raise ValueError('ระบุข้อความหัวข้อหรือรายละเอียดที่ผู้เรียนต้องการ')
 return dict(mode='guided' if direction else 'native',topic=topic,direction=direction)
def select_project(folder,look=None,series=None,*,show=None,topic=None,direction=None,reset=False):
 """Remember the choice in this episode only, before there is a script."""
 saved=folder/SELECTION
 prior={}
 if saved.is_file():prior=resolve_story(read(saved))
 elif (folder/'story.json').is_file():
  old=read(folder/'story.json')
  if 'look' in old:prior=resolve_story(old)
  elif 'series' in old:prior['series']=old['series']
 selected=route(look or prior.get('look'),series=prior.get('series',False) if series is None else series)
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
 saved.write_text(json.dumps(fields,indent=2)+'\n',encoding='utf8')
 return selected
def load_project(path):
 data=read(path)
 saved=path.parent/SELECTION
 if not saved.is_file() or not isinstance(data,dict):return data
 expected=resolve_story(read(saved))
 data.setdefault('look',expected['look'])
 data.setdefault('series',expected['series'])
 plan=resolve_story(data)
 if any(plan[k]!=expected[k] for k in ('look','method','series')):
  raise ValueError('บทไม่ตรงกับภาพที่เลือก ให้ตรวจบรีฟเดิมก่อน หากผู้เรียนเปลี่ยนภาพให้เลือกใหม่ด้วย select --project')
 return plan
def show_guides(selected,show):
 print(json.dumps(selected,ensure_ascii=False,indent=2))
 for path in selected['instructions' if show=='full' else 'story_instructions']:
  print('\n---',path,'---\n',Path(path).read_text(encoding='utf8'))
 context=selected['story_context']
 print('\n--- วิธีใช้คู่มือต้นฉบับกับโจทย์นี้ ---')
 print('ใช้พรอมต์เขียนเรื่องของชุดนี้ตั้งแต่คิดพล็อตจนจบ ห้ามเปลี่ยนชุดตามแนวเรื่องหรือใช้สูตรกลาง')
 if context['mode']=='native':
  print('ใช้พรอมต์หลักคิดและเสนอพล็อตได้ทันทีเมื่อมีหัวข้อ ไม่ต้องขอบท เหตุการณ์หรือตอนจบล่วงหน้า')
 else:
  print('ใช้พรอมต์หลักเป็นฐาน ให้ AI ช่วยเรียบเรียงและเติมส่วนที่เปิดไว้ รักษาสิ่งที่ผู้เรียนระบุไว้ทุกข้อ')
 print('ข้อมูลโจทย์จากผู้เรียน',json.dumps(context,ensure_ascii=False))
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
  if a.topic is not None or a.direction is not None or a.clear_direction:mode=mode or 'story'
  if a.project:
   selected=select_project(a.project.resolve(),a.look,a.series,show=mode,topic=a.topic,direction=a.direction,reset=a.clear_direction)
  else:
   selected=route(a.look,series=bool(a.series))
   selected['story_context']=story_context(a.topic,a.direction)
   if mode:show_guides(selected,mode)
  if not mode:print(json.dumps(selected,ensure_ascii=False,indent=2))
 else:all_sources(a.action=='install')
if __name__=='__main__':
 try:main()
 except ValueError as err:raise SystemExit(str(err))
