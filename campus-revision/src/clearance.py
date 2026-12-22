"""Independent distance check of the animated camera and new static mesh surfaces."""
from finish_gate import *
import bpy as b
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import os
os.nice(8)
b.ops.wm.open_mainfile(filepath='/content/corrected.blend',load_ui=False,use_scripts=False)
scene=b.context.scene
anim=scene.camera.animation_data
path=np.empty((9504,3))
for fc in anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves:
    if fc.data_path=='location':
        xy=np.empty(19008,dtype='f')
        fc.keyframe_points.foreach_get('co',xy)
        assert max(abs(xy[::2]-np.arange(1,9505)))<0.001
        path[:,fc.array_index]=xy[1::2]
margin=scene.camera.data.clip_start
dg=b.context.evaluated_depsgraph_get()
groups=[c for c in b.data.collections if c.name.startswith('24 ·')]
assert len(groups)==6
def inspect(group):
    verts=[];tri=[]
    for ob in group.objects:
        if ob.type not in {'MESH','CURVE'} or ob.hide_render:continue
        item=ob.evaluated_get(dg)
        tmp=item.to_mesh()
        count=len(verts)
        verts.extend(item.matrix_world@v.co for v in tmp.vertices)
        tri.extend(tuple(count+n for n in t.vertices) for t in tmp.loop_triangles)
        item.to_mesh_clear()
    assert verts and tri
    tree=BVHTree.FromPolygons(verts,tri,all_triangles=True)
    pts=np.array(verts)
    # Bounding boxes only order the tests. Every excluded point is farther than the current minimum.
    bound=np.linalg.norm(path-np.clip(path,pts.min(axis=0),pts.max(axis=0)),axis=1)
    best=1e6;frame=None
    for i in np.argsort(bound):
        if bound[i]>best+.002:break
        q,normal,face,d=tree.find_nearest(Vector(path[i]))
        if d<best:best,frame=d,int(i)
    maxstep=np.linalg.norm(np.diff(path,axis=0),axis=1).max()
    print(group.name,'triangles',len(tri),'camera minimum',round(best,3),'m at',round(frame/24,2),'s','max step',round(maxstep,3),flush=True)
    # A straight segment can be no closer than the nearer endpoint minus half the segment length.
    assert best>margin+.5*maxstep
for group in groups:inspect(group)
print('CLEARANCE OK',len(path),'camera positions, six collections, clip',margin)
