"""Capture the episode authored against the director's brief. The director has no renderer of its own."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from setup import read,CONFIG
import sys
root=Path(sys.argv[1]);output=Path(sys.argv[2]);width,n,fps=map(int,sys.argv[3:6])
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=read(CONFIG)['browser'],headless=True)
 pg=b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=width/1080,service_workers='block')
 errors=[]
 pg.on('pageerror',lambda error:errors.append(str(error)))
 pg.route('**/*',lambda route:route.continue_() if route.request.url.startswith(('file:','data:','blob:')) else route.abort())
 pg.goto((root/'index.html').as_uri())
 pg.evaluate('document.fonts.ready.then(()=>true)')
 for i in range(n):
  pg.evaluate('t=>window.renderAt(t)',i/fps)
  if errors:raise RuntimeError(str(errors))
  pg.screenshot(path=output/('%06d.jpg'%i),type='jpeg',quality=95)
 b.close()
