"""Read both packed Blender files and compare camera and sun keys independently."""
from finish_gate import film
import bpy as b
import numpy as np,hashlib,json
from pathlib import Path as P
def kframes(ob):
    anim=ob.animation_data
    if anim is None or anim.action is None:return {}
    data={}
    for fc in anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves:
        n=len(fc.keyframe_points)
        points=np.empty(2*n,dtype=np.float32)
        fc.keyframe_points.foreach_get('co',points)
        data[f'{fc.data_path}.{fc.array_index}']=[n,hashlib.sha256(points).hexdigest()]
    return data
def snapshot(path):
    b.ops.wm.open_mainfile(filepath=str(P(path).absolute()),load_ui=False,use_scripts=False)
    s=b.context.scene
    assert (s.frame_start,s.frame_end)==(1,9504)
    assert not b.utils.blend_paths(absolute=True,packed=False)
    sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
    obj=s.camera
    data=dict(camera=kframes(obj),lens=kframes(obj.data),sun=kframes(sun),energy=kframes(sun.data),
        markers=[(m.name,m.frame) for m in s.timeline_markers])
    assert len(data['markers'])==66
    assert all(data['camera'][f'{k}.{i}'][0]==9504 for k in ['location','rotation_euler'] for i in range(3))
    assert data['lens']['lens.0'][0]==9504
    if path=='corrected.blend':
        obj=next(c for c in b.data.collections if c.name.startswith('19B')).objects
        assert len(obj)==8 and sum(o.type=='CURVE' for o in obj)==3
        assert '全心全意为人民服务' not in s.objects
        print([o.name for o in obj])
        assert len([c.name for c in b.data.collections if c.name.startswith('24 ·')])==6
        print([c.name for c in b.data.collections if c.name.startswith('24 ·')])
        assert len([o for o in s.objects if o.name.startswith("白色塔柱")])==6
        assert len([o for o in s.objects if o.name.startswith("银色半球")])==1
    values=[]
    for owner in [s.camera,s.camera.data]:
        anim=owner.animation_data
        for fc in anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves:
            if fc.data_path in ('rotation_euler','lens'):
                values.append([p.co.y for p in fc.keyframe_points])
    return data,np.asarray(values).T
a,old=snapshot('campus.blend')
z,new=snapshot('corrected.blend')
for k in ['sun','energy','markers']:assert a[k]==z[k]
for i in range(3):assert a['camera']['location.'+str(i)]==z['camera']['location.'+str(i)]
mask=np.zeros(9504,dtype=bool)
for first,last in [(4032,4656),(5336,6024),(8150,8510),(8660,9076)]:mask[first:last]=True
assert not np.any(new[~mask]-old[~mask])
delta=new-old
print('Lens and rotation change:',np.abs(delta).max(0))
print('Peak added angular change per frame (deg) and lens change per frame (mm)',np.abs(np.diff(delta,axis=0)).max(0)*[180/np.pi]*np.array([1,1,1,np.pi/180]))
print('All 9504 position keys, sun and 66 chapter markers match. Changes in camera angles and lens confined to the chosen intervals.')
print('Self-contained corrected scene, no external paths.')
P('camera.json').write_text(json.dumps(z,indent=2,ensure_ascii=False))
