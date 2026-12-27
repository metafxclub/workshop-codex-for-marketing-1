"""Keep the original renderer available without writing to a system installation."""
import json,os,sys,platform,tempfile,shutil,zipfile,urllib.request
from pathlib import Path
from setup import HOME,digest
from town_native import blender
from sources import source
BUNDLE='blender-5.2.6-windows-x64'
SHA='005457c5228eb777adadc3587a8d8eef864cac730b92001f6cffd1918c1f033e'
def provision(check=False):
 engine=source('town')
 try:path=blender(engine)
 except ValueError:
  if check or os.name!='nt' or platform.machine().lower() not in ('amd64','x86_64'):raise
  base=HOME/'tools';base.mkdir(parents=True,exist_ok=True)
  if (base/BUNDLE).exists():raise ValueError('Existing Blender folder needs attention. Set WORKSHOP_BLENDER.')
  print('Installing a portable copy of Blender for Town',flush=True)
  with tempfile.TemporaryDirectory(dir=base) as tmp:
   z=Path(tmp)/(BUNDLE+'.zip')
   with urllib.request.urlopen('https://download.blender.org/release/Blender5.2/'+z.name,timeout=150) as f,z.open('wb') as out:
    shutil.copyfileobj(f,out)
   if digest(z)!=SHA:raise ValueError('Blender download checksum failed')
   with zipfile.ZipFile(z) as file:file.extractall(tmp)
   (Path(tmp)/BUNDLE).rename(base/BUNDLE)
  path=blender(engine)
 if not check:(HOME/'blender.json').write_text(json.dumps({'path':str(path)}),encoding='utf8')
 print('Town renderer:',path)
if __name__=='__main__':provision('--check' in sys.argv)
