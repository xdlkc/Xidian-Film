"""Colab Cycles camera crops for small appearances that would otherwise pop back in."""
from finish_gate import *
from schedule import distant
import bpy as b,numpy as np,os,time
os.nice(9)
base=P('/content')
assert film.digest('corrected.blend')=='4683d358e0f6a3b2dfb393ed416dabf1660aefbfd5dced16cfd51a4a6f6458a4'
b.ops.wm.open_mainfile(filepath='/content/corrected.blend',load_ui=False,use_scripts=False)
s=b.context.scene;film.setup_gpu(b,s)
r=s.render;r.engine='CYCLES';r.resolution_percentage=100
r.resolution_x=1920;r.resolution_y=816
s.cycles.samples=6;r.use_persistent_data=True
r.use_border=True;r.use_crop_to_border=True
r.pixel_aspect_x=r.pixel_aspect_y=r.fps_base=1.0;r.fps=24
r.image_settings.file_format='BMP';r.image_settings.color_mode='RGB'
p=base/'detail';p.mkdir(exist_ok=True)
r.filepath=str(p/'d')
sight=json.loads(P('projected.json').read_bytes())
def bounds(a,b,keys):
    rect=[sight[k][str(i)] for i in range(a-3,b+3) for k in keys if str(i) in sight[k]]
    if not rect:
        # Choose a safe union from its closest neighbours.
        rect=[sight[k][str(i)] for i in range(a-24,b+24) for k in keys if str(i) in sight[k]]
    if not rect:return [0,0,1920,816]
    lo=np.min([x[0] for x in rect],0);hi=np.max([x[1] for x in rect],0)
    pad=np.array([100,94])
    if 'north' in keys:pad+=np.array([164,79])
    if 'swim' in keys:pad+=np.array([82,70])
    if 'activity' in keys or 'fast' in keys:pad+=np.array([24,40])
    xl,yt=np.maximum((lo-pad)//8*8,[0,0])
    xh,yb=np.minimum((hi+pad+7)//8*8,[1920,816])
    return list(map(int,(xl,yt,xh,yb)))
def render(a,end,keys):
    t=time.monotonic()
    layout={}
    for i in range(a,end,12):
        j=min(end,i+12)
        x,y,u,v=bounds(i,j,keys)
        layout.update({n:[x,y,u,v] for n in range(i,j)})
        if all((p/f'd{q+1:04d}.bmp').exists() and (p/f'd{q+1:04d}.bmp').stat().st_size==54+(u-x)*(v-y)*3 for q in range(i,j)):continue
        r.border_min_x=0.;r.border_max_x=1.;r.border_min_y=0.;r.border_max_y=1.
        r.border_min_x=(x+.005)/1920 if x else 0
        r.border_max_x=(u+.005)/1920 if u<1920 else 1.
        r.border_min_y=(816-v+.005)/816 if v<816 else 0.
        r.border_max_y=(816-y+.005)/816 if y else 1.
        s.frame_start=i+1;s.frame_end=j
        with P('mini.log').open('wb') as dest:
            sys.stdout.flush();sys.stderr.flush()
            real=[os.dup(1),os.dup(2)]
            try:
                os.dup2(dest.fileno(),1);os.dup2(dest.fileno(),2)
                b.ops.render.render(animation=True)
            finally:
                for n,fd in enumerate(real,1):os.dup2(fd,n);os.close(fd)
        im=Image.open(p/f'd{j:04d}.bmp')
        assert im.size==(u-x,v-y),(x,y,u,v,im.size)
        print('READY',i,j,x,y,u,v,round(time.monotonic()-t,2),flush=True)
        if P('far.pause').exists():sys.exit(0)
    P(f'crop{a}.json').write_text(json.dumps(layout))
    print('FINISHED',a,end,flush=True)
for a in map(int,sys.argv[1:]):
    pair=next(q for q in distant if q[0]==a)
    render(*pair,distant[pair])
print('DISTANCE OK')
