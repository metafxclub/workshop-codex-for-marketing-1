"""Local CLI for the Codex workshop. No server or credentials needed."""
import argparse,json,sys
from pathlib import Path
from sources import LOOKS,STORIES,resolve_story,load_project,checked_story
from setup import HERE,ROOT,CONFIG,VOICE,read,run
from pacing import BEATS,check_pace,direction,phrases,speech_speed
ASSETS=ROOT/'assets'
BANK=read(VOICE/'voices.json')
VARIANTS={(r['voice'],r['file']) for r in read(VOICE/'variants.json')}
URL='https://github.com/metafxclub/workshop-codex-for-marketing-1'
FIELDS={'title','look','story_style','method','series','brief','lines','fps','seconds','steps','pace'}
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
 data=resolve_story(data)
 check_pace(data.get('pace','auto'),'Project')
 require(isinstance(data.get('title'),str) and data['title'].strip(),'Missing title')
 require(type(data.get('fps')) is int and data['fps'] in [24,25,30],'fps must be 24, 25 or 30')
 require(type(data.get('steps',18)) is int and 12<=data.get('steps',18)<=48,'steps must be 12 through 48')
 if 'seconds' in data:
  require(number(data['seconds'],1,600) and abs(data['seconds']*data['fps']-round(data['seconds']*data['fps']))<1e-6,'Use 1 to 600 seconds aligned with fps')
 require(isinstance(data.get('lines'),list) and 1<=len(data['lines'])<=240,'Provide 1 to 240 lines')
 for i,l in enumerate(data['lines'],1):
  fields={'voice','text','caption','sign','heading','side','variant','radio','pace','beat','breaks'}|set(OPTIONS)|set(RANGES)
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
  check_pace(l.get('pace','auto'),f'Line {i}')
  require(l.get('beat','auto') in BEATS,f'Line {i} choose beat from '+', '.join(BEATS))
  phrases(l,i)
 return data
def menu_rows():
 # The offline picker loads this same JSON literal as a classic local script.
 raw=(ASSETS/'gallery/menu.js').read_text(encoding='utf8')
 return json.loads(raw.removeprefix('const menu = '))
def choice_guide():
 rows=['| หมายเลข | สไตล์ภาพ | วิธีเล่าเรื่อง | เหมาะกับเรื่อง |','|---|---|---|---|']
 for code,item in menu_rows().items():
  rows.append(f"| {code} | {item['name']} | {item['summary']} | {item['fits']} |")
 return '\n'.join(rows)+"""

**วิธีเลือก** บอกหัวข้อสั้น ๆ ก็เริ่มได้ แนวเรื่องในตารางเป็นเพียงคำแนะนำ

- **ใช้คู่เดิม** พิมพ์ “เลือก M1 เรื่องผีโรงพยาบาล” จะได้ทั้งภาพและวิธีเล่าของ M1
- **สลับคู่** พิมพ์ “ใช้ภาพ M2 เล่าแบบ M1 เรื่องผีโรงพยาบาล” จะได้ภาพเมืองบล็อก 3D กับโครงเรื่องห้าช่วงของ M1
- **มีบทอยู่แล้ว** พิมพ์ “คงบทเดิม เปลี่ยนเฉพาะภาพเป็น M4” เพื่อใช้ภาพกระดาษตัด

จับคู่ได้ 49 แบบ เลือกภาพ M1 แบบหน้าตรงหรือหันข้างได้ ส่วนภาพ M2 เลือกแบบปกติ เทปหลอน หรือกล้องวงจรปิดได้"""
def welcome():
 for name in ['board',*(name for item in menu_rows().values() for name in item['pics'])]:
  if not (ASSETS/'gallery'/(name+'.jpg')).is_file():sys.exit('Missing gallery image '+name)
 chooser=ASSETS/'gallery/choose.html'
 if not chooser.is_file():sys.exit('Missing workshop picker')
 print('\n## เลือกภาพและวิธีเล่าเรื่อง M1–M7\n')
 print(choice_guide())
 print('\n![เลือกภาพสำหรับละครของคุณ]('+str((ASSETS/'gallery/board.jpg').as_posix())+')\n')
 print('[เปิดแท็บเลือกภาพและวิธีเล่าเรื่อง]('+chooser.as_posix()+')')
 print('[ดูภาพแยกและฟังเสียงครบทุกคน]('+URL+'#readme)')
 print('\n'+' · '.join(f"[{label}]({(VOICE/(code+'.mp3')).as_posix()})" for code,label in
       [('m08-voice','ฟังคราม'),('f02-voice','ฟังแพร'),('m11-voice','ฟังเบส Bass4'),('OmniVoice-Reel','ฟังเสียงรวม')]))
 print('\nอยากใช้ภาพแบบไหนและเล่าเรื่องอะไรครับ?')
def validate_timeline(path):
 return resolve_story(load_project(path))
def main():
 pa=argparse.ArgumentParser()
 pa.add_argument('command',choices=['start','gallery','voices','validate','pacing','prepare','speak','render','frames'])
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
 data=validate(load_project(story))
 checked_story(story.parent,data)
 print('OK',data['title'],len(data['lines']),'ภาพ',LOOKS[data['look']]['name'],'เล่าแบบ',data['story_style'],STORIES[data['method']]['name'],flush=True)
 if cmd=='validate':return
 if cmd=='pacing':
  for i,line in enumerate(data['lines']):
   d=direction(data,i)
   speed=speech_speed(line,BANK[line['voice']]['speed'],d['rate'])
   print(f"{i+1:03} {line['voice']} {line['mood']} · {d['pace']} {speed:.3f}× · {d['reason']} · พักท้าย {d['pause']:g} วิ",
         ' '.join(text+(f' [พัก {gap:g} วิ]' if gap else '') for text,gap in phrases(line,i+1)))
  return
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
