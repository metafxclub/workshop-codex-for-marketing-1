"""OmniVoice is the sole speech backend. Runs in the interpreter selected by setup."""
from pathlib import Path
import json,sys,os,hashlib,math
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
from setup import CONFIG,VOICE,read,digest
from sources import checked_story,load_project
from workshop import validate
from pacing import direction,inserted,phrases,speech_speed
from omnivoice import OmniVoice
import torch
RATE=48000
BANK=read(VOICE/'voices.json')
EXTRA=read(VOICE/'variants.json')
def clean(samples,sr,mode,finish=None):
 a=np.asarray(samples,dtype='float32').reshape(-1)
 if not np.isfinite(a).all() or len(a)<sr*.18:raise ValueError('Empty or invalid take')
 if finish=='studio':
  from studio_voice import studio
  a=studio(a,sr)
 else:a=sosfilt(butter(2,73,'highpass',fs=sr,output='sos'),a)
 n=sr//100
 e=np.mean(a[:len(a)//n*n].reshape(-1,n)**2,axis=1)**.5
 top=np.percentile(e,95)
 if top<.0003:raise ValueError('Silent take')
 ix=np.flatnonzero(e>top*.044)
 a=a[max(0,ix[0]-4)*n:(ix[-1]+8)*n]
 target={'whisper':.103,'sad':.11,'urgent':.148,'fear':.136,'calm':.121}.get(mode,.125)
 a*=target/(np.mean(e[e>top*.12]**2)**.5)
 a=np.tanh(a*1.09)*.92
 a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n)
 return resample_poly(a,RATE,sr).astype('float32')
def reference(row,rate=1.,first=True):
 ident=row['voice']
 q=BANK[ident]
 mood=row['mood']; ref=q['tracks'].get(mood,q['tracks']['normal'])
 if 'variant' in row:
  ref=next((r for r in EXTRA if r['voice']==ident and r['file']==row['variant']),None)
  if not ref:raise ValueError('Unknown variant for '+ident)
 elif mood=='laugh':
  ref=next((r for r in EXTRA if r['voice']==ident and r['role']=='laugh'),ref)
 instruct=q['direction']
 if mood=='whisper' and 'whisper' not in instruct:instruct=(instruct+', whisper').strip(', ')
 prefix='[laughter] ' if mood=='laugh' else '[sigh] ' if mood=='sad' else ''
 speech=(prefix if first else '')+row['text']
 return dict(text=speech,ref=ref['file'],reference=ref['text'],direction=instruct,speed=speech_speed(row,q['speed'],rate),mood=mood,seed=row.get('seed',6701))
def requests(plan):
 for i,line in enumerate(plan['lines']):
  rate=direction(plan,i)['rate']
  for j,(text,_) in enumerate(phrases(line,i+1)):
   yield i,line,reference(dict(line,text=text),rate,j==0)
def make(plan,dest,steps):
 cfg=read(CONFIG)
 if cfg['provider']!='OmniVoice':raise RuntimeError('Only OmniVoice is supported')
 torch.set_num_threads(min(4,os.cpu_count() or 1))
 torch.set_num_interop_threads(1)
 dest.mkdir(exist_ok=True)
 model=None; prompts={};takes=[[] for _ in plan['lines']]
 with torch.inference_mode():
  for i,line,p in requests(plan):
   src=VOICE/p['ref']
   finish=BANK[line['voice']].get('finish')
   version='omni-studio-v2' if finish=='studio' else 'omni-v1'
   key=hashlib.sha256(json.dumps([p,steps,digest(src),version],sort_keys=True).encode()).hexdigest()[:20]
   target=dest/(key+'.wav')
   if not target.exists():
    if model is None:
     model=OmniVoice.from_pretrained(cfg['model'],device_map='cpu',dtype=torch.float32,load_asr=False,local_files_only=True)
    if src not in prompts:
     ref,sr=sf.read(src,dtype='float32')
     prompts[src]=model.create_voice_clone_prompt(ref_audio=(torch.from_numpy(ref),sr),ref_text=p['reference'])
    print(f'OmniVoice {i+1}/{len(plan["lines"])} {p["ref"]}',flush=True)
    torch.manual_seed(p['seed']);np.random.seed(p['seed'])
    samples=model.generate(text=[p['text']],language='th',voice_clone_prompt=[prompts[src]],instruct=[p['direction'] or None],speed=[p['speed']],num_step=steps,guidance_scale=2.2,denoise=True)[0]
    tmp=target.with_suffix('.part')
    sf.write(tmp,clean(samples,model.sampling_rate,p['mood'],finish),RATE,format='WAV',subtype='PCM_16')
    tmp.replace(target)
   takes[i].append((target,p))
 return takes
def stamp(s):
 ms=round(s*1000)
 return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
def edges(a):
 # Only credit short, quiet margins. Preserve breaths and pauses inside the take.
 n=RATE//100
 power=np.mean(a[:len(a)//n*n].reshape(-1,n)**2,axis=1)
 active=np.flatnonzero(power>power.max()*.002)
 if not len(active):raise ValueError('Silent cached take')
 return min(12,active[0].item())*n,min(12,len(power)-1-active[-1].item())*n
def performances(plan,takes):
 for i,(line,files) in enumerate(zip(plan['lines'],takes)):
  chunks=[];parts=[];clock=0
  for (text,pause),(file,recipe) in zip(phrases(line,i+1),files,strict=True):
   a,sr=sf.read(file,dtype='float32')
   if sr!=RATE or a.ndim!=1 or len(a)<RATE*.15 or not np.isfinite(a).all():
    raise ValueError('Invalid take: '+file.name)
   if line.get('radio'):
    a=np.tanh(sosfilt(butter(2,[200,4900],'bandpass',fs=RATE,output='sos'),a)*1.5)
   a*=10**(line.get('gain_db',0)/20)
   gap=round(pause*RATE)
   parts.append(dict(text=text,take=file.name,start=clock/RATE,end=(clock+len(a))/RATE,pause=gap/RATE))
   chunks.extend([a,np.zeros(gap,dtype='float32')])
   clock+=len(a)+gap
  audio=np.concatenate(chunks)
  head,tail=edges(audio)
  yield audio,parts,files[0][1],head,tail
def assemble(work,plan,takes):
 audio=[np.zeros(int(.12*RATE),dtype='float32')];clock=len(audio[0]);captions=[]
 stream=performances(plan,takes)
 current=next(stream)
 for i,row in enumerate(plan['lines']):
  a,parts,recipe,head,tail=current
  current=next(stream,None)
  timing=direction(plan,i)
  delay=inserted(timing['pause'],tail,current[3] if current else 0,RATE,timing['reason'] in ('manual','end'))
  for part in parts:
   for k in ('start','end'):part[k]=round(clock+part[k]*RATE)/RATE
  timing.update(inserted=delay/RATE,speed=recipe['speed'])
  row.update(start=clock/RATE,end=(clock+len(a))/RATE,reference=recipe['ref'],delivery=timing,parts=parts)
  if len(parts)==1:row['take']=parts[0]['take']
  clock+=len(a)+delay
  audio.extend([a,np.zeros(delay,dtype='float32')])
  captions.append(f"{i+1}\n{stamp(row['start'])} --> {stamp(row['end'])}\n{row.get('caption',row['text'])}")
 target=plan.get('seconds')
 if target is not None and clock>target*RATE:
  raise ValueError(f'Speech and pauses need {clock/RATE:.2f}s. Shorten the script or reduce pauses. No dialogue was cut.')
 frames=math.ceil((target if target else clock/RATE)*plan['fps'])
 plan.update(frames=frames,duration=frames/plan['fps'],provider='OmniVoice')
 audio.append(np.zeros(max(0,round(plan['duration']*RATE)-clock)))
 sf.write(work/'voices.wav',.93*np.tanh(np.concatenate(audio)/.93),RATE,subtype='PCM_24')
 (work/'dialogue.srt').write_text('\n\n'.join(captions)+'\n',encoding='utf-8-sig')
 (work/'timeline.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf8')
def render(f):
 work=f.parent
 plan=validate(load_project(f))
 plan['story_context']=checked_story(work,plan)['story_context']
 takes=make(plan,work/'takes',plan.get('steps',18))
 assemble(work,plan,takes)
if __name__=='__main__':render(Path(sys.argv[1]).resolve())
