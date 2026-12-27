"""Use the native paper-cut exporter. Resolve the installed browser, fonts and encoder locally."""
import os,re,sys,shutil,subprocess,runpy
from pathlib import Path
from setup import CONFIG,ROOT,read
project=Path(sys.argv[1]);out=sys.argv[2];width=int(sys.argv[3]);fps=sys.argv[4]
cfg=read(CONFIG)
sys.path.insert(0,str(project/'scripts'))
import common
common.find_chrome=lambda:cfg['browser']
original=common.build_preview
def preview(story):
 html=original(story)
 title=html.read_text('utf8')
 title=re.sub(r'<link\b[^>]*https?://[^>]*>','',title)
 shutil.copyfile(ROOT/'assets/stage/thai.ttf',story/'thai.ttf')
 css="<style>@font-face{font-family:Thai;src:url(thai.ttf)}.caption,.caption *,svg text{font-family:Thai,sans-serif!important}</style>"
 html.write_text(title.replace('</head>',css+'</head>'),encoding='utf8')
 return html
common.build_preview=preview
run=subprocess.run
def local(command,*a,**kw):
 if isinstance(command,list) and command[0]=='ffmpeg':command[0]=cfg['ffmpeg']
 return run(command,*a,**kw)
subprocess.run=local
script=project/'scripts/render.py'
sys.argv=[str(script),str(project/'episode'),'--no-audio','--scale',str(width/1080),'--fps',fps,'--out',out]
runpy.run_path(str(script),run_name='__main__')
