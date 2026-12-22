"""Colab only. Persistent clip renderer in 24 fps frame indices [a,b)."""
from finish_gate import *
import bpy as b,time,os
base=P('/content')
assert film.digest('corrected.blend')=='4683d358e0f6a3b2dfb393ed416dabf1660aefbfd5dced16cfd51a4a6f6458a4'
b.ops.wm.open_mainfile(filepath='/content/corrected.blend',load_ui=False,use_scripts=False)
s=b.context.scene
film.setup_gpu(b,s)
r=s.render
r.engine='CYCLES';r.resolution_percentage=100
r.resolution_x=1920;r.resolution_y=816
s.cycles.samples=6;r.use_persistent_data=True
r.use_border=False;r.pixel_aspect_x=r.pixel_aspect_y=r.fps_base=1.0;r.fps=24
r.image_settings.file_format='BMP';r.image_settings.color_mode='RGB'
p=base/'frames';p.mkdir(exist_ok=True)
r.filepath=str(p/'f')
def valid(i):
    f=p/f'f{i+1:04d}.bmp'
    return f.is_file() and f.stat().st_size>=1920*816*3
for arg in sys.argv[1:]:
    a,end=map(int,arg.split('-'));start=time.time()
    print('STARTED',a,end,flush=True)
    step=a
    for c in range(a,end,48):
        d=min(end,c+48)
        if all(valid(i) for i in range(c,d)):continue
        s.frame_start=c+1;s.frame_end=d
        with (base/'blender.log').open('wb') as dest:
            sys.stdout.flush();sys.stderr.flush()
            real=[os.dup(1),os.dup(2)]
            try:
                os.dup2(dest.fileno(),1);os.dup2(dest.fileno(),2)
                b.ops.render.render(animation=True)
            finally:
                for n,fd in enumerate(real,1):os.dup2(fd,n);os.close(fd)
        assert all(valid(i) for i in range(c,d)),(c,d)
        print('READY',c,d,'elapsed',round(time.time()-start,2),flush=True)
        if P('pause').exists():sys.exit(0)
    print('FINISHED',a,end,flush=True)
print('COMPLETED')
