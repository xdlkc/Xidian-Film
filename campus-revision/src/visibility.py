from finish_gate import film,P,sys,json
import bpy as b, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial.transform import Rotation
os.nice(12)
b.ops.wm.open_mainfile(filepath='/content/corrected.blend',load_ui=False,use_scripts=False)
s=b.context.scene
cam=s.camera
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
def corners(x0,y0,z0,x1,y1,z1,nx=6,ny=6,nz=3):
    return [(x,y,z) for x in np.linspace(x0,x1,nx) for y in np.linspace(y0,y1,ny) for z in np.linspace(z0,z1,nz)]
probes={}
probes['west']=corners(-723.8,97.8,1,-723.6,103,10.9,2,4,5)+corners(-721,75,1,-720,98,2,1,9,2)
probes['north']=corners(-18,462,.2,12,480,3,8,4,2)
probes['activity']=corners(-635,-115,1,-579,-55,23.6,7,8,4)
probes['research']=corners(163.8,-214.5,.32,185.2,-211.7,7.4)
probes['swim']=corners(420,-539,.4,542,-485,19.9,9,5,3)
probes['fast']=[(-323+r*np.cos(theta),-233.5+r*np.sin(theta),h) for i in range(6) for r,h,theta in [(31.5,h,i*np.pi/3+.21) for h in (9,16,23,28)]+[(25,h,i*np.pi/3+.07) for h in (7,13,16.3)]]
probes['fast']+=[(-323+r*np.cos(t),-233.5+r*np.sin(t),.63+5.27*(r/25)**2) for t in np.arange(0,6.28,.22) for r in (0,12,25)]
probes['fast']+=[(-323.,-233.5,15.4)]
# Collect the static scenery and key buildings around all six sites.
# Conservative query. Trees do not hide landmarks from the test.
verts=[];tri=[]
for ob in s.objects:
    if ob.type!='MESH' or ob.animation_data or ob.parent or ob.constraints:continue
    if any(c.name.startswith('24 ·') for c in ob.users_collection):continue
    if max(ob.dimensions)<10 or ob.data.users>3 or ob.data.name.startswith('树冠'):continue
    if ob.name.startswith(('西门','北门','行人','环城薄雾','风中旗帜','科研楼  ·  台阶')):continue
    if max((ob.matrix_world@Vector(c)).z for c in ob.bound_box)<2.:continue
    mesh=ob.data;mw=ob.matrix_world
    nv=len(verts)
    verts.extend([mw@v.co for v in mesh.vertices])
    tri.extend([tuple(k+nv for k in t.vertices) for t in mesh.loop_triangles])
print('Static triangles',len(tri),flush=True)
tree=BVHTree.FromPolygons(verts,tri,all_triangles=True)
del verts,tri
def summary(table):
    if not table:return []
    zz=list(table)
    return [(int(x[0]),int(x[-1]),int(max(table[j][2] for j in x))) for x in np.split(zz,np.where(np.diff(zz)>2)[0]+1) if len(x)]
sight={}
for name,samples in probes.items():
    ps=np.asarray(samples)
    tab={}
    for i in range(9504):
        q=(ps-pos[i])@ori[i]
        mask=(q[:,2]<-.3)&(abs(q[:,0]*lens[i])<=-18*q[:,2])&(abs(q[:,1]*lens[i])<=-7.65*q[:,2])
        if not mask.any():continue
        eye=Vector(pos[i])
        vis=False
        for v in ps[mask]:
            d=Vector(v)-eye
            if tree.ray_cast(eye,d.normalized(),d.length-.2)[0] is None:vis=True;break
        if not vis:continue
        ss=q[mask]
        coords=np.stack((960-ss[:,0]*lens[i]*1920/36/ss[:,2],408+ss[:,1]*lens[i]*1920/36/ss[:,2]),axis=1)
        a=coords.min(0).astype(int);z=coords.max(0).astype(int)
        tab[i]=[a.tolist(),z.tolist(),int(max(z-a))]
    print(name,len(tab),summary(tab),flush=True)
    sight[name]=tab
P('projected.json').write_text(json.dumps(sight))
print('Inspection complete')
