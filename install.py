"""Install one Codex workshop. Keep machine-specific settings outside this repository."""
import argparse, json, os, shutil, subprocess as sp, sys
from pathlib import Path
if sys.version_info<(3,10):sys.exit('Please run with Python 3.11 or 3.12.')
ROOT=Path(__file__).resolve().parent
NAME='workshop-codex-for-marketing-1'
MARKET='metafxclub-workshops'
SELECTOR=NAME+'@'+MARKET
SKILL=ROOT/'plugins'/NAME/'skills/workshop-1'
SCRIPTS=SKILL/'scripts'
def run(*args):
 return sp.run([str(x) for x in args],check=True)
def copy_skill(folder):
 target=folder/'workshop-1'
 marker=target/'.installed-by-workshop-1'
 if target.exists():
  if target.is_symlink() or not marker.is_file() or marker.read_text(encoding='utf8')!=SELECTOR:
   sys.exit('This destination is already in use. Kept existing files at '+str(target))
  for f in SKILL.rglob('*'):
   if f.is_file() and (not (target/f.relative_to(SKILL)).is_file() or f.read_bytes()!=(target/f.relative_to(SKILL)).read_bytes()):
    sys.exit('Installed skill differs. Kept local files at '+str(target)+'. Use a new folder or the native plugin installer.')
 else:
  shutil.copytree(SKILL,target,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
  marker.write_text(SELECTOR,encoding='utf8')
 return target
def native(cli):
 if os.getenv('CODEX_HOME'):
  Path(os.environ['CODEX_HOME']).expanduser().mkdir(parents=True,exist_ok=True)
 def capture(*args):
  return sp.check_output([cli,'plugin',*map(str,args),'--json'],encoding='utf8')
 def listed():
  result=json.loads(capture('list'))
  rows=result.get('installed',result.get('plugins',[]))
  return next((p for p in rows if p['pluginId']==SELECTOR),None)
 run(cli,'plugin','marketplace','add',ROOT)
 data=json.loads(capture('add',SELECTOR))
 row=listed()
 if not row or not row.get('installed') or not row.get('enabled'):
  sys.exit('Codex did not enable '+SELECTOR+'. Check Codex plugin settings.')
 return Path(data['installedPath'])/'skills/workshop-1'
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--python',help='Python executable in an existing OmniVoice installation')
 p.add_argument('--model',help='Existing local OmniVoice checkpoint directory')
 p.add_argument('--check',action='store_true',help='Verify voice files, model, browser and encoder without installing')
 p.add_argument('--skill-dir',type=Path,help='Use the standalone skill layout in this parent directory')
 args=p.parse_args()
 options=[x for k in ('python','model') if getattr(args,k) for x in ('--'+k,getattr(args,k))]
 if args.check:options.append('--check')
 print('Local voice engine • OmniVoice • https://huggingface.co/k2-fsa/OmniVoice#license • CC BY-NC',flush=True)
 run(sys.executable,'-B','-X','utf8',SCRIPTS/'setup.py','--verify',*options)
 dest=SKILL
 if not args.check:
  cli=shutil.which('codex')
  if not cli and os.name=='nt' and os.getenv('LOCALAPPDATA'):
   desktop=Path(os.environ['LOCALAPPDATA'])/'Programs/OpenAI/Codex/bin/codex.exe'
   if desktop.is_file():cli=str(desktop)
  if cli and not args.skill_dir:
   has_plugin=sp.run([cli,'plugin','add','--help'],stdout=sp.DEVNULL,stderr=sp.DEVNULL).returncode==0
  else:has_plugin=False
  if has_plugin:
   dest=native(cli)
   print('Codex plugin enabled • '+SELECTOR,flush=True)
  else:
   dest=copy_skill(args.skill_dir or Path.home()/'.agents/skills')
   print('Standalone Codex skill installed • $workshop-1')
  if not (dest/'SKILL.md').is_file():sys.exit('Skill was not copied to '+str(dest))
 print('SKILL • '+str(dest/'SKILL.md'),flush=True)
 run(sys.executable,'-B','-X','utf8',dest/'scripts/workshop.py','gallery')
if __name__=='__main__':main()
