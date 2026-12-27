"""Install independent original tools at pinned revisions. Never register six more global skills."""
import argparse,hashlib,json,os,shutil,subprocess as sp,tempfile
from pathlib import Path
from setup import HOME,ROOT,read

SOURCES=read(ROOT/'assets/sources.json')
LOOKS={i['look']:i for i in read(ROOT/'assets/looks.json')}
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
def route(look):
 look=CARDS.get(str(look).upper(),look)
 if look not in LOOKS:raise ValueError('Invalid look '+str(look))
 row=LOOKS[look];key=row['engine'];spec=SOURCES[key]
 folder=source(key)
 return dict(look=look,engine=key,revision=spec['commit'],root=str(folder),instructions=[str(folder/f) for f in spec['read']],mode=row['mode'],entry=row['entry'])
def all_sources(install=False):
 for key in SOURCES:
  folder=source(key,install)
  print('OK',key,SOURCES[key]['commit'][:12],folder,flush=True)
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('action',choices=['install','check','select'])
 parser.add_argument('look',nargs='?')
 parser.add_argument('--full',action='store_true')
 a=parser.parse_args()
 if a.action=='select':
  selected=route(a.look)
  print(json.dumps(selected,ensure_ascii=False,indent=2))
  if a.full:
   for path in selected['instructions']:
    print('\n---',path,'---\n',Path(path).read_text(encoding='utf8'))
 else:all_sources(a.action=='install')
if __name__=='__main__':main()
