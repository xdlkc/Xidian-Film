"""Use the installed film toolkit with a local Metal backend, preserving its cache checks."""
import sys, os, time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,os.environ.get('FILM_TOOLS',str(Path.home()/'.codex/skills/colab-blender-film/scripts')))
import film
def setup_metal(bpy,scene):
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='METAL';pref.refresh_devices()
 for d in pref.devices:d.use=d.type=='METAL'
 assert any(d.use and d.type=='METAL' for d in pref.devices)
 print('Metal',[d.name for d in pref.devices if d.use],flush=True)
 scene.cycles.device='GPU'
film.setup_gpu=setup_metal
if __name__=='__main__':
 if sys.argv[1] in ('render','preview'):
  if '--gpu' not in sys.argv:sys.argv.append('--gpu')
  film.main()
 else:
  import bpy as b
  b.ops.wm.open_mainfile(filepath=str(root/sys.argv[1]),load_ui=False,use_scripts=False)
  s=b.context.scene;setup_metal(b,s)
  s.cycles.samples=int(os.getenv('SPP',4))
  s.render.resolution_x=int(os.getenv('WIDTH',1000));s.render.resolution_y=int(s.render.resolution_x*.425)
  s.cycles.use_denoising=os.getenv('DENOISE','yes')=='yes'
  s.render.use_persistent_data=True
  if s.render.resolution_x>2048:
   s.cycles.use_auto_tile=False
   s.cycles.denoising_use_gpu=False
  s.render.image_settings.file_format='PNG';s.render.image_settings.compression=15
  for arg in sys.argv[2:]:
   s.frame_set(int(arg));start=time.perf_counter()
   s.render.filepath=str(root/'build'/(os.getenv('PASS','f')+arg+'.png'))
   b.ops.render.render(write_still=True)
   print('RENDERED',arg,time.perf_counter()-start,flush=True)
