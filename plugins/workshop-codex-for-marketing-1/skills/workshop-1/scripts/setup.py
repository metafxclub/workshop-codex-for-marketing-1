"""Isolated installation and resolution of local dependencies. Python 3.10+."""
import argparse,sys,os,shutil,hashlib,subprocess as sp,json,platform
from pathlib import Path as P
HERE=P(__file__).resolve().parent
ROOT=HERE.parent
HOME=P(os.environ.get("WORKSHOP_HOME",P.home()/".workshop-marketing-1")).expanduser().resolve()
CONFIG=HOME/"runtime.json"
VOICE=ROOT/"assets/voices"
MODEL_ID="k2-fsa/OmniVoice"
REV="3fc979d1cd72492cd679c5ac2611e0d7ac047ba1"
def read(f):return json.loads(f.read_text(encoding="utf-8-sig"))
def digest(f):
 h=hashlib.sha256()
 with f.open('rb') as s:
  for b in iter(lambda:s.read(4<<20),b''):h.update(b)
 return h.hexdigest()
def exe(d):return d/("Scripts/python.exe" if os.name=="nt" else "bin/python")
def run(args,**kw):return sp.run(list(map(str,args)),check=True,**kw)
def has(p,mode):
 if not p or not P(p).is_file():return False
 code=("from omnivoice import OmniVoice; import torch,torchaudio,numpy,scipy,soundfile; assert hasattr(OmniVoice,'generate') and hasattr(OmniVoice,'create_voice_clone_prompt')" if mode=="voice" else "import playwright.sync_api,imageio_ffmpeg")
 try:
  run([p,'-I','-B','-c',code],stdout=sp.DEVNULL,stderr=sp.DEVNULL,timeout=140,env=dict(os.environ,HF_HUB_OFFLINE="1"))
  return True
 except (OSError,sp.SubprocessError):return False
def programs(old,preferred):
 if preferred:yield P(preferred).expanduser()
 if old.get("voice_python"):yield P(old['voice_python'])
 yield exe(HOME/'omni')
 for key in ['VIRTUAL_ENV','CONDA_PREFIX','OMNIVOICE_HOME']:
  if os.getenv(key):yield exe(P(os.environ[key]))
 for x in [sys.executable,shutil.which('python'),shutil.which('python3')]:
  if x:yield P(x)
 for root in [P.home(),P.home()/'.venvs',P.home()/'miniconda3/envs',P.home()/'anaconda3/envs',P.home()/'.local/share/uv/tools',P.home()/'.local/pipx/venvs',P.home()/'Documents/Codex',P.home()/'Desktop',P.home()/'OneDrive/Desktop']:
  for pat in (['*/*/work/*omni*venv*','*/*/work/*omni*/.venv'] if root.name=='Codex' else ['.venv','*omni*','*Omni*','*mni*/.venv','*mni*/venv','*mni*/env']):
   for folder in root.glob(pat):
    yield exe(folder)
def models(old,preferred,py):
 if preferred:yield P(preferred).expanduser()
 if old.get('model'):yield P(old['model'])
 if os.getenv('OMNIVOICE_HOME'):yield P(os.environ['OMNIVOICE_HOME'])
 yield HOME/'models'/REV
 home=P(os.environ.get('HF_HOME',P.home()/'.cache/huggingface'))
 for hub in [P(os.getenv(v,home/'hub')) for v in ['HF_HUB_CACHE','HUGGINGFACE_HUB_CACHE']]:
  snap=hub/'models--k2-fsa--OmniVoice/snapshots'
  yield snap/REV
  yield from snap.glob('*')
 for r in [P.cwd(),P.home(),py.parent.parent.parent,P.home()/'Documents/Codex',P.home()/'Desktop',P.home()/'OneDrive/Desktop']:
  for pat in ['OmniVoice','omnivoice','models/*mni*','*mni*/models/*mni*','*mni*/model','*/models/*mni*','*/*/work/*/models/omnivoice']:
   yield from r.glob(pat)
def complete(d,weights,strict=False):
 try:
  if not (d/'config.json').is_file() or 'OmniVoice' not in read(d/'config.json').get('architectures',[]):return False
  for f,item in weights.items():
   p=d/f
   if not p.is_file() or p.stat().st_size!=item['bytes']:return False
   if strict and digest(p)!=item['sha256']:return False
  return True
 except (OSError,ValueError):return False
def pip(py,*args):
 run([py,'-m','pip','install','--disable-pip-version-check','--retries','3',*args])
def env(name):
 d=HOME/name
 p=exe(d)
 if not p.exists():run([sys.executable,'-m','venv',d])
 return p
def browser(old=None):
 for f in [os.getenv('WORKSHOP_BROWSER'),old,*[shutil.which(x) for x in ['google-chrome','chromium','chrome','msedge','chromium-browser']],'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',*[str(P(os.getenv(k,'/'))/v) for k in ('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA') for v in ('Microsoft/Edge/Application/msedge.exe','Google/Chrome/Application/chrome.exe')]]:
  if f and P(f).is_file():return str(f)
 return ''
def main():
 a=argparse.ArgumentParser()
 a.add_argument('--python',default=os.getenv('OMNIVOICE_PYTHON'))
 a.add_argument('--model',default=os.getenv('OMNIVOICE_MODEL') or os.getenv('OMNIVOICE_MODEL_DIR'))
 a.add_argument('--check',action='store_true')
 a.add_argument('--verify',action='store_true')
 args=a.parse_args()
 old=read(CONFIG) if CONFIG.exists() else {}
 weights=read(HERE/'weights.json')
 for name,h in read(VOICE/'integrity.json').items():
  if digest(VOICE/name)!=h:sys.exit('Voice integrity check failed: '+name)
 py=None
 for p in dict.fromkeys(programs(old,args.python)):
  if p.is_file() and has(p,'voice'):py=p.absolute();break
  if args.python:sys.exit('Cannot load OmniVoice using specified Python. Existing environment left intact.')
 reused=bool(py)
 if not py:
  if args.check:sys.exit('OmniVoice not installed. Run setup.py.')
  if sys.version_info[:2] not in [(3,11),(3,12)]:sys.exit("Use Python 3.11 or 3.12 to create the OmniVoice environment.")
  py=env('omni')
  cpu=['--index-url','https://download.pytorch.org/whl/cpu'] if platform.system()!='Darwin' else []
  pip(py,'torch==2.8.0','torchaudio==2.8.0',*cpu)
  pip(py,'omnivoice==0.2.1','scipy','soundfile')
  if not has(py,'voice'):sys.exit('OmniVoice dependency check failed. No other speech provider is available.')
 model=next((d.absolute() for d in models(old,args.model,py) if complete(d,weights,args.verify)),None)
 if args.model and (not model or model!=P(args.model).expanduser().absolute()):sys.exit('Invalid explicit model directory. No files were changed in it.')
 if not model:
  if args.check:sys.exit('OmniVoice weights missing')
  print('OmniVoice pretrained model · CC BY-NC · https://huggingface.co/k2-fsa/OmniVoice',flush=True)
  model=HOME/'models'/REV
  run([py,'-I','-B','-c','from huggingface_hub import snapshot_download;import json,sys;snapshot_download(sys.argv[1],revision=sys.argv[2],local_dir=sys.argv[3],allow_patterns=json.loads(sys.argv[4]),max_workers=2)',MODEL_ID,REV,model,json.dumps(list(weights)+['README.md','LICENSE','audio_tokenizer/LICENSE'])],env=dict(os.environ,HF_HUB_DISABLE_TELEMETRY='1',HF_HUB_OFFLINE='0'))
  if not complete(model,weights,True):sys.exit('Downloaded weights failed verification.')
 v=exe(HOME/'visual')
 if not has(v,'visual'):
  if args.check:sys.exit('Renderer not installed')
  v=env('visual')
  pip(v,'playwright==1.56.0','imageio-ffmpeg==0.6.0')
 b=browser(old.get('browser'))
 if not b:
  code='from playwright.sync_api import sync_playwright;from pathlib import Path;p=sync_playwright().start();print(p.chromium.executable_path);p.stop()'
  b=run([v,'-I','-B','-c',code],capture_output=True,text=True).stdout.strip()
  if not P(b).exists():
   if args.check:sys.exit('Chromium not installed')
   run([v,'-m','playwright','install','chromium'])
 ff=shutil.which('ffmpeg') or run([v,'-I','-B','-c','import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())'],capture_output=True,text=True).stdout.strip()
 run([ff,'-version'],stdout=sp.DEVNULL)
 if not P(b).is_file():sys.exit('Browser unavailable')
 cfg=dict(voice_python=str(py),model=str(model),visual_python=str(v),browser=b,ffmpeg=ff,provider='OmniVoice')
 if not args.check:
  HOME.mkdir(exist_ok=True,parents=True)
  tmp=CONFIG.with_suffix('.tmp');tmp.write_text(json.dumps(cfg,indent=2),encoding='utf8');tmp.replace(CONFIG)
 bank=read(VOICE/'voices.json')
 anchors=sum(k.startswith('a') for k in bank)
 print(json.dumps(dict(ready=True,engine='OmniVoice',reused=reused,characters=len(bank)-anchors,anchors=anchors,variants=len(read(VOICE/'variants.json')),groups=len(read(ROOT/'assets/sources.json')),home=str(HOME))))
if __name__=='__main__':main()
