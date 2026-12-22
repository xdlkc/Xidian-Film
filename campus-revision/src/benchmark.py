from assemble import *
import time,os
os.nice(8)
for preset in ['veryfast','superfast']:
    start=time.monotonic()
    dest=P('probe-'+preset+'.mp4')
    opts=[i if i!='fast' else preset for i in standard]
    ff('-y','-i','trial.mp4','-an','-vf','setsar=0','-frames:v',16,*opts,'-refs','2','-x264-params','chroma-qp-offset=-2','-crf','15',dest)
    print(preset,dest.stat().st_size,round(time.monotonic()-start,2),idr_info(dest)==idr_info(src),flush=True)
