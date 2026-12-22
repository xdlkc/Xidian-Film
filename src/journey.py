"""One camera, exposed in consecutive six-second ranges. Coordinates in metres."""
from pathlib import Path
from math import radians, pi, sin, cos
import json
import numpy as np
from scipy.interpolate import CubicSpline
import bpy as b
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
dest=root/'long'
dest.mkdir(exist_ok=True)
fps=24
chapters=[
 ('esplanade','主轴 · 初晴'),('ascent','礼仪广场 · 升旗台'),('dial','钟楼 · 掠过'),
 ('passage','钟楼至图书馆'),('east','图书馆 · 东立面'),('round','图书馆 · 圆厅'),
 ('lift','图书馆 · 南侧'),('south','回望教学区'),('across','穿越林梢'),
 ('approach','远望谷 · 主馆与训练馆'),('invengo','远望谷 · 入口'),
 ('curve','远望谷 · 铜色幕墙'),('dusk','长安 · 夕照')]
N=fps*6*len(chapters)
# seconds, x, y, altitude, unwrapped azimuth, elevation, focal length
waypoints=np.array([
 [0,-4,247,32,-90,-2.65,28.5],
 [5,-4,177,24,-90,-1.1,28],
 [9,-3.5,120,25,-91,1,26],
 [12,-1,82,31,-97,3.8,25],
 [15,3,47,40,-111,2,26],
 [17,7.5,24,47,-124,-5.5,26],
 [19,10,-4,55,-135,-12.5,26],
 [22,7,-49,60,-150,-17,27.5],
 [25,-13,-86,43,-166,-14,29.5],
 [28,-37,-113,22,-182,-4.7,30],
 [31,-49,-135,11,-197,2.8,28],
 [34,-54.5,-162,13,-214,0,28],
 [37,-49,-203,35,-231,-10,28.5],
 [40,-25,-251,67,-251,-13.5,29],
 [43,22,-290,88,-275,-13,29],
 [46,84,-327,105,-299,-16,30],
 [49,156,-373,113,-325,-19,31],
 [52,235,-422,99,-342,-17,33],
 [55,304,-447,73,-335,-16,33],
 [58,355,-440,44,-328,-11.5,32],
 [61,389,-425,23,-322,-4.4,32],
 [64,405,-407,15,-324,3.7,35],
 [67,402,-388,16,-346,3.1,39],
 [69,393,-380,22,-356,-5,37],
 [72,363,-376,38,-355,-11,32],
 [75,319,-389,46,-349,-9.4,29],
 [78,276,-409,51,-345,-7,28.5]
],float)
times=np.arange(N)/fps
route=CubicSpline(waypoints[:,0],waypoints[:,1:],bc_type='natural')
poses=route(times)
v=route(times,1)
print('max velocities, metres and degrees per second',np.max(np.abs(v),0))
print('distance',np.linalg.norm(np.diff(poses[:,:3],axis=0),axis=1).sum())
print('limits',poses.min(0),poses.max(0))
np.savetxt(dest/'path.csv',np.c_[times,poses],delimiter=',',header='seconds,x_m,y_m,z_m,yaw_deg,pitch_deg,lens_mm',fmt='%.6f',comments='')
b.ops.wm.open_mainfile(filepath=str(root/'output'/'长安光影-可编辑.blend'),load_ui=False,use_scripts=False)
s=b.context.scene
s.timeline_markers.clear()
for o in list(s.objects):
 if o.type=='CAMERA':b.data.objects.remove(o,do_unlink=True)
for c in list(b.data.cameras):
 if not c.users:b.data.cameras.remove(c)
optics=b.data.cameras.new('镜头 · 变焦')
optics.clip_start=.28;optics.clip_end=6800
cam=b.data.objects.new('长安光影 · 连续航线',optics)
b.data.collections['00  镜头  |  Cameras'].objects.link(cam)
s.camera=cam
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.44
s.frame_start=1;s.frame_end=N
def curves(owner):
 anim=owner.animation_data
 return anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
def linear(owner):
 for fc in curves(owner):
  for key in fc.keyframe_points:key.interpolation='LINEAR'
def key(obj,prop,frame,value):
 setattr(obj,prop,value);obj.keyframe_insert(prop,frame=frame)
# Bake the C2 camera and solar tracks. All rotations remain unwrapped.
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
sun.animation_data_clear();sun.data.animation_data_clear()
sky=s.world.node_tree
tint=sky.path_resolve(curves(sky)[0].data_path.rsplit('.default_value',1)[0])
sky.animation_data_clear()
day=np.array([[0,31,21,5.75,.745,.5,0],[12,23,23,5.68,.77,.54,0],[24,-8,29,5.86,.81,.63,0],
 [31,-26,32,6,.83,.66,0],[42,-57,35,5.86,.845,.69,0],[54,-102,29,5.71,.825,.655,0],
 [63,-122,24,5.76,.797,.57,.08],[69,-135,19,6.0,.735,.49,.34],[78,-151,12,6.88,.595,.32,1]])
sol=CubicSpline(day[:,0],day[:,1:],bc_type='natural')(times)
for f,((x,y,z,yaw,pitch,lens),(az,el,power,g,blue,k)) in enumerate(zip(poses,sol),1):
 key(cam,'location',f,(x,y,z))
 key(cam,'rotation_euler',f,(pi/2+radians(pitch),0,radians(yaw-90)))
 key(optics,'lens',f,lens)
 key(sun,'rotation_euler',f,(pi/2-radians(el),0,radians(az+90)))
 key(sun.data,'color',f,(1,g,blue));key(sun.data,'energy',f,power)
 key(tint,'default_value',f,max(0,k) if f>54*fps else 0)
for obj in (cam,optics,sun,sun.data,sky):linear(obj)
for obj in s.objects:
 if obj.name.startswith('秒针'):
  for fc in curves(obj):fc.extrapolation='LINEAR'
 if obj.name.startswith('风中旗帜'):
  sk=obj.data.shape_keys
  sk.animation_data_clear()
  for i,k in enumerate(list(sk.key_blocks)[1:]):
   for f in range(1+(i-8)*4,N+34,32):
    for step,val in [(-4,0),(0,1),(4,0)]:key(k,'value',f+step,val)
  linear(sk)
# Re-time each pedestrian for the moment the new path passes their plaza.
for ob in b.data.collections['10  行人  |  Scale'].objects:
 fc=curves(ob)[0]
 start,end=[k.co[0] for k in fc.keyframe_points]
 t,a={70:(8,6),410:(30.8,5.4),552:(60.3,6.2)}[int(start)]
 origin=Vector([c.evaluate((start+end)/2) for c in curves(ob)])
 phase=round(t*fps-(start+end)/2)
 ob.animation_data_clear()
 for direction in [-1,1]:
  stride=direction*1.245*ob.scale.x*a
  ang=ob.rotation_euler.z
  key(ob,'location',round((t+direction*a)*fps)+1,origin+Vector((stride*cos(ang),stride*sin(ang),0)))
 linear(ob)
 sk=ob.data.shape_keys
 old=curves(sk)[0]
 shift=round(max(old.keyframe_points,key=lambda k:k.co[1]).co[0]+phase)%24
 sk.animation_data_clear()
 for i,k in enumerate(list(sk.key_blocks)[1:]):
  for f in range((int((t-a)*fps)//24-2)*24+shift+3*i,int((t+a)*fps)+48,24):
   for step,val in [(-3,0),(0,1),(3,0)]:key(k,'value',f+step,val)
 linear(sk)
shots=[]
name='长安光影-连续漫游版.blend'
for i,(id,title) in enumerate(chapters):
 first=1+6*i*fps
 s.timeline_markers.new(title,frame=first)
 shots.append(dict(id=id,title=title,blend=name,first=first,frames=6*fps))
doc={'title':'长安光影  |  西安电子科技大学南校区 · 连续漫游','fps':fps,'width':1920,'height':816,'samples':8,'shots':shots,'music':'光阴-漫游版.wav'}
(dest/'timeline.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
s['时间线']=f'1–{N}，24 fps。一台连续运动的摄影机，每 6 秒设一处章节标记。字幕和配乐独立合成。'
s.frame_set(1)
for scr in b.data.screens:
 for area in scr.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active
   space.camera=cam
   space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False
assert not b.utils.blend_paths(absolute=True,packed=False)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(dest/name),compress=True)
