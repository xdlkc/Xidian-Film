"""Inspect the standalone Blender scene on a Google-hosted GPU."""
import sys, pathlib, hashlib
from pathlib import Path
sys.path.insert(0,str(next(Path('/content').glob('film-*/scripts'))))
import film
film.require_colab()
import bpy as b
import numpy as np
from mathutils import Vector
p=Path('/content/east.blend')
assert film.digest(p)=='5d5ec33a6d8fde2950aee964ad68f285778f545d1cb5d0fcba779cb6094b4365'
b.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=b.context.scene
print('Missing deps',len(b.utils.blend_paths(absolute=True,packed=False)),'texts',len(b.data.texts),'scenes',len(b.data.scenes))
for o in s.objects:
    if '题词' in o.name or '人民' in o.name or '外街' in o.name:
        print(o.name,o.type,list(o.location),list(o.dimensions),len(o.data.vertices))
        if '外街' in o.name:
            print([m.name for m in o.data.materials])
print('cycles',s.cycles.samples,s.cycles.use_denoising,s.cycles.denoiser,s.cycles.denoising_use_gpu,s.render.resolution_x,s.render.resolution_y,s.camera.data.sensor_width)
film.setup_gpu(b,s)
from bpy_extras.object_utils import world_to_camera_view
for t in (11,19,22,23,24,25,26,27,28):
    s.frame_set(24*t+1)
    print(t,*[np.round(world_to_camera_view(s,s.camera,Vector(x))[:2],3) for x in [(493,-78,2.24),(493,-78,8.62),(501,-78,.25)]])
