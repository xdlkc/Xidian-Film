from finish_gate import *
import bpy as b,time
b.ops.wm.open_mainfile(filepath='/content/corrected.blend',load_ui=False,use_scripts=False)
s=b.context.scene;film.setup_gpu(b,s)
r=s.render
r.engine='CYCLES';r.resolution_percentage=100
r.resolution_x=1920;r.resolution_y=816
s.cycles.samples=6;r.use_persistent_data=True
r.image_settings.file_format='BMP';r.image_settings.color_mode='RGB'
# Compare denoisers, cost and seams before choosing the full resolution pipeline.
s.render.filepath='/content/bench/normal_'
print(s.cycles.denoiser,s.cycles.denoising_use_gpu)
for mode in ('normal','gpu'):
    t=time.time()
    if mode=='gpu':
        s.cycles.denoiser='OPTIX'
    r.filepath='/content/bench/'+mode+'_'
    s.frame_start=4347
    s.frame_end=4358
    b.ops.render.render(animation=True)
    print('BENCH',mode,time.time()-t,flush=True)
    Image.open(f'bench/{mode}_4357.bmp').save(f'{mode}.jpg',quality=96)
    ff('-y','-framerate',24,'-start_number',4347,'-i',f'bench/{mode}_%04d.bmp','-vf','scale=960:408',*standard,'-crf',16,f'{mode}.mp4')
print('DONE')
