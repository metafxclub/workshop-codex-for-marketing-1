"""OmniVoice is the sole speech backend. Runs in the interpreter selected by setup."""
from pathlib import Path
import json,sys,os,hashlib,math
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
from setup import CONFIG,VOICE,read,digest
from sources import checked_story,load_project
from workshop import validate
from omnivoice import OmniVoice
import torch
RATE=48000
BANK=read(VOICE/'voices.json')
EXTRA=read(VOICE/'variants.json')
TIMBRE={'normal':1,'calm':.94,'whisper':.93,'fear':1.045,'urgent':1.085,'sad':.92,'laugh':1.025,'horror':.94}
def clean(samples,sr,mode):
 a=np.asarray(samples,dtype='float32').reshape(-1)
 if not np.isfinite(a).all() or len(a)<sr*.18:raise ValueError('Empty or invalid take')
 a=sosfilt(butter(2,73,'highpass',fs=sr,output='sos'),a)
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
def reference(row):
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
 speech=('[laughter] ' if mood=='laugh' else '[sigh] ' if mood=='sad' else '')+row['text']
 return dict(text=speech,ref=ref['file'],reference=ref['text'],direction=instruct,speed=float(row.get('speed',np.clip(TIMBRE[mood]*q['speed'],.8,1.19))),mood=mood,seed=row.get('seed',6701))
def make(plan,dest,steps):
 cfg=read(CONFIG)
 if cfg['provider']!='OmniVoice':raise RuntimeError('Only OmniVoice is supported')
 torch.set_num_threads(min(4,os.cpu_count() or 1))
 torch.set_num_interop_threads(1)
 dest.mkdir(exist_ok=True)
 model=None; prompts={};takes=[]
 with torch.inference_mode():
  for i,line in enumerate(plan['lines']):
   p=reference(line); src=VOICE/p['ref']
   key=hashlib.sha256(json.dumps([p,steps,digest(src),'omni-v1'],sort_keys=True).encode()).hexdigest()[:20]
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
    sf.write(tmp,clean(samples,model.sampling_rate,p['mood']),RATE,format='WAV',subtype='PCM_16')
    tmp.replace(target)
   takes.append((target,p))
 return takes
def stamp(s):
 ms=round(s*1000)
 return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
def render(f):
 work=f.parent
 plan=validate(load_project(f))
 plan['story_context']=checked_story(work,plan)['story_context']
 takes=make(plan,work/'takes',plan.get('steps',18))
 audio=[np.zeros(int(.12*RATE))];clock=len(audio[0]);captions=[]
 for i,(row,(file,recipe)) in enumerate(zip(plan['lines'],takes)):
  a,sr=sf.read(file,dtype='float32')
  if sr!=RATE or len(a)<RATE*.15:raise ValueError('Invalid take: '+file.name)
  row.update(start=clock/RATE,end=(clock+len(a))/RATE,reference=recipe['ref'],take=file.name)
  if row.get('radio'):
   a=np.tanh(sosfilt(butter(2,[200,4900],'bandpass',fs=RATE,output='sos'),a)*1.5)
  a*=10**(row.get('gain_db',0)/20)
  delay=round(row.get('pause',.28 if i+1<len(takes) else .7)*RATE)
  clock+=len(a)+delay
  audio.extend([a,np.zeros(delay)])
  captions.append(f"{i+1}\n{stamp(row['start'])} --> {stamp(row['end'])}\n{row['text']}")
 target=plan.get('seconds')
 if target is not None and clock>target*RATE:
  raise ValueError(f'Speech and pauses need {clock/RATE:.2f}s. Shorten the script or reduce pauses. No dialogue was cut.')
 frames=math.ceil((target if target else clock/RATE)*plan['fps'])
 plan.update(frames=frames,duration=frames/plan['fps'],provider='OmniVoice')
 audio.append(np.zeros(max(0,round(plan['duration']*RATE)-clock)))
 sf.write(work/'voices.wav',.93*np.tanh(np.concatenate(audio)/.93),RATE,subtype='PCM_24')
 (work/'dialogue.srt').write_text('\n\n'.join(captions)+'\n',encoding='utf-8-sig')
 (work/'timeline.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':render(Path(sys.argv[1]).resolve())
