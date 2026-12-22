from walkers import walkers
from landmarks import *
from campus import *
import os
def orbit(origin, angle,r,h):
 t=radians(angle)
 return (origin[0]+r*cos(t),origin[1]+r*sin(t),h)
def key(data,prop,f):
 data.keyframe_insert(prop,frame=f)
def director():
 shots=[];f=1
 ct=(-18.79,6.15,42.55)
 lib=(-132,-125,13)
 gym=(487.5,-348,11)
 def take(id,title,length,lens,path,aim,light,ap=0,focus=0):
  nonlocal f
  first=f
  cam=b.data.cameras.new(id);cam.lens=lens;cam.clip_start=.31;cam.clip_end=6800
  ob=instance(cam,title,'00  镜头  |  Cameras',(0,0,0))
  if f==1:sc.camera=ob
  mark=sc.timeline_markers.new(title,frame=f);mark.camera=ob
  cam.dof.use_dof=bool(ap)
  if ap:cam.dof.aperture_fstop=ap;cam.dof.aperture_blades=9
  for i in range(length):
   t=i/(length-1);t=.84*t+.16*t*t*(3-2*t)
   p=Vector(path(t));q=Vector(aim(t))
   ob.location=p;ob.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler()
   key(ob,'location',f);key(ob,'rotation_euler',f)
   if ap:
    cam.dof.focus_distance=focus if focus else (q-p).length
    key(cam.dof,'focus_distance',f)
   f+=1
  sun.rotation_euler=Vector(light[:3]).to_track_quat('Z','Y').to_euler()
  sun.data.energy=light[3];sun.data.color=light[4]
  for t in [first,f-1]:
   key(sun,'rotation_euler',t);key(sun.data,'energy',t);key(sun.data,'color',t)
  shots.append(dict(id=id,title=title,blend='长安光影.blend',first=first,frames=length))
 morning=(.82,.45,.346,5.6,(1,.733,.50))
 noon=(.86,-.44,.64,6,(1,.82,.655))
 afternoon=(-.37,-.89,.5,5.6,(1,.814,.61))
 sunset=(-.85,.33,.245,7.4,(1,.586,.298))
 take('chime','初晴 · 钟楼',72,55,lambda t:orbit(ct,129-29*t,23+10*t,40.1+t*4.8),lambda t:(-19.85+t*.52,5.55,42.69),morning,1.1)
 take('axis','礼仪广场',90,25.3,lambda t:(-4,226-41*t,37-17*t),lambda t:(-4,0,21.2+2*t),morning)
 take('avenue','银杏树下',54,27,lambda t:(57.55-3.15*t,151.4-4.4*t,1.58+t*.58),lambda t:(-21+6*t,0,24+1*t),(.89,.21,.35,6.3,(1,.745,.46)),1.1)
 take('crossing','图书馆 · 鸟瞰',72,33,lambda t:(26-34*t,-32-40*t,86+8*t),lambda t:(-139-17*t,-131,11),morning)
 take('stacks','图书馆 · 阅览区',72,30,lambda t:(-128+51*t,-259+28*t,43-24*t),lambda t:(-178+26*t,-122,12),noon)
 take('letters','图书馆 · 馆名',54,58,lambda t:(-74-t*4,-120+t*9,18.5+3*t),lambda t:(-100,-97.3,23),noon,2)
 take('rotunda','图书馆 · 圆厅',90,28.5,lambda t:orbit(lib,-21+22*t,100-10*t,3+3.75*t),lambda t:(-124,-116+2*t,13.64),noon)
 take('copper','远望谷 · 金属幕墙',54,47,lambda t:orbit(gym,198+t*19,100+5*t,12.1+6.4*t),lambda t:(444,-378,18.1),afternoon)
 take('bowl','远望谷 · 主馆与训练馆',90,32.5,lambda t:orbit(gym,222-17*t,223+26*t,49+45*t),lambda t:(478-6*t,-374,5),afternoon)
 take('oculus','远望谷 · 天窗',54,33,lambda t:orbit(gym,-113+18*t,12-7*t,313-37*t),lambda t:(487.5,-348,16),afternoon)
 take('returning','长安 · 暮光',90,32,lambda t:(82-82*t,192+88*t,29+31*t),lambda t:(-26+23*t,-9,23+3*t),sunset)
 for frame,v in ((1,0),(702,0),(703,1),(792,1)):
  tint.inputs[0].default_value=v;tint.inputs[0].keyframe_insert('default_value',frame=frame)
 sc.frame_start=1;sc.frame_end=f-1;sc.frame_set(1)
 for data in (sun,sun.data):
  for c in data.animation_data.action.fcurves:
   for k in c.keyframe_points:k.interpolation='CONSTANT'
 doc={'title':'长安光影  |  西安电子科技大学南校区','fps':24,'width':1920,'height':816,'samples':8,'shots':shots,'music':'光阴.wav'}
 (ROOT/'timeline.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
 return doc

if __name__=='__main__':
 for fn in [library,stadium,tower,faculty,surroundings,grounds,square,grove,life,woods,walkers,director]:
  print(fn.__name__,flush=True)
  fn()
 for font in list(b.data.fonts):
  if not font.users:b.data.fonts.remove(font)
 b.context.preferences.filepaths.save_version=0
 for scr in b.data.screens:
  for area in scr.areas:
   if area.type=='VIEW_3D':
    area.spaces.active.region_3d.view_perspective='CAMERA'
    area.spaces.active.clip_end=6000
    area.spaces.active.overlay.show_overlays=False
    area.spaces.active.shading.color_type='MATERIAL'
 sc.render.filepath='//build/still.png'
 b.ops.wm.save_as_mainfile(filepath=str(ROOT/'长安光影.blend'),compress=True)
