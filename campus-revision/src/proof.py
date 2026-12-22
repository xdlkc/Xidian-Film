from finish_gate import *
import bpy as b
import time
b.ops.wm.open_mainfile(filepath='/content/corrected.blend',load_ui=False,use_scripts=False)
s=b.context.scene
film.setup_gpu(b,s)
p=P('proof');p.mkdir(exist_ok=True)
r=s.render
r.engine='CYCLES';r.resolution_percentage=100
r.resolution_x=1280;r.resolution_y=544
s.cycles.samples=5;r.use_persistent_data=True
r.image_settings.file_format='BMP'
r.image_settings.color_mode='RGB'
for sec in (list(map(float,sys.argv[1:])) if len(sys.argv)>1 else [181.5,246,347.75,228.5,370.5,98,174,176,185,189,224.9,231,234.5,244.7,249,345.6,349,367,372.5,376,96]):
    t=time.time();i=round(sec*24)
    s.frame_set(i+1)
    r.filepath=str((p/'still.bmp').resolve())
    b.ops.render.render(write_still=True,scene=s.name)
    Image.open(p/'still.bmp').save(p/f'z{i}.jpg',quality=93)
    print('FRAME',sec,i,round(time.time()-t,3),flush=True)
def sheet(values,name,w=560,h=238):
    board=Image.new('RGB',(w*2+3,((len(values)+1)//2)*(h+3)),(14,20,24))
    for n,sec in enumerate(values):
        a=Image.open(p/f'z{round(sec*24)}.jpg').resize((w,h))
        draw=ImageDraw.Draw(a);draw.text((5,4),str(sec),fill='white',stroke_width=1,stroke_fill='black')
        board.paste(a,((n%2)*(w+3),(n//2)*(h+3)))
    board.save(name,quality=94,subsampling=0)
sheet([181.5,246,347.75,228.5,370.5,98],'main.jpg',760,323)
sheet([174,176,185,189,224.9,231,234.5,244.7,249,345.6,349,367,372.5,376,96],'angles.jpg',470,200)
print('PROOF READY')
