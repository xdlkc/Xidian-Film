"""Read the delivered camera and movie without importing the generator."""
import json, shutil, sys, tempfile
from pathlib import Path
import numpy as np
from movie_audit import check_score, movie
root=Path(__file__).resolve().parents[1]
home=root/'tour'
doc=json.loads((home/'timeline.json').read_text())
fps=doc['fps']
count=sum(item['frames'] for item in doc['shots'])
boundaries=[item['first']-1 for item in doc['shots'][1:]]
assert count==2880 and fps==24
def scene():
 import bpy
 data=np.loadtxt(home/'path.csv',delimiter=',',skiprows=1)
 assert data.shape==(count,7)
 assert np.allclose(data[:,0],np.arange(count)/fps,atol=1.e-6)
 with tempfile.TemporaryDirectory() as folder:
  test=Path(folder)/'isolated.blend'
  shutil.copyfile(home/doc['shots'][0]['blend'],test)
  bpy.ops.wm.open_mainfile(filepath=str(test),load_ui=False,use_scripts=False)
  s=bpy.context.scene
  assert not bpy.utils.blend_paths(absolute=True,packed=False)
  assert (s.unit_settings.system,s.unit_settings.scale_length)==('METRIC',1)
  assert (s.render.resolution_x,s.render.resolution_y,s.render.fps)==(1920,816,fps)
  assert [o for o in s.objects if o.type=='CAMERA']==[s.camera]
  assert not any(m.camera for m in s.timeline_markers)
  assert sorted(m.frame for m in s.timeline_markers)==[1]+[n+1 for n in boundaries]
  assert [i for sh in doc['shots'] for i in range(sh['first'],sh['first']+sh['frames'])]==list(range(1,count+1))
  print('Active camera',s.camera.name,'|',len(s.timeline_markers),'unbound chapter markers | Self-contained scene')
  initial=s.camera
  sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
  points=[];axes=[];lens=[];light=[]
  dg=bpy.context.evaluated_depsgraph_get()
  for frame in range(1,count+1):
   s.frame_set(frame)
   assert s.camera==initial
   cam=s.camera.evaluated_get(dg)
   points.append(tuple(cam.matrix_world.translation))
   lens.append(cam.data.lens)
   axes.append(np.array(cam.matrix_world)[:3,:3])
   l=sun.evaluated_get(dg)
   light.append(np.array(l.matrix_world)[:3,2])
  pts=np.asarray(points)
  axes=np.asarray(axes)
  assert np.isfinite(axes).all() and np.isfinite(pts).all()
  assert np.allclose(data[:,1:4],pts,atol=.0001)
  assert np.allclose(data[:,6],lens,atol=.0001)
  yaw,pitch=np.radians(data[:,4:6].T)
  target=np.c_[np.cos(yaw)*np.cos(pitch),np.sin(yaw)*np.cos(pitch),np.sin(pitch)]
  assert np.allclose(-axes[:,:,2],target,atol=.00001)
  assert np.max(abs(axes[:,2,0]))<.0001
  def norm(v):
   return np.linalg.norm(v,axis=1)
  def rate(v):
   return np.degrees(2*np.arcsin(.5*norm(np.diff(v,axis=0))))
  lengths=norm(np.diff(pts,axis=0)); angles=rate(-axes[:,:,2]); zoom=abs(np.diff(lens))
  print('Camera distance %.3f m, height range %.2f to %.2f m'%(lengths.sum(),pts[:,2].min(),pts[:,2].max()))
  print('Largest per-frame change: %.4f m, %.4f deg, %.4f mm. Sun %.4f deg'%(lengths.max(),angles.max(),zoom.max(),rate(light).max()))
  assert lengths.min()>.08 and lengths.max()<1.6 and angles.max()<.7 and zoom.max()<.13
  # A time-lapse solar arc advances faster than Earth's rotation.
  # Test for a discontinuity in the velocity vector, including at the joins.
  light_accel=np.degrees(norm(np.diff(light,n=2,axis=0)))
  print('Sun direction: largest acceleration %.6f degrees/frame^2'%light_accel.max())
  assert light_accel.max()<.004 and rate(light).max()<.36
  print('Maximum frame-to-frame changes in velocity (m/s, deg/s):',np.round([fps*norm(np.diff(pts,n=2,axis=0)).max(),fps*abs(np.diff(angles)).max()],4))
  print('Join   delta(m)    angle(deg)   lens(mm)')
  for i in boundaries:
   print('%5d  %8.4f    %8.4f    %8.4f'%(i,lengths[i-1],angles[i-1],zoom[i-1]))
  # Measure each landmark at the intended arrival time, independently of the spline.
  for label,t,xyz in [('clock',27,(-18.79,6.15,42.55)),('library',43,(-100,-95,24)),('sculpture',88,(174.5,-213,3.6)),('gym',111,(444,-378,19))]:
   i=t*fps;x,y,z=axes[i].T@(np.array(xyz)-pts[i])
   screen=(.5-x*lens[i]/(36*z),.5+y*lens[i]/(36*.425*z))
   assert z<0 and min(screen)>.035 and max(screen)<.965
   print(label,t,'s projected XY fraction from top left:',np.round(screen,3))
 check_score(home/doc['music'],count,fps)
 print('Scene, route and soundtrack passed.')
def screening():
 old=json.loads((root/'timeline.json').read_text())
 cuts=movie(root/'output'/'长安光影-西安电子科技大学南校区.mp4',792,[],fps)
 assert cuts==[item['first']-1 for item in old['shots'][1:]]
 for p in [home/'长安光影-两分钟无字幕版.mp4',root/'output'/'长安光影-南校区两分钟版.mp4',root/'output'/'长安光影-两分钟轻量版.mp4']:
  movie(p,count,boundaries,fps)
 print('All movie comparisons passed.')
if __name__=='__main__':
 scene()
 if '--movies' in sys.argv:screening()
