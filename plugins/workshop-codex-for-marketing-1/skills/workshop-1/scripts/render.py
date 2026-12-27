"""Draw the timed local scene in an isolated browser, then mux the OmniVoice performance."""
import sys, subprocess as sp
from pathlib import Path
from playwright.sync_api import sync_playwright
from setup import read,CONFIG,ROOT
from motion import smooth
STAGE=ROOT/'assets/stage'
BASE='http://workshop.invalid/'
MIME={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.ttf':'font/ttf'}
def local(route):
 url=route.request.url.split('?')[0]
 name=url.removeprefix(BASE)
 if not url.startswith(BASE) or '/' in name or '\\' in name or name.startswith('.'):return route.abort()
 file=STAGE/name
 if file.suffix not in MIME or not file.is_file():return route.abort()
 route.fulfill(status=200,body=file.read_bytes(),content_type=MIME[file.suffix])
def direct(data):
 actors={}
 for i,l in enumerate(data['lines']):
  actor=actors.setdefault(l['voice'],len(actors))
  l.update(at=max(0,l['start']-.06) if i else 0,actor=actor,side=l.get('side',bool(actor%2)))
  if i:data['lines'][i-1]['until']=l['at']
 data['lines'][-1]['until']=data['duration']
def frame(page,data,t,errors):
 l=next(a for a in reversed(data['lines']) if a['at']<=t)
 u=(t-l['at'])/(l['until']-l['at'])
 if not page.evaluate('([t,p])=>window.showFrame(t,p)',[t,smooth(min(1,u))]):
  raise ValueError('Shorten subtitle or split line: '+l['text'])
 if errors:raise RuntimeError('\n'.join(errors))
 return page.screenshot(type='jpeg',quality=95,timeout=30000)
def open_scene(browser,width,data,errors):
 page=browser.new_page(viewport={'width':width,'height':width*16//9},service_workers='block',locale='th-TH')
 page.on('pageerror',lambda e: errors.append(str(e)))
 page.route('**/*',local)
 page.goto(BASE+'index.html?render')
 if errors:raise RuntimeError('\n'.join(errors))
 page.evaluate('(data)=>window.startScene(data)',data)
 return page
def render(work,width,stills=None):
 cfg=read(CONFIG);data=read(work/'timeline.json')
 if not data['provider']==cfg['provider']=='OmniVoice':raise ValueError('OmniVoice required')
 direct(data)
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=cfg['browser'],headless=True,args=['--disable-background-networking','--disable-sync','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
  if stills:
   stills.mkdir(parents=True,exist_ok=True);bad=[]
   for n in range(1,11):
    errors=[];data['look']=f'{n:02d}';pg=None
    try:
     pg=open_scene(b,width,data,errors)
     for i,l in enumerate(data['lines'][:2]):
      jpg=frame(pg,data,l['start']+(l['end']-l['start'])*.65,errors)
      (stills/(data['look']+('-b' if i else '')+'.jpg')).write_bytes(jpg)
     print('OK',data['look'],flush=True)
    except Exception as e:bad.append(data['look']+' '+str(e)[:500])
    finally:
     if pg:pg.close()
   if bad:raise RuntimeError('\n'.join(bad))
  else:
   errors=[];pg=open_scene(b,width,data,errors)
   name='film' if width==1080 else 'preview'
   tmp=work/(name+'.part.mp4');out=work/(name+'.mp4')
   cmd=[cfg['ffmpeg'],'-loglevel','error','-y','-f','image2pipe','-framerate',str(data['fps']),'-vcodec','mjpeg','-i','pipe:0','-i',str(work/'voices.wav'),'-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-c:v','libx264','-threads','4','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-c:a','aac','-b:a','160k','-movflags','+faststart',str(tmp)]
   with sp.Popen(cmd,stdin=sp.PIPE) as proc:
    try:
     for n in range(data['frames']):
      proc.stdin.write(frame(pg,data,n/data['fps'],errors))
      if n%120==0:print('Rendering',n,'/',data['frames'],flush=True)
     proc.stdin.close()
     if proc.wait():raise RuntimeError('FFmpeg encoding failed')
    except BaseException:
     proc.kill()
     raise
   tmp.replace(out);print(out)
  b.close()
if __name__=='__main__':
 render(Path(sys.argv[1]),int(sys.argv[2]),Path(sys.argv[3]) if len(sys.argv)>3 else None)
