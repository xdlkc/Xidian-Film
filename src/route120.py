"""Draw a viewing guide from the Blender camera track and the local site extract."""
import csv, json, sys, subprocess, tempfile
from pathlib import Path
import imageio_ffmpeg
from survey import localways,bounds
root=Path(__file__).resolve().parents[1]
base=root/'tour'
timing=json.loads((base/'timeline.json').read_text())
samples=[3,17,44,60,88,106]
with (base/'path.csv').open() as f:
 path=[[float(p[k]) for k in ('x_m','y_m','z_m','yaw_deg','lens_mm')] for p in csv.DictReader(f)]
layers=[]
for k,(tags,coords) in localways.items():
 if len(coords)<2:continue
 a,b,c,d=bounds(coords)
 if b < -710 or a>640 or d < -560 or c>615:continue
 typ=tags.get('highway')
 if k==159457645:layer=0
 elif k==290863299:layer=6
 elif tags.get('leisure') in ('park','pitch','track') or tags.get('landuse')=='grass':layer=1
 elif typ:layer=2 if typ in ('footway','steps') else 3
 elif k in [159349111,158043094,1434552854,1434552862,1434525996,158043098,291295729,290847631]:layer=5
 elif 'building' in tags:layer=4
 else:continue
 layers.append([layer,coords])
with tempfile.TemporaryDirectory() as tmp:
 directory=Path(tmp)
 (directory/'data.json').write_text(json.dumps(dict(route=path,shapes=[dict(layer=i,points=coords) for i,coords in sorted(layers)],times=samples,fps=timing['fps'])))
 draft='--draft' in sys.argv
 for t in samples:
  if draft:
   frame=min((base/'build'/'previews').glob('*/*.png'),key=lambda p:abs(int(p.stem)-1-t*24))
   args=['-i',frame]
  else:
   args=['-ss',str(t),'-i',root/'output'/'长安光影-南校区两分钟版.mp4']
  subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-nostdin','-loglevel','error',*args,'-frames:v','1',directory/f'{t}.png'],check=True)
 target=base/'build'/'guide-preview.png' if draft else base/'南校区-两分钟路线.png'
 subprocess.run(['swift',root/'src'/'route120.swift',directory,target],check=True)
