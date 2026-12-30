"""Workshop adapter for the supplied crime cartoon Canvas engine, at its native 30 fps."""
import base64,json,sys,subprocess as sp
from pathlib import Path
from setup import CONFIG,HERE,read,run

def cue_sheet(data):
    # One continuous shot per cue by default. Do not shorten the actor's pauses.
    lines=data['lines']
    return dict(DUR=data['duration'],CUES=[
        dict(s=row['start'] if i else 0, e=lines[i+1]['start'] if i+1<len(lines) else data['duration'],
             start=row['start'],end=row['end'],voice=row['voice'],parts=row.get('parts',[]))
        for i,row in enumerate(lines)],
        SUBS=[[r['start'],r['end'],r.get('caption',r['text'])] for r in lines])

def measure(work,build):
    import numpy as np, soundfile as sf
    samples,sr=sf.read(work/'voices.wav',dtype='float32')
    if sr!=48000 or samples.ndim!=1 or len(samples)%1600:
        raise ValueError('Use the mono 48 kHz Workshop audio at 30 fps')
    rms=np.sqrt(np.mean(samples.reshape(-1,1600)**2,axis=1))
    level=np.round(rms/max(float(rms.max()),1e-6),3)
    (build/'env.json').write_text(json.dumps(level.tolist()),encoding='utf8')

def capture(project,build,width):
    from playwright.sync_api import sync_playwright
    cfg=read(CONFIG)
    engine=project/'engine'
    data=read(build/'cues.json')
    data['ENV']=read(build/'env.json')
    if len(data['ENV'])!=round(data['DUR']*30):raise ValueError('Stale audio. Run speak again.')
    font_css=''
    for name,weight in [('Kanit','Bold'),('Kanit','SemiBold'),('Prompt','Regular'),
                        ('Prompt','Medium'),('Prompt','SemiBold'),('Prompt','Bold'),('Itim','Regular'),('Cinzel','')]:
        file=engine/'fonts'/(name+('-'+weight if weight else '')+'.ttf')
        w={'':400,'Regular':400,'Medium':500,'SemiBold':600,'Bold':700}[weight]
        font_css+=f'@font-face{{font-family:{name};src:url("{file.as_uri()}");font-weight:{w}}}\n'
    html=build/'stage.html'
    html.write_text('<!doctype html><meta charset=utf-8><style>'+font_css+
                    '</style><canvas id=cv width=1920 height=1080></canvas>',encoding='utf8')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=cfg['browser'],headless=True)
        pg=browser.new_page(service_workers='block')
        pg.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','blob:','data:')) else r.abort())
        errors=[]
        pg.on('pageerror',lambda error:errors.append(str(error)))
        pg.goto(html.as_uri())
        pg.evaluate('v=>{Object.assign(window,v)}',data)
        for f in [engine/'lib.js',engine/'sets.js',engine/'ui.js',project/'episode.js',engine/'main.js']:
            pg.add_script_tag(path=str(f))
            if errors:raise ValueError(f.name+': '+str(errors))
        pg.evaluate('window.ready')
        pg.evaluate("""({beats,duration,subs})=>{
          if(!window.SHOTS?.length || !window.TITLE?.th) throw Error("Author TITLE and SHOTS in episode.js");
          if(duration!==DUR || JSON.stringify(SUBS)!==JSON.stringify(subs))
            throw Error("Keep the Workshop DUR and SUBS");
          let end=0;
          for(const shot of SHOTS) {
            if(!Number.isFinite(shot.s)||!Number.isFinite(shot.e)||!(shot.e>shot.s)||
               Math.abs(shot.s-end)>.001||shot.cam?.length!==4||typeof shot.draw!=='function')
               throw Error("Check camera, draw and shot boundaries at "+end);
            end=shot.e;
          }
          if(Math.abs(end-DUR)>.001) throw Error("Shots must cover the entire voice timeline");
          if(SHOTS.length<beats) throw Error("Stage at least one shot per cue");
        }""",dict(beats=len(data['CUES']),duration=data['DUR'],subs=data['SUBS']))
        # Keep the 16:9 scene intact in a portrait frame, including the original in-scene subtitles.
        art=pg.evaluate("""opts=>{
          const c=document.createElement('canvas');c.width=1080;c.height=1920;
          const ctx=c.getContext('2d');ctx.fillStyle='#08080c';ctx.fillRect(0,0,1080,1920);
          ctx.clearRect(0,656,1080,608);ctx.textAlign='center';
          ctx.font='700 86px Kanit';ctx.fillStyle='#fff5e7';
          ctx.fillText(opts.top||TITLE.th,540,482,962);
          ctx.fillStyle='#c72c37';ctx.fillRect(406,540,268,7);
          ctx.font='600 62px Prompt';ctx.fillStyle='#f4eee3';
          ctx.fillText(opts.bottom||'ดูยาว ๆ จบตอน',540,1460,944);
          return c.toDataURL('image/png').split(',')[1];
        }""",read(project/'project.json') if (project/'project.json').exists() else {})
        (build/'bars.png').write_bytes(base64.b64decode(art))
        cmd=[cfg['ffmpeg'],'-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-',
             '-vf',f'scale={width}:{width*9//16}','-pix_fmt','yuv420p','-c:v','libx264','-threads','3',
             '-preset','veryfast','-crf','16',str(build/'visual.mp4')]
        with sp.Popen(cmd,stdin=sp.PIPE) as encoder:
            try:
                for f in range(len(data['ENV'])):
                    frame=pg.evaluate("i=>renderFrame(i).split(',')[1]",f)
                    if errors:raise RuntimeError(str(errors))
                    encoder.stdin.write(base64.b64decode(frame))
            finally:
                encoder.stdin.close()
        if encoder.returncode:raise RuntimeError('FFmpeg failed while rendering M7')
        browser.close()

def render_crime(root,project,data,work,build,width,cfg,preview):
    if data['fps']!=30:raise ValueError('Use 30 fps for M7 imagery')
    episode=project/'episode.js'
    if not episode.is_file() or episode.read_bytes()==(root/'example/room404/episode.js').read_bytes():
        raise ValueError('Author native/crime/episode.js for this story first')
    (build/'cues.json').write_text(json.dumps(cue_sheet(data),ensure_ascii=False),encoding='utf8')
    run([cfg['voice_python'],'-B','-X','utf8',HERE/'crime_native.py','measure',work,build])
    run([cfg['visual_python'],'-B','-X','utf8',HERE/'crime_native.py','capture',project,build,'640' if preview else '1920'])
    audio=work/'voices.wav'
    def ff(*args):run([cfg['ffmpeg'],'-v','error','-y',*args])
    if (project/'sound.json').is_file():
        sound=read(project/'sound.json')
        sound['dur']=data['duration']
        (build/'sound.json').write_text(json.dumps(sound),encoding='utf8')
        run([cfg['voice_python'],'-B','-X','utf8',root/'tools/effects.py',build])
        ff('-i',audio,'-i',build/'build/sfx.wav','-i',build/'build/amb.wav','-filter_complex',
           "amix=inputs=3:weights='1 0.35 0.55':normalize=0:duration=first,alimiter=limit=0.91:level=false:latency=true",
           '-c:a','pcm_s24le',build/'mix.wav')
        audio=build/'mix.wav'
    stem='preview' if preview else 'film'
    wide=work/(stem+'-16x9.mp4')
    target=work/(stem+'.mp4')
    tail=['-c:a','aac','-b:a','192k','-movflags','+faststart']
    ff('-i',build/'visual.mp4','-i',audio,'-c:v','copy',*tail,build/'wide.mp4')
    h=width*16//9
    ff('-i',build/'visual.mp4','-i',build/'bars.png','-i',audio,'-filter_complex',
       f'[0:v]scale=1080:608,pad=1080:1920:0:656,setsar=1[img];[img][1:v]overlay=0:0,scale={width}:{h},setsar=1[v]',
       '-map','[v]','-map','2:a','-pix_fmt','yuv420p','-threads','3','-c:v','libx264','-crf','18',*tail,build/'portrait.mp4')
    (build/'wide.mp4').replace(wide)
    (build/'portrait.mp4').replace(target)
    print(wide)
    return target

if __name__=='__main__':
    if sys.argv[1]=='measure':measure(Path(sys.argv[2]),Path(sys.argv[3]))
    else:capture(Path(sys.argv[2]),Path(sys.argv[3]),int(sys.argv[4]))
