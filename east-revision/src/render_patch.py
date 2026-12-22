"""Render only the East Gate interval. Launch from /content in the hosted GPU."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(next(Path('/content').glob('film-*/scripts'))))
import film
film.require_colab()
base=Path('/content')
cfg=film.read_timeline(base/'timeline.json')
cfg.pop('music')
proof='trial' in sys.argv
cut=dict(id='overflight' if proof else 'east-fixed',title='东门题词碑',first=614 if proof else 1,frames=60 if proof else 750,blend='corrected.blend')
cfg['shots']=[cut]
if proof:cfg.update(width=960,height=408,samples=3)
src=base/cut['blend']
assert film.digest(src)=='3affa3356c7d1174b7979db64c9227566ac1e4f8509b9b98282eb801b5a9f70e'
path=film.render(base,cfg,cut)
print('Finished',path,film.digest(path))
name=base/('test-motion.mp4' if proof else 'revised-raw.mp4')
if name.exists(): assert name.samefile(path)
else:name.hardlink_to(path)
if proof:
    film.ff('-y','-i',name,'-vf','scale=400:170,select=not(mod(n\\,5)),tile=3x4','-frames:v',1,'-q:v',2,'overflight.jpg')
