"""Read-only checks on the file as delivered, independent of the builder."""
import bpy, json, tempfile, shutil, math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
doc=json.loads((root/'timeline.json').read_text())
with tempfile.TemporaryDirectory() as location:
 target=Path(location)/'film.blend'
 shutil.copyfile(root/'output'/'长安光影-可编辑.blend',target)
 bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False,use_scripts=False)
 scene=bpy.context.scene
 missing=[p for p in bpy.utils.blend_paths(absolute=True,packed=False) if p]
 print('External assets',missing)
 assert not missing
 print('Objects',len(scene.objects),'meshes',len(bpy.data.meshes),'materials',len(bpy.data.materials))
 assert scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1
 assert len(scene.timeline_markers)==len(doc['shots'])
 print('Frames and camera positions')
 for item in doc['shots']:
  p=item['first'];q=p+item['frames']-1
  positions=[]
  for f in (p,(p+q)//2,q):
   scene.frame_set(f)
   cam=scene.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
   assert cam.data.name==item['id'],(f,cam.name)
   assert all(math.isfinite(num) for v in cam.matrix_world for num in v)
   positions.append(cam.matrix_world.translation.copy())
  assert (positions[-1]-positions[0]).length>1
  print(item['id'],p,q,','.join(str(tuple(round(v,2) for v in xyz)) for xyz in positions))
 assert q==scene.frame_end==792
 obj=bpy.data.objects['主馆  ·  双曲金属幕墙']
 pts=[obj.matrix_world@v.co for v in obj.data.vertices]
 print('Bowl origin',tuple(obj.location[:]),'max. radius',round(max(math.hypot(v.x-obj.location.x,v.y-obj.location.y) for v in pts),2))
 print('Bowl max z including skylights',round(max(v.z for v in pts),2))
 print('Roof fascia elevations',sorted({round(v.z,2) for v in pts if math.hypot(v.x-obj.location.x,v.y-obj.location.y)>55}))
 print('Library top including skylight ribs',round(max((o.matrix_world@v.co).z for o in bpy.data.collections['02  图书馆  |  Library'].objects for v in o.data.vertices),2))
 print('OK')
