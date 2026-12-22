"""Cloud-only camera path and visibility check. Use the final mesh, including its depth."""
from pathlib import Path as P
import sys
sys.path.insert(0,str(next(P('/content').glob('film-*/scripts'))))
import film
film.require_colab()
import bpy as b,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
b.ops.wm.open_mainfile(filepath='/content/corrected.blend',load_ui=False,use_scripts=False)
s=b.context.scene
dep=b.context.evaluated_depsgraph_get()
cam=s.camera
obs=next(c for c in b.data.collections if c.name.startswith('19B')).objects
bvh={}
pts=[]
for ob in obs:
    ob=ob.evaluated_get(dep)
    mesh=ob.to_mesh()
    xyz=[ob.matrix_world@v.co for v in mesh.vertices]
    if not xyz:raise ValueError(ob.name)
    bvh[ob.name]=BVHTree.FromPolygons(xyz,[list(f.vertices) for f in mesh.polygons])
    pts.extend(xyz[::max(1,len(xyz)//75)])
    ob.to_mesh_clear()
def curves(o):
    a=o.animation_data
    return a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves
def read(o,p,sz):
    arr=np.zeros((9504,sz))
    for fc in curves(o):
        if fc.data_path!=p:continue
        v=np.empty(9504*2,dtype=np.float32);fc.keyframe_points.foreach_get('co',v)
        assert np.max(abs(v[0::2]-np.arange(1,9505)))<.001
        arr[:,fc.array_index]=v[1::2]
    return arr
pos=read(cam,'location',3)
rot=read(cam,'rotation_euler',3)
lens=read(cam.data,'lens',1).ravel()
print('Near clip',cam.data.clip_start)
from scipy.spatial.transform import Rotation
ori=Rotation.from_euler('xyz',rot).as_matrix()
near=np.flatnonzero(np.linalg.norm(pos-np.array([490,-78,5]),axis=1)<60)
for name,tree in bvh.items():
    minimum=min((tree.find_nearest(Vector(pos[f]*(1-v)+pos[f+1]*v))[-1],f+1+v) for f in near for v in (0,.25,.5,.75))
    print('Minimum distance',name,round(minimum[0],3),'m at frame',minimum[1])
    assert minimum[0]>1.15
ps=np.asarray(pts)
def visible(i):
    q=(ps-pos[i])@ori[i]
    ok=(q[:,2]<0)&(abs(q[:,0]*lens[i])<=-18*q[:,2])&(abs(q[:,1]*lens[i])<=-7.65*q[:,2])
    return ps[ok]
frames=[i for i in range(9504) if len(visible(i))]
print('In frustum, contiguous ranges',[(int(v[0]+1),int(v[-1]+1)) for v in np.split(frames,np.where(np.diff(frames)>1)[0]+1) if len(v)],flush=True)
import json
selected={}
subset={}
camera_points=np.array([(x,y,z) for x in (490.8,492.,493.06) for y in (-79.6,-78.,-76.5) for z in (2.5,4.2,6,7.55)]+[(492,-78,8.4)])
def project(ps,i):
    q=(ps-pos[i])@ori[i]
    return np.array([960-q[:,0]*lens[i]*1920/36/q[:,2],408+q[:,1]*lens[i]*1920/36/q[:,2]]).T
# A single static occluder BVH. Omitting small / moving foreground objects
# can add an extra frame to inspect but never lets them hide a later sighting.
vertices=[];polys=[]
for ob in s.objects:
    if ob.type!='MESH' or ob.name in bvh or ob.animation_data or ob.parent or ob.constraints:continue
    if max(ob.dimensions)<12 or ob.data.users>3 or ob.data.name.startswith('树冠') or ob.name.startswith(('树','庭树','行人')):continue
    if max((ob.matrix_world@Vector(c)).x for c in ob.bound_box)<180:continue
    mw=ob.matrix_world;mesh=ob.data
    offset=len(vertices)
    vertices.extend([mw@v.co for v in mesh.vertices])
    polys.extend([tuple(k+offset for k in t.vertices) for t in mesh.loop_triangles])
print('Static coverage triangles',len(polys),flush=True)
tree=BVHTree.FromPolygons(vertices,polys,all_triangles=True)
del vertices,polys
# Include the original horizontal block and the footprint of its shadow.
former=np.asarray([(x,y,z) for x in [490.7,493.3,486] for y in np.linspace(-84.4,-71.6,11) for z in [.5,2.99]])
def test(i,sample):
    q=(sample-pos[i])@ori[i]
    good=(q[:,2]<0)&(abs(q[:,0]*lens[i])<=-18*q[:,2])&(abs(q[:,1]*lens[i])<=-7.65*q[:,2])
    pts=sample[good]
    if not len(pts):return False
    eye=Vector(pos[i])
    for p in pts:
        d=Vector(p)-eye
        if tree.ray_cast(eye,d.normalized(),d.length-.06)[0] is None: return True
    return False
for i in (i for i in frames if i>=750):
    bits=(test(i,camera_points),test(i,former),test(i,ps[::3]))
    if any(bits):
        coords=project(ps,i)
        lo,hi=np.floor(coords.min(axis=0)-22).astype(int),np.ceil(coords.max(axis=0)+22).astype(int)
        selected[i+1]=[lo.tolist(),hi.tolist(),bits,round(float(np.ptp(project(camera_points,i)[:,1])),2)]
        if bits[0] or bits[1]:subset[i+1]=selected[i+1][-1]
print('Visible in',len(selected),'from a distance. Stone:',len(subset),'max height',max(subset.values(),default=0))
for table in (selected,subset):
    if table:print('Ranges',[(int(v[0]),int(v[-1])) for v in np.split(list(table),np.where(np.diff(list(table))>1)[0]+1) if len(v)])
P('distant.json').write_text(json.dumps(selected,ensure_ascii=False))
print('done')
