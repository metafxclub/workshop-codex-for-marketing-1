"""Voice-synchronised native staging. All character, pose, set and camera work belongs to Town."""
from pathlib import Path
import sys,json,os,shutil,subprocess as sp,re
from setup import read,run,HOME

def blender(engine):
 choices=[os.getenv('WORKSHOP_BLENDER'),shutil.which('blender'),HOME/'tools/blender-5.2.6-windows-x64/blender.exe']
 if (HOME/'blender.json').is_file():choices.append(read(HOME/'blender.json').get('path'))
 for root in [engine,*engine.parents[:2],*Path(__file__).resolve().parents]:
  cfg=root/'town-story-engine/settings.json' if root!=engine else root/'settings.json'
  if cfg.is_file():choices.append(read(cfg).get('blender'))
  choices.extend((root/'town-story-runtime').glob('blender*/blender.exe'))
 choices.extend(sorted((Path(os.getenv('ProgramFiles','/'))/'Blender Foundation').glob('Blender */blender.exe'),reverse=True))
 choices.append('/Applications/Blender.app/Contents/MacOS/Blender')
 for b in choices:
  if b and Path(b).is_file():return Path(b).resolve()
 raise ValueError('Town needs Blender. Install Blender 5.x or set WORKSHOP_BLENDER to its executable. No replacement renderer was used.')

def save(p,obj):
 p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
def word_timings(line):
 # Keep each phrase within its recorded take. No word can span a directed rest.
 for part in line.get('parts') or [line]:
  tokens=part['text'].split()
  for j,token in enumerate(tokens):
   yield token,[part['start']+(part['end']-part['start'])*v/len(tokens) for v in (j,j+1)]
def stage(engine,clip,data,build):
 plan=read(clip/'plan.json')
 lines=data['lines'];beats=plan['beats']
 if data['look']=='06':
  for b in beats:
   if b.get('place'):
    b['shots']=[dict(at=0,on=list(b['place']),size='wide',height='high',az=32,move='hold',follow=False,world_az=True)]
 if len(lines)!=len(beats) or not all(b['text'].split()==l['text'].split() for b,l in zip(beats,lines)):
  raise ValueError('Town needs one authored beat per spoken line, with matching text. Split long lines into beats.')
 for name in plan['cast'].values():
  if not re.fullmatch('[A-Za-z0-9_-]+',name) or not (engine/'assets/avatars_classic'/name/'avatar.json').is_file():
   raise ValueError('Unknown Town cast member: '+str(name))
 words=[];times=[]
 for l,b in zip(lines,beats):
  if not b.get('set') or not b.get('place') or not b.get('do'):raise ValueError('Missing Town set, marks or actions')
  for token,span in word_timings(l):
   words.append(token);times.append(span)
 save(build/'plan.json',plan)
 save(build/'timings.json',dict(words=words,times=times,duration=data['duration']))
 sys.path.insert(0,str(engine/'bounce/tools'))
 import plan_story
 if Path(plan_story.__file__).resolve()!=engine/'bounce/tools/plan_story.py':raise RuntimeError('Unexpected Town source')
 fps,segs,frames_of,make=plan_story.load(str(build))
 if data['fps']!=fps:raise ValueError('Use 24 fps for the Town pipeline')
 result=[]
 for i,(_,start,end,location,_) in enumerate(segs):
  a,b=frames_of(start,end)
  baked=make(i).bake(fps)
  if b<=a or len(baked['frames'])!=b-a:raise ValueError('Frame mismatch for beat '+str(i))
  path=build/('beat_%03d.json'%i);save(path,baked)
  result.append((path,b-a))
 if sum(n for _,n in result)!=data['frames']:raise ValueError('Wrong number of native frames')
 return result
def draw(engine,clip,data,build,width,stills=False):
 batches=stage(engine,clip,data,build)
 exe=blender(engine)
 frames=build/'frames';frames.mkdir(exist_ok=True)
 counter=0
 for i,(src,count) in enumerate(batches):
  out=build/('part_%03d'%i);out.mkdir(exist_ok=True)
  cmd=[exe,'--background','--factory-startup','--disable-autoexec','--python-exit-code','1','--python',engine/'bounce/render/blender_render.py','--',src,out,'--res',f'{width}x{width*16//9}','--samples','6' if width<1080 else '24','--quality','preview' if width<1080 else 'final','--blur','0']
  choose=min(count,max(1,round(count*.31)))
  if stills:cmd+=['--frames',f'{choose}-{choose}']
  print('Town • Blender',i+1,'/',len(batches),flush=True)
  log=build/('blender_%03d.log'%i)
  with log.open('wb') as stream:run(cmd,stdout=stream,stderr=sp.STDOUT,env=dict(os.environ,OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2'))
  if b'RENDERED' not in log.read_bytes():raise ValueError('Town rendering failed, see '+str(log))
  for j in ([choose] if stills else range(1,count+1)):
   (out/('%04d.png'%j)).replace(frames/('%06d.png'%counter));counter+=1
 return frames
