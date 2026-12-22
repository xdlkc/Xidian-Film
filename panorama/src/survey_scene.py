from pathlib import Path
import bpy as b
from mathutils import Vector
import numpy as np
b.ops.wm.open_mainfile(filepath=str(Path('tour/build/setting.blend').resolve()),load_ui=False,use_scripts=False)
print(' '.join(m.name for m in b.data.materials))
print([(c.name,len(c.objects)) for c in b.data.collections])
seen=set()
for o in b.context.scene.objects:
 if o.type!='MESH' or o.data.name in seen:continue
 seen.add(o.data.name)
 v=np.array([tuple(o.matrix_world@Vector(p)) for p in o.bound_box])
 if v.shape[0] and v[:,2].max()>2.3 and (max(np.ptp(v[:,:2],axis=0))>11 or '树冠' in o.data.name):
  print(o.name,o.data.name[:6],*[round(u) for u in [*v.min(0)[:2],*v.max(0)]])
