"""Read the delivered camera and movie without importing the generator."""
import json, re, shutil, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
import imageio_ffmpeg
root=Path(__file__).resolve().parents[1]
home=root
doc=json.loads((home/'timeline.json').read_text())
fps=doc['fps']
count=sum(item['frames'] for item in doc['shots'])
boundaries=[item['first']-1 for item in doc['shots'][1:]]
assert count==9504 and fps==24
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
  assert lengths.min()>0 and np.isfinite(zoom).all()
  assert norm(np.diff(pts,n=2,axis=0)).max()<.05 and np.abs(np.diff(angles)).max()<.05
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
  for label,t,xyz in [('east',11,(562.82,-78,1.69)),('plaza',24,(493.31,-78,1.89)),('north',98,(-3,470.62,1.89)),('clock',132,(-18.79,6.15,42.55)),('library',152,(-100,-95,24)),('FAST',181,(-323,-233.5,15)),('activity',228,(-578.24,-84,16.31)),('west',246,(-723.64,101.5,8.74)),('pool',260,(-630,165,.3)),('sculpture',348,(174.5,-213,3.6)),('gym',384,(444,-378,19))]:
   i=t*fps;x,y,z=axes[i].T@(np.array(xyz)-pts[i])
   screen=(.5-x*lens[i]/(36*z),.5+y*lens[i]/(36*.425*z))
   print(label,'depth',round(-z,2),'position',screen)
   assert z<0 and min(screen)>.035 and max(screen)<.965
   print(label,t,'s projected XY fraction from top left:',np.round(screen,3))
 with wave.open(str(home/doc['music'])) as f:
  assert (f.getframerate(),f.getnchannels(),f.getsampwidth(),f.getnframes())==(48000,2,2,396*48000)
  a=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float).reshape(-1,2)/32768
  assert np.abs(a).max()<.95
  print('Score: %d samples/channel at 48 kHz. Peak %.3f. Ending %.7f'%(len(a),np.abs(a).max(),np.abs(a[-1]).max()))
 print('Scene, route and soundtrack passed.')
def movie(path,frames,joins):
 # Decode every movie frame in presentation order, bypassing timing correction.
 args=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-xerror','-i',str(path),'-map','0:v:0','-vf','scale=224:96,format=gray','-fps_mode','passthrough','-f','rawvideo','-']
 raw=subprocess.check_output(args)
 a=np.frombuffer(raw,dtype=np.uint8).reshape(-1,96,224)
 assert len(a)==frames
 step=np.abs(np.diff(a.astype(np.int16),axis=0)).mean(axis=(1,2))
 jumps=np.where(step>30)[0]+1
 frozen=np.where(step==0)[0]+1
 print(path.name,frames,'frames | largest adjacent mean luma differences (8 bit):')
 print([(int(i+1),round(step[i],2)) for i in np.argsort(step)[-6:][::-1]])
 print('Adjacent changes above 30 levels:',jumps.tolist(),'identical pairs:',frozen.tolist())
 if joins:
  timing=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-nostats','-xerror','-i',str(path),
   '-map','0:v:0','-map','0:a:0','-vf','vfrdet','-af','astats=metadata=0:reset=0:measure_perchannel=none:measure_overall=Number_of_samples',
   '-f','null','-'],capture_output=True,text=True,check=True).stderr
  assert f'VFR:0.000000 (0/{frames-1})' in timing
  nsamples=int(re.search(r'Number of samples: (\d+)',timing)[1])
  print('Uniform presentation intervals:',frames-1,'| decoded audio samples/channel:',nsamples)
  assert 0<=nsamples-frames*48000//fps<1024 # Allow one partial AAC packet.
  print('Adjacent mean changes across all chapter boundaries:',np.round(step[np.asarray(joins)-1],2))
  assert not len(jumps) and not len(frozen)
 return jumps.tolist()
if __name__=='__main__':
 if '--movies' in sys.argv:
  for name in ['长安光影-南校区全景漫游.mp4','长安光影-全景漫游轻量版.mp4']:
   movie(home/name,count,boundaries)
 else:scene()
