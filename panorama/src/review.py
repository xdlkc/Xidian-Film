"""Review one continuous saved camera with one persistent Metal context."""
from pathlib import Path
import sys,os,json,subprocess,imageio_ffmpeg
root=Path(__file__).resolve().parents[1]
doc=json.loads((root/'timeline.json').read_text())
work=root/'build';folder=work/'checks'
def filmstrip():
 for i in range(0,66,12):
  paths=sorted(folder.glob('*.png'))[i*3:min((i+12)*3,198)]
  print(i,len(paths))
  args=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','image2pipe','-vcodec','png','-i','pipe:0','-vf','scale=216:92,tile=6x6:padding=2','-frames:v','1','-q:v','2',str(work/f'range{i:02}.jpg')]
  subprocess.run(args,input=b''.join(p.read_bytes() for p in paths),check=True)
if 'sheet' in sys.argv:
 filmstrip();sys.exit()
import bpy as b
sys.path.insert(0,str(root.parent/'src'))
from render import setup_metal
folder.mkdir(exist_ok=True)
b.ops.wm.open_mainfile(filepath=str(root/doc['shots'][0]['blend']),load_ui=False,use_scripts=False)
s=b.context.scene
setup_metal(b,s)
s.cycles.samples=4
s.render.resolution_percentage=50
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.compression=11
for f in [*range(309,333),*range(576,588)]+[i for j in range(66) for i in [j*144+1,j*144+72,j*144+144]]:
 s.frame_set(f)
 p=(folder if f%144 in (0,1,72) else work/'quick')/f'{f:05}.png'
 s.render.filepath=str(p)
 b.ops.render.render(write_still=True)
 print('Checked',f,flush=True)
filmstrip()
