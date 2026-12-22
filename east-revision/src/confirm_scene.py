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
    return data
a=snapshot('east.blend')
z=snapshot('corrected.blend')
assert a==z
print('All 9504 camera keys, focal lengths, sunlight animation and 66 chapter markers match.')
print('Self-contained corrected scene, no external paths.')
P('camera.json').write_text(json.dumps(z,indent=2,ensure_ascii=False))
