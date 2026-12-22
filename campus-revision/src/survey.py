from finish_gate import *
import bpy as b, numpy as np
import mathutils as mu
from PIL import Image
assert film.digest('campus.blend')=='3affa3356c7d1174b7979db64c9227566ac1e4f8509b9b98282eb801b5a9f70e'
b.ops.wm.open_mainfile(filepath='/content/campus.blend',load_ui=False,use_scripts=False)
s=b.context.scene
print('paths',b.utils.blend_paths(absolute=True,packed=False),len(b.data.texts))
print('colour',s.view_settings.view_transform,s.view_settings.look,s.cycles.samples,s.cycles.use_denoising)
for ob in s.objects:
    if ob.type!='MESH':continue
    boxes=np.asarray([ob.matrix_world@mu.Vector(p) for p in ob.bound_box])
    a,bmax=boxes.min(0),boxes.max(0)
    if ob.name.startswith(('大学生活动','湖东','北 门','北门','西电','西门','科研楼  ·  台阶','网安北庭','50 米试验场')) or (bmax[0]>390 and a[0]<581 and bmax[1]>-570 and a[1]<-465 and bmax[2]>1 and (bmax-a)[0]>15):
        print(ob.name,ob.data.name,'range',a.round(2),bmax.round(2),'local',np.around(ob.location,2),[m.name for m in ob.data.materials][:15])
print('materials',' '.join(m.name for m in b.data.materials))
logo=Image.open('emblem.png').convert('RGBA')
print('logo',logo.getbbox(),logo.getextrema())
proof=Image.new('RGB',logo.size,'#273547');proof.paste(logo,(0,0),logo);proof.save('logo-look.png')
