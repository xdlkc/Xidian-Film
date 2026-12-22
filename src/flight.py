"""One camera, exposed in consecutive six-second ranges. Coordinates in metres."""
from pathlib import Path
from math import radians, pi, sin, cos
import json
import numpy as np
from scipy.interpolate import CubicSpline
import bpy as b
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
dest=root/'tour'
dest.mkdir(exist_ok=True)
fps=24
chapters=[
 ('courts','竹园与海棠'),('shops','综合楼与林荫道'),('square','礼仪广场'),('stairs','巨构教学区'),
 ('chime','钟楼与连廊'),('westwing','西侧教学楼'),('library','图书馆东翼'),('glass','玻璃圆厅'),
 ('reading','阅览区与南侧庭院'),('lake','人工湖与活动中心'),('pan','俯瞰图书馆'),('axis','回望校园主轴'),
 ('eastwing','东侧教学区'),('research','网安大楼北庭'),('sculpture','圆厅与雕塑'),('admin','行政楼与辅楼'),
 ('stadium','远望谷与训练馆'),('approach','主馆入口'),('copper','近看远望谷'),('dusk','长安夕照')]
N=fps*6*len(chapters)
waypoints=np.array([
 [0,-284,553,94,-25,-19,28],
 [3,-197,517,82,-39,-20,29],
 [6,-107,475,73,-56,-20,29],
 [9,-39,407,51,-75,-12,27],
 [12,-9,339,31,-87,-5.5,25.5],
 [15,-4,256,25,-90,-1.49,27],
 [18,-4,184,21,-90,0,28],
 [21,-3,123,24,-92,1.3,26],
 [24,-1,79,32,-97,3.2,25.5],
 [27,3,45,40,-112,1,27.4],
 [29,7,20,47,-126,-5.5,27],
 [31,10,-11,55,-137,-12,26],
 [34,7,-55,59,-151,-16,27],
 [37,-14,-89,42,-166,-13,29.5],
 [40,-39,-111,21,-183,-4.8,30],
 [43,-50,-130,8.9,-195,3.5,27],
 [46,-54,-149,7.4,-208,4.4,27],
 [49,-56,-176,18,-215,-2.8,27],
 [52,-85,-207,40,-220,-13,28],
 [55,-133,-232,67,-215,-17,30],
 [58,-214,-246,73,-202,-12.5,34],
 [60,-246,-238,81,-201,-15,34],
 [63,-236,-220,92,-218,-20,32],
 [66,-168,-223,110,-243,-23,30],
 [69,-110,-202,119,-272,-24,28],
 [72,-44,-166,107,-307,-23,28],
 [75,15,-123,87,-344,-22,27],
 [78,70,-88,70,-378,-20,27],
 [81,127,-91,51,-414,-14,27],
 [84,161,-116,32,-441,-7.1,27],
 [87,171,-147,15,-447,-.3,28],
 [89,177,-160,8,-452,2,28.5],
 [91,189,-144,16,-444,1,27],
 [94,220,-131,38,-406,-11,27],
 [97,256,-187,57,-365,-15,26],
 [99,280,-241,68,-350,-17,26.5],
 [102,310,-317,72,-358,-16.5,29],
 [105,342,-381,49,-351,-14,31],
 [108,372,-409,26,-337,-7.1,33],
 [111,397,-407,14,-327,3.8,36],
 [113,405,-394,15,-338,4.2,38],
 [115,398,-382,22,-355,-4,37],
 [117,372,-381,36,-354,-10,32],
 [120,305,-408,56,-343,-10.5,28]
],float)
times=np.arange(N)/fps
route=CubicSpline(waypoints[:,0],waypoints[:,1:],bc_type='natural')
poses=route(times)
v=route(times,1)
print('max velocities, metres and degrees per second',np.max(np.abs(v),0))
print('distance',np.linalg.norm(np.diff(poses[:,:3],axis=0),axis=1).sum())
print('limits',poses.min(0),poses.max(0))
np.savetxt(dest/'path.csv',np.c_[times,poses],delimiter=',',header='seconds,x_m,y_m,z_m,yaw_deg,pitch_deg,lens_mm',fmt='%.6f',comments='')
b.ops.wm.open_mainfile(filepath=str(dest/'build'/'setting.blend'),load_ui=False,use_scripts=False)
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
# Place the metal pixel cluster left and the long uprights right as seen from the north.
for o in s.objects:
 if o.name.startswith('网安北庭'):o.scale.x=-1.0
relief=next(o for o in s.objects if o.name.startswith('科研楼  ·  台阶'))
for vtx in relief.data.vertices:
 x,y,z=vtx.co
 if -214.55<y<-211.7 and z>.7:vtx.co.x=349-x
relief.data.update()
day=np.array([[0,31,19,5.75,.731,.5,0],[15,26,22,5.68,.77,.54,0],[28,17,26,5.82,.79,.57,0],
 [42,-9,32,5.92,.82,.65,0],[53,-24,34,5.86,.845,.69,0],[65,-20,39,5.86,.85,.69,0],
 [79,9,42,5.71,.835,.65,0],[89,10,44,5.68,.817,.63,0],[97,-37,42,5.8,.812,.59,0],
 [105,-93,31,5.7,.787,.57,.09],[111,-125,24,5.97,.753,.497,.27],[120,-149,14,6.76,.591,.33,1]])
sol=CubicSpline(day[:,0],day[:,1:],bc_type='natural')(times)
for f,((x,y,z,yaw,pitch,lens),(az,el,power,g,blue,k)) in enumerate(zip(poses,sol),1):
 key(cam,'location',f,(x,y,z))
 key(cam,'rotation_euler',f,(pi/2+radians(pitch),0,radians(yaw-90)))
 key(optics,'lens',f,lens)
 key(sun,'rotation_euler',f,(pi/2-radians(el),0,radians(az+90)))
 key(sun.data,'color',f,(1,g,blue));key(sun.data,'energy',f,power)
 key(tint,'default_value',f,max(0,k) if f>97*fps else 0)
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
 t,a={70:(20,7.8),410:(44,6.3),552:(108.8,7.1)}[int(start)]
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
# Extra students in the new public spaces. Linked meshes share a gait cycle,
# with separate translations for the local patch of pavement.
people=b.data.collections['10  行人  |  Scale']
originals=list(people.objects)
def extra(i,x,y,ang,t,travel):
 src=originals[i%len(originals)]
 ob=src.copy();ob.data=src.data.copy();people.objects.link(ob)
 ob.animation_data_clear();ob.rotation_euler.z=ang
 ob.name='校园漫步'
 for a in (-1,1):
  distance=a*travel*1.245*ob.scale.x
  key(ob,'location',round((t+travel*a)*fps)+1,(x+cos(ang)*distance,y+sin(ang)*distance,.14))
 linear(ob)
 sk=ob.data.shape_keys;sk.animation_data_clear()
 for j,k in enumerate(list(sk.key_blocks)[1:]):
  for f in range(int(t-travel-2)*24+(i*11)%24+3*j,int(t+travel+2)*24,24):
   for step,wt in [(-3,0),(0,1),(3,0)]:key(k,'value',f+step,wt)
 linear(sk)
for i,(x,y,ang,t,length) in enumerate([
 (-4,315,-1.56,10,9),(-5,315.4,-1.56,10,9),(-2,343,1.6,8,8),(-3,366,1.52,7,7),
 (-4,253,-1.6,11,10),(6,201,1.54,15,9),(-10,203,-1.57,15,9),(-17,95,-1.57,16,10),
 (-5,115,1.61,21,11),(-7,138,1.52,19,11),(4,164,-1.56,19,10),(12,188,1.57,17,10),
 (-101,-138,-1.65,42,5.6),(-99,-134,1.63,45,4.9),(-73,-122,3.1,42,7.1),
 (-401,-110,-1.57,60,9),(-401,-140,1.57,59,8),
 (156,-199,.01,87,8),(156.7,-200.2,.01,87,8),(189,-204,3.19,88,6.9),
 (193,-219,-3.11,87,7.2),(193,-218,-3.11,87,7.2),(180,-189,1.56,86,7.5),
 (159,-211,-1.56,88,5.5),(205,-206,3.13,88,7.1),
 (426,-394,.64,108,6.6),(410,-399,-2.49,107,9.8),(398,-414,.68,109,7.1)]):
 extra(i,x,y,ang,t,length)

shots=[]
name='长安光影-两分钟版.blend'
for i,(id,title) in enumerate(chapters):
 first=1+6*i*fps
 s.timeline_markers.new(title,frame=first)
 shots.append(dict(id=id,title=title,blend=name,first=first,frames=6*fps))
doc={'title':'长安光影  |  西安电子科技大学南校区 · 两分钟漫游','fps':fps,'width':1920,'height':816,'samples':8,'shots':shots,'music':'光阴-两分钟版.wav'}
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
