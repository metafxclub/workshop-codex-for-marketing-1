"""Local CLI for the Codex workshop. No server or credentials needed."""
import argparse,sys
from pathlib import Path
from sources import CARDS
from setup import HERE,ROOT,CONFIG,VOICE,read,run
ASSETS=ROOT/'assets'
LOOKS={x['look']:x for x in read(ASSETS/'looks.json')}
BANK=read(VOICE/'voices.json')
VARIANTS={(r['voice'],r['file']) for r in read(VOICE/'variants.json')}
URL='https://github.com/metafxclub/workshop-codex-for-marketing-1'
FIELDS={'title','look','method','lines','fps','seconds','steps'}
OPTIONS={
 'mood':'normal calm whisper fear urgent sad laugh horror',
 'action':'listen stand walk open point shock',
 'prop':'door letter key box bell book',
 'shot':'close wide','place':'home river night'}
RANGES={'speed':(.7,1.35),'pause':(0,10),'seed':(0,2**32-1),'gain_db':(-12,6)}
def require(ok,message):
 if not ok:raise ValueError(message)
def number(x,lo,hi):
 return type(x) in (float,int) and lo<=x<=hi
def validate(data):
 require(isinstance(data,dict) and not set(data)-FIELDS,'Unknown project option. This workshop only accepts local OmniVoice scripts.')
 look=data.get('look')
 if str(look).upper() in CARDS:look=data['look']=CARDS[str(look).upper()]
 require(look in LOOKS,'Choose a look from 01 to 10')
 require(data.get('method') in LOOKS[look]['methods'],'Choose one of '+str(LOOKS[look]['methods']))
 require(isinstance(data.get('title'),str) and data['title'].strip(),'Missing title')
 require(type(data.get('fps')) is int and data['fps'] in [24,25,30],'fps must be 24, 25 or 30')
 require(type(data.get('steps',18)) is int and 12<=data.get('steps',18)<=48,'steps must be 12 through 48')
 if 'seconds' in data:
  require(number(data['seconds'],1,600) and abs(data['seconds']*data['fps']-round(data['seconds']*data['fps']))<1e-6,'Use 1 to 600 seconds aligned with fps')
 require(isinstance(data.get('lines'),list) and 1<=len(data['lines'])<=240,'Provide 1 to 240 lines')
 for i,l in enumerate(data['lines'],1):
  fields={'voice','text','caption','sign','heading','side','variant','radio'}|set(OPTIONS)|set(RANGES)
  require(isinstance(l,dict) and not set(l)-fields,f'Line {i} has an unknown option')
  require(l.get('voice') in BANK,f'Line {i} needs an OmniVoice ID')
  if 'variant' in l:require((l['voice'],l['variant']) in VARIANTS,f'Line {i} unknown take')
  for k,n in [('text',160),('caption',90),('sign',24),('heading',32)]:
   if k in l or k=='text':
    require(isinstance(l.get(k),str) and l[k].strip() and len(l[k])<=n,f'Line {i} invalid {k}, maximum {n} characters')
  for k in OPTIONS:
   if k in l or k=='mood':require(l.get(k) in OPTIONS[k].split(),f'Line {i} choose {k} from '+OPTIONS[k])
  for k in RANGES:
   if k in l:require(number(l[k],*RANGES[k]) and (k!='seed' or type(l[k]) is int),f'Line {i} invalid {k}')
  for k in ('radio','side'):
   if k in l:require(type(l[k]) is bool,f'Line {i} use a boolean for {k}')
 return data
def welcome():
 for name in ['board','01','03','04','07','08','09','10']:
  if not (ASSETS/'gallery'/(name+'.jpg')).is_file():sys.exit('Missing gallery image '+name)
 print('Workshop Codex for Marketing - 1')
 print('![เลือกภาพสำหรับละครของคุณ]('+str((ASSETS/'gallery/board.jpg').as_posix())+')')
 print('[ดูภาพแยกและฟังเสียงครบทุกคน]('+URL+'#readme)')
 for code in ['m08-voice','f02-voice','OmniVoice-Reel']:
  print((VOICE/(code+'.mp3')).as_posix())
 print('อยากทำละครสั้นเรื่องอะไรครับ ลองเรื่องผีไหม หรือมีฉากที่อยากเห็นอยู่แล้ว? เลือกภาพ M1–M6 แล้วลองจับคู่เสียงกันครับ')
def validate_timeline(path):
 data=read(path)
 data['look']=CARDS.get(str(data['look']).upper(),data['look'])
 return data
def main():
 pa=argparse.ArgumentParser()
 pa.add_argument('command',choices=['start','gallery','voices','validate','prepare','speak','render','frames'])
 pa.add_argument('story',type=Path,nargs='?')
 pa.add_argument('--preview',action='store_true')
 args=pa.parse_args()
 cmd=args.command
 if cmd=='voices':
  for k,v in sorted(BANK.items()):print(k,v['name'],v['label'],', '.join(v['tracks']))
  return
 if cmd in ('start','gallery'):
  if cmd=='start':
   run([sys.executable,'-B','-X','utf8',HERE/'setup.py'])
   run([sys.executable,'-B','-X','utf8',HERE/'sources.py','install'])
   run([sys.executable,'-B','-X','utf8',HERE/'dependencies.py'])
  welcome();return
 if not args.story:pa.error('Provide project/story.json')
 story=args.story.resolve()
 data=validate(read(story))
 print('OK',data['title'],len(data['lines']),LOOKS[data['look']]['name'],flush=True)
 if cmd=='validate':return
 if ROOT in story.parents:sys.exit('Copy the example into a separate project folder first.')
 from native import prepare,render_native
 if cmd=='prepare':prepare(story.parent,data);return
 run([sys.executable,'-B','-X','utf8',HERE/'setup.py'])
 cfg=read(CONFIG)
 require(cfg['provider']=='OmniVoice','OmniVoice required')
 run([cfg['voice_python'],'-B','-X','utf8',HERE/'speak.py',story])
 if cmd=='speak':return
 render_native(story.parent,validate_timeline(story.parent/'timeline.json'),args.preview,cmd=='frames')
if __name__=='__main__':
 try:main()
 except ValueError as err:sys.exit(str(err))
