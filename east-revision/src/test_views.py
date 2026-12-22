"""Review the actual camera move on the hosted GPU without changing the scene."""
import sys,time
from pathlib import Path as P
sys.path.insert(0,str(next(P('/content').glob('film-*/scripts'))))
import film
film.require_colab()
import bpy as b
b.ops.wm.open_mainfile(filepath='/content/corrected.blend',load_ui=False,use_scripts=False)
s=b.context.scene
film.setup_gpu(b,s)
p=P('proof');p.mkdir(exist_ok=True)
r=s.render
r.engine='CYCLES';r.resolution_percentage=100
r.resolution_x=1280;r.resolution_y=544
s.cycles.samples=5;r.use_persistent_data=True
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
for f in [577,529,625,649,661,673,685,697,721,265,1,121,385,457]:
    t=time.time(); s.frame_set(f)
    r.filepath=str((p/f'v{f}.png').resolve())
    b.ops.render.render(write_still=True,scene=s.name)
    print('FRAME',f,round(time.time()-t,3),flush=True)
print('TESTS COMPLETE')
