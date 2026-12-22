"""One camera, exposed in consecutive six-second ranges. Coordinates in metres."""
from pathlib import Path
from math import radians, pi, sin, cos
import json
import numpy as np
from scipy.interpolate import CubicSpline
import bpy as b
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
dest=root
from route import *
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
sol=CubicSpline(day[:,0],day[:,1:],bc_type='natural')(times)
for f,((x,y,z,yaw,pitch,lens),(az,el,power,g,blue,k)) in enumerate(zip(poses,sol),1):
 key(cam,'location',f,(x,y,z))
 key(cam,'rotation_euler',f,(pi/2+radians(pitch),0,radians(yaw-90)))
 key(optics,'lens',f,lens)
 key(sun,'rotation_euler',f,(pi/2-radians(el),0,radians(az+90)))
 key(sun.data,'color',f,(1,g,blue));key(sun.data,'energy',f,power)
 key(tint,'default_value',f,max(0,k) if f>360*fps else 0)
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
 t,a={70:(121,10),410:(154,8),552:(380,11)}[int(start)]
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
 t=float(np.interp(t,[0,8,21,42,45,59,60,86,88,107,109],[94,106,123,149,154,313,314,344,348,377,381]))
 extra(i,x,y,ang,t,length*1.25)
for i,(x,y,ang,t,length) in enumerate([
 (552,-52,3.09,12,8),(551,-50,3.14,12,8),(539,-98,1.55,18,9),
 (530,-95,3.12,20,11),(508,-67,-1.6,24,7),(511,-69,-1.6,24,7),
 (485,-67,3.2,24,12),(483,-89,3.11,27,9),(470,-71,.01,26,11),(458,-83,.13,28,11),
 (445,-79,3.14,30,10),(411,-77,1.58,32,7),(410,-73,1.58,32,7),
 (-5,452,-1.6,98,9),(5,462,-1.5,98,10),(-14,439,1.6,101,7),
 (-14,397,-1.57,105,12),(13,411,1.58,103,10),(11,414,1.58,103,11),
 (-3,336,-1.58,110,9),(-2,334,-1.58,110,9),(-2,230,1.57,117,8),
 (-734,82,.03,244,9),(-732,81,.01,244,9),(-710,88,3.14,246,10),(-707,89,3.14,246,10),
 (-605,137,0,259,7),(-644,166,.01,258,7),(-423,-151,3.2,313,9),(-425,-150,3.2,313,9)]):
 extra(i+33,x,y,ang,t,length)

shots=[]
name='长安光影-全景漫游.blend'
for i,(id,title) in enumerate(chapters):
 first=1+6*i*fps
 s.timeline_markers.new(title,frame=first)
 shots.append(dict(id=id,title=title,blend=name,first=first,frames=6*fps))
doc={'title':'长安光影  |  西安电子科技大学南校区 · 全景漫游','fps':fps,'width':1920,'height':816,'samples':6,'shots':shots,'music':'光阴-全景漫游.wav'}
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
