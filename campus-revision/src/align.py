"""On Colab, cross-check the order of every source frame within re-encoded sections."""
from assemble import *
import numpy as np
from schedule import primary,distant
import review
cmd=['ffmpeg','-hide_banner','-nostats','-nostdin','-xerror','-hwaccel','cuda','-hwaccel_output_format','cuda',
     '-i',str(src),'-map','0:v:0','-vf','settb=1/24,showinfo=checksum=0,scale_cuda=w=224:h=96:format=nv12,hwdownload,format=nv12,format=gray',
     '-fps_mode','passthrough','-f','rawvideo','-']
cp=subprocess.run(cmd,capture_output=True)
if cp.returncode: raise RuntimeError(cp.stderr[-1000:])
review.check_grid(cfg,cp.stderr.decode(errors='replace'))
original=np.frombuffer(cp.stdout,dtype='u1').reshape(N,96,224)
new=np.memmap('master.luma',mode='r',dtype='u1',shape=original.shape)
areas={}
for first,last in distant:areas.update(json.loads(P(f'crop{first}.json').read_text()))
rows=[]
for a,z in intervals.items():
    count=0;occluded=0;misaligned=[];peaks=[]
    for i in range(a,z):
        if any(l<=i<h for l,h in primary):continue
        mask=np.ones((96,224),dtype=bool)
        if str(i) in areas:
            x,y,u,v=areas[str(i)]
            mask[max(0,int(96*y/816)-3):int(96*v/816)+4,max(0,int(224*x/1920)-3):int(224*u/1920)+4]=False
        if mask.sum()<2150:occluded+=1;continue
        count+=1
        dev=np.abs(original[i-1:i+2].astype(np.int16)-new[i]).reshape(3,-1)[:,mask.ravel()].mean(axis=1)
        peaks.append([round(float(dev[1]),4),i])
        if dev.argmin()!=1:misaligned.append([i,dev.tolist()])
    rows.append([a,z,count,occluded,misaligned,max(peaks)])
print('TIMING',str(rows)[:1040],flush=True)
P('align.json').write_text(json.dumps(rows,indent=2))
