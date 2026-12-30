"""Invoke the selected upstream project. No generic picture backend."""
from pathlib import Path
import os,shutil,subprocess as sp,sys,json,tempfile,re
from setup import CONFIG,ROOT,HERE,read,run
from sources import checked_story,KEYS
def write(path,data):
 path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
def need(file):
 if not file.is_file() or not file.stat().st_size:
  raise ValueError('Create this native project file using the selected skill first: '+str(file))
 return file
def copy_once(src,dst):
 if not dst.exists():
  if src.is_dir():shutil.copytree(src,dst,ignore=shutil.ignore_patterns('node_modules','__pycache__'))
  else:shutil.copyfile(src,dst)
def prepare(work,data):
 r=checked_story(work,data);key=r['engine'];root=Path(r['root'])
 project=work/'native'/key
 project.mkdir(parents=True,exist_ok=True)
 if key=='motion':
  run([sys.executable,'-B','-X','utf8',root/'scripts/setup_workspace.py','--root',project])
 elif key=='cartoon':
  (project/'src').mkdir(exist_ok=True);(project/'public').mkdir(exist_ok=True)
  copy_once(root/'templates/starter/package.json',project/'package.json')
  copy_once(root/'templates/starter/index.tsx',project/'src/index.tsx')
  copy_once(root/'templates/bridge',project/'src/bridge')
 elif key=='paper':
  for f in ['engine','scripts']:copy_once(root/f,project/f)
  (project/'episode').mkdir(exist_ok=True)
 elif key=='shadow':
  copy_once(root/'kit/starters/short',project/'film')
  f=project/'film/film.json'
  cfg=read(f);cfg['watermark']=False;write(f,cfg)
 elif key=='town':
  copy_once(root/'examples/demo/plan.json',project/'example-only.json')
 elif key=='ghost':
  copy_once(root/'references/style-2d-thai-ghost.md',project/'direction-guide.md')
 elif key=='crime':
  copy_once(root/'templates/script-template.txt',project/'script-template.txt')
  copy_once(root/'example/room404/episode.js',project/'example-only.js')
  copy_once(root/'engine',project/'engine')
 r.update(project=str(project),story=data['title'],brief=data.get('brief'),voice='OmniVoice')
 write(project/'dispatch.json',r)
 print('Use the selected writing and production guides for staging in',project)
 for p in r['instructions']:print(p)
 return project
def executable(name):
 env=os.getenv('WORKSHOP_'+name.upper())
 if env and Path(env).is_file():return env
 p=shutil.which(name)
 if not p and os.name=='nt':
  for d in (Path(os.getenv('ProgramFiles','/'))/'nodejs',Path(os.getenv('LOCALAPPDATA','/'))/'Programs/nodejs'):
   p=shutil.which(name,path=str(d))
   if p:break
 if not p:raise ValueError('Missing native dependency: '+name+' (set WORKSHOP_'+name.upper()+')')
 return p
def node_install(folder):
 if (folder/'node_modules'/'playwright').exists() or (folder/'node_modules'/'.bin'/('remotion.cmd' if os.name=='nt' else 'remotion')).exists():return
 manager=next((k for k in ('npm','pnpm') if shutil.which(k) or os.getenv('WORKSHOP_'+k.upper())),None)
 if not manager:raise ValueError('Install Node.js with npm or pnpm for this module')
 args=['install','--no-fund','--no-audit'] if manager=='npm' else ['install']
 run([executable(manager),*args],cwd=folder)
def ffmpeg(cfg,*args,cwd=None):
 run([cfg['ffmpeg'],'-loglevel','error','-y',*args],cwd=cwd)
def sync_shadow(tl,data):
 # The native builder inserts 250 ms after every take. Keep its staging and
 # map positions inside each gap onto the actual interval between takes.
 if [l['text'] for l in tl['lines']]!=[l['text'] for l in data['lines']]:
  raise ValueError('Native dialogue and OmniVoice text differ')
 if data['duration']>120:raise ValueError('Silhouette shorts support up to 120 seconds')
 if abs(tl['lines'][0]['start']-data['lines'][0]['start'])>.06:
  raise ValueError('Begin film/story.py with a 0.12 second beat')
 anchors=[(0.,0.)]
 for line,take in zip(tl['lines'],data['lines']):
  duration=take['end']-take['start']
  if abs(line['dur']-duration)>.06:raise ValueError('Native take duration differs from OmniVoice')
  anchors.extend([(line['start'],take['start']),(line['start']+line['dur'],take['end'])])
  line.update(start=take['start'],dur=duration)
 anchors.append((tl['end'],data['duration']))
 def at(t):
  for (a,x),(b,y) in zip(anchors,anchors[1:]):
   if t<=b:return x+(y-x)*(t-a)/(b-a)
  return data['duration']
 for scene in tl['scenes']:
  scene.update(start=at(scene['start']),end=at(scene['end']))
  if scene['end']<=scene['start']:raise ValueError('Leave time for scene '+scene['name']+' in the voice plan')
 tl['marks']={k:at(t) for k,t in tl['marks'].items()}
 for effect in tl['sfx']:effect['t']=at(effect['t'])
 tl['end']=data['duration']
def render_shadow(root,p,data,work,build,width,cfg):
 film=p/'film';engine=root/'kit/engine'
 if data['fps']!=30:raise ValueError('Silhouette short projects use 30 fps')
 if read(film/'film.json').get('format')!='short':raise ValueError('Use the portrait short format')
 need(film/'story.py')
 if (film/'story.py').read_bytes()==(root/'kit/starters/short/story.py').read_bytes():raise ValueError('Author film/story.py first')
 node_install(engine)
 # Let the original builder derive the action timeline from the actual OmniVoice takes.
 vo=film/'vo';vo.mkdir(exist_ok=True)
 for i,l in enumerate(data['lines']):
  dst=vo/('line_%03d.wav'%i)
  ffmpeg(cfg,'-ss',str(l['start']),'-i',work/'voices.wav','-t',str(l['end']-l['start']),'-ar','48000','-ac','1','-c:a','pcm_s16le',dst)
 run([sys.executable,'-B','-X','utf8',root/'kit/common/build.py',film],cwd=root/'kit')
 tl=read(film/'timeline.json')
 sync_shadow(tl,data)
 calendar=read(film/'calendar.json')
 for slot,scene in zip(calendar['scenes'],tl['scenes']):slot['start']=scene['start']
 write(film/'timeline.json',tl);write(film/'calendar.json',calendar)
 if not (film/'env.json').exists():write(film/'env.json',{})
 env=dict(os.environ,N=str(data['frames']),S0='0',TIER='ANYGPU',SS_SCALE=str(width/720))
 run([executable('node'),engine/'render_frames.js',film,build],cwd=engine,env=env)
 return ['-framerate','30','-i',build/'f%05d.jpg']
def render_native(work,data,preview=False,stills=False):
 cfg=read(CONFIG)
 if not cfg['provider']==data['provider']=='OmniVoice':raise ValueError('OmniVoice required')
 sel=checked_story(work,data);key=sel['engine'];root=Path(sel['root'])
 if data.get('story_context')!=sel['story_context']:raise ValueError('โจทย์เปลี่ยน ให้ทบทวนบทและสร้างเสียงใหม่')
 p=work/'native'/key
 if not (p/'dispatch.json').is_file():prepare(work,data)
 record=read(p/'dispatch.json')
 if any(record.get(k)!=sel[k] for k in (*KEYS,'mode','story_guides','story_context')):
  raise ValueError('Run prepare for this selection first and check the native story guides')
 if record.get('brief')!=data.get('brief') or record.get('story')!=data['title']:
  raise ValueError('บรีฟหรือชื่อเรื่องเปลี่ยนไป ให้ทบทวนบทและรัน prepare อีกครั้ง')
 width=360 if preview else 1080
 height=width*16//9
 build=Path(tempfile.mkdtemp(prefix='run-',dir=p))
 write(build/'selected.json',sel)
 print('Native module:',key,sel['revision'],sel['entry'],flush=True)
 movie=build/'visual.mp4'
 inputs=['-i',movie]
 if stills and key!='town':raise ValueError('Use the selected skill’s native snapshot command for this engine.')
 if key=='town':
  import town_native
  need(p/'plan.json')
  files=town_native.draw(root,p,data,build,width,stills)
  if stills:
   print(files);return
  inputs=['-framerate',str(data['fps']),'-i',files/'%06d.png']
 elif key=='motion':
  hf=p/'hf';need(hf/'index.html');need(hf/'timeline.json')
  rig='personkit' if sel['mode']=='personkit' else 'flatkit'
  if not any(rig in f.read_text(encoding='utf-8-sig').lower() for f in hf.rglob('*.py') if 'node_modules' not in f.parts):
   raise ValueError('Build the native scenes with '+rig+' in native/motion/hf')
  hfbin=os.getenv('WORKSHOP_HYPERFRAMES') or shutil.which('hyperframes')
  start=[hfbin] if hfbin else [executable('npx'),'--yes','hyperframes@0.8.186']
  run([*start,'check','--json'],cwd=hf)
  run([*start,'render','--quality','draft' if preview else 'delivery','--fps',data['fps'],'--workers','1','-o',movie],cwd=hf)
 elif key=='cartoon':
  need(p/'src/index.tsx');need(p/'SCRIPT.md')
  if all((p/'src/bridge'/f).read_bytes()==(root/'templates/bridge'/f).read_bytes() for f in ['story.ts','build.ts'] if (p/'src/bridge'/f).exists()) and (p/'src/index.tsx').read_bytes()==(root/'templates/starter/index.tsx').read_bytes():
   raise ValueError('Adapt the native Remotion composition to this episode first')
  node_install(p)
  comp=(p/'composition.txt').read_text('utf8').strip() if (p/'composition.txt').exists() else 'BridgeShort'
  if not re.fullmatch('[A-Za-z0-9-]+',comp):raise ValueError('Invalid Remotion composition ID')
  cli=p/'node_modules/.bin'/('remotion.cmd' if os.name=='nt' else 'remotion')
  run([need(cli),'render','src/index.tsx',comp,movie,'--codec=h264','--muted','--gl=swiftshader','--concurrency=1','--scale='+str(width/1080),'--browser-executable='+cfg['browser']],cwd=p)
 elif key=='paper':
  need(p/'episode/story.js')
  run([cfg['visual_python'],'-B','-X','utf8',HERE/'paper_local.py',p,movie,width,data['fps']],cwd=p)
 elif key=='shadow':
  inputs=render_shadow(root,p,data,work,build,width,cfg)
 elif key=='crime':
  from crime_native import render_crime
  target=render_crime(root,p,data,work,build,width,cfg,preview)
  write(work/(target.stem+'.engine.json'),dict(**sel,voice='OmniVoice',frames=data['frames'],run=str(build)))
  print(target)
  return
 elif key=='ghost':
  need(p/'direction.md');need(p/'index.html')
  run([cfg['visual_python'],'-B','-X','utf8',HERE/'ghost_local.py',p,build,width,data['frames'],data['fps']],cwd=p)
  inputs=['-framerate',str(data['fps']),'-i',build/'%06d.jpg']
 else:raise ValueError('No native renderer for selection')
 if inputs[1]==movie:
  need(movie)
  info=sp.run([cfg['ffmpeg'],'-hide_banner','-i',str(movie)],capture_output=True,text=True,errors='replace')
  d=re.search(r'Duration: (\d+):(\d+):([\d.]+)',info.stderr)
  if not d or abs(sum(float(v)*k for v,k in zip(d.groups(),[3600,60,1]))-data['duration'])>1.5/data['fps']:
   raise ValueError('Adjust the native timeline to match the spoken performance before export')
 effects=[f'scale={width}:{height}:force_original_aspect_ratio=decrease',f'pad={width}:{height}:(ow-iw)/2:(oh-ih)/2','setsar=1']
 if sel['mode']=='tape':effects+=['noise=alls=11:allf=t+u','eq=saturation=0.64:contrast=1.08',"drawgrid=w=iw:h=4:t=1:c=black@0.14"]
 if sel['mode']=='cctv':effects+=['hue=s=0.25','colorbalance=gm=0.10:bm=0.04','drawgrid=w=iw:h=5:t=1:c=black@0.16']
 if key=='town':
  shutil.copyfile(work/'dialogue.srt',build/'dialogue.srt')
  shutil.copyfile(ROOT/'assets/stage/thai.ttf',build/'thai.ttf')
  effects.append("subtitles=dialogue.srt:fontsdir=.:force_style='FontName=Noto Sans Thai,FontSize=11,Outline=1,MarginV=52,Alignment=2'")
 target=work/('preview.mp4' if preview else 'film.mp4')
 tmp=build/'export.mp4'
 ffmpeg(cfg,*inputs,'-i',work/'voices.wav','-map','0:v:0','-map','1:a:0','-vf',','.join(effects),'-fps_mode','cfr','-r',str(data['fps']),'-c:v','libx264','-threads','4','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',tmp,cwd=build)
 tmp.replace(target)
 write(work/(target.stem+'.engine.json'),dict(**sel,voice='OmniVoice',frames=data['frames'],run=str(build)))
 print(target)
