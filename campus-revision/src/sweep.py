"""Compare the fastest turn and the largest join ratio to the prior master."""
from match import *
import json
if __name__=='__main__':
    result={}
    for i,j in [(5300,5412),(9220,9280)]:
        v=np.memmap('master.luma',dtype='u1',mode='r',shape=(N,96,224))[i:j]
        cmd=['ffmpeg','-loglevel','error','-xerror','-hwaccel','cuda','-hwaccel_output_format','cuda','-ss',f'{i/24:.9f}',
                '-i',str(src),'-map','0:v:0','-vf','scale_cuda=w=224:h=96:format=nv12,hwdownload,format=nv12,format=gray',
                '-frames:v',str(j-i),'-fps_mode','passthrough','-f','rawvideo','-']
        old=np.frombuffer(subprocess.check_output(cmd),dtype=np.uint8).reshape(-1,96,224)
        assert old.shape==v.shape
        def diff(x):return np.abs(np.diff(x.astype(np.int16),axis=0)).mean(axis=(1,2))
        a=diff(old);b=diff(v);k=(5360 if i==5300 else 9250)-i-1
        result[str(i)]={'end':j,'old_peak':float(a.max()),'new_peak':float(b.max()),'old_at':float(a[k]),'new_at':float(b[k]),
                        'mean_abs_change':float(np.abs(a-b).mean()),'corr':float(np.corrcoef(a,b)[0,1]),'highest_delta':float(np.max(abs(a-b)))}
    print(result,flush=True)
    P('speed.json').write_text(json.dumps(result,indent=2))
    idx=[5335,5342,5350,5360,5370,5380,5390,9249,9250]
    a=picks(src,idx,400,170)
    b=picks(master,idx,400,170)
    sheet([im for i in idx for im in (a[i],b[i])],[timecode(i)+txt for i in idx for txt in ('   Before','   Revised')],400,170,2,'speed.jpg')
