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
             story_name=STORIES[choice['method']]['name'],
             story_instructions=[str(folder/f) for f in guides],
             instructions=[str(folder/f) for f in paths],mode=row['mode'],entry=row['entry'])
def project_route(data):
 choice=resolve_story(data)
 return route(choice['look'],series=choice['series'])
SELECTION='workshop-selection.json'
def select_project(folder,look=None,series=None):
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
 fields={k:selected[k] for k in ('look','method','series','engine','revision')}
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
 show=parser.add_mutually_exclusive_group()
 show.add_argument('--full',action='store_true')
 show.add_argument('--story',action='store_true',help='Print the original writing guides before pitching')
 a=parser.parse_args()
 if a.action=='select':
  selected=select_project(a.project.resolve(),a.look,a.series) if a.project else route(a.look,series=bool(a.series))
  print(json.dumps(selected,ensure_ascii=False,indent=2))
  if a.full or a.story:
   for path in selected['story_instructions' if a.story else 'instructions']:
    print('\n---',path,'---\n',Path(path).read_text(encoding='utf8'))
 else:all_sources(a.action=='install')
if __name__=='__main__':
 try:main()
 except ValueError as err:raise SystemExit(str(err))
