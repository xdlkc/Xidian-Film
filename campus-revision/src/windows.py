"""Build closed H.264 groups. Use the original frame everywhere outside the 3D inserts."""
from assemble import *
from finish_gate import grade
from schedule import primary,distant
import numpy as np,time,tempfile,cv2,functools
cv2.setNumThreads(1)
os.nice(13)
W=1920;H=816
BYTES=W*H*3//2
def call(*cmd):
    cp=subprocess.run(list(map(str,cmd)),stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    if cp.returncode:raise RuntimeError(cp.stderr[-760:])
def original_yuv(a,z,dest):
    call('ffmpeg','-hide_banner','-loglevel','error','-xerror','-y','-hwaccel','cuda','-hwaccel_output_format','cuda','-ss',f'{a/24:.9f}',
         '-i',src,'-map','0:v:0','-vf','hwdownload,format=nv12,format=yuv420p','-frames:v',z-a,'-fps_mode','passthrough','-f','rawvideo',dest)
    assert dest.stat().st_size==(z-a)*BYTES,(a,z,dest.stat().st_size)
def files_ok(a,z):
    if (a,z) in distant:return P(f'crop{a}.json').is_file()
    name=P(f'frames/f{z:04d}.bmp')
    return name.is_file() and name.stat().st_size>=W*H*3
def color(a,z,layout,dst):
    filters='scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,hqdn3d=1.35:1.2:2.3:1.8,'+grade+',format=yuv420p'
    tail=['-vf',filters,'-frames:v',str(z-a),'-f','rawvideo',str(dst)]
    if not layout:
        # Isolate the run. The image2 demuxer reads ahead past a gap when
        # another full-frame pass starts later in the same directory.
        with tempfile.TemporaryDirectory(dir='/content') as clip:
            for i in range(a,z):
                src_frame=P(f'frames/f{i+1:04d}.bmp')
                assert src_frame.stat().st_size>=W*H*3
                os.link(src_frame,P(clip)/f'f{i-a:04d}.bmp')
            ff('-y','-framerate',24,'-start_number',0,'-i',P(clip)/'f%04d.bmp',*tail)
    else:
        # Apply the camera-centred grade at the original resolution. Margins are feathered below.
        proc=subprocess.Popen([film.ffmpeg(),'-hide_banner','-nostdin','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x816','-r','24','-i','-',*tail],stdin=subprocess.PIPE)
        buf=np.zeros((H,W,3),dtype='u1')
        with proc.stdin as pipe:
            for i in range(a,z):
                x,y,u,v=layout[str(i)]
                im=cv2.imread(f'detail/d{i+1:04d}.bmp')
                assert im.shape==(v-y,u-x,3),(i,im.shape,(x,y,u,v))
                buf.fill(0)
                buf[y:v,x:u]=im
                pipe.write(buf.data)
        assert proc.wait()==0
    assert dst.stat().st_size==BYTES*(z-a)
@functools.lru_cache(6)
def alpha(x,y,u,v,w,h,s):
    def ramp(a,b,L):
        q=np.arange(a,b)
        left=np.full(len(q),1.) if a==0 else np.clip(((q-a)*s-9)/27,0,1)
        right=np.full(len(q),1.) if b==L else np.clip(((b-1-q)*s-9)/27,0,1)
        y=left*right
        return y*y*(3.-2.*y)
    mat=np.multiply.outer(ramp(y,v,h),ramp(x,u,w))
    return (mat*255+.5).astype('u1')
def paste(old,new,rect):
    x,y,u,v=rect
    for start,w,h,s in ((0,W,H,1),(W*H,W//2,H//2,2),(5*W*H//4,W//2,H//2,2)):
        mask=alpha(x//s,y//s,u//s,v//s,w,h,s)
        def piece(row):return row[start:start+w*h].reshape(h,w)[y//s:v//s,x//s:u//s]
        base=piece(old);ink=piece(new)
        prod=cv2.multiply(ink,mask,dtype=cv2.CV_16U)
        prod+=cv2.multiply(base,255-mask,dtype=cv2.CV_16U)
        base[:]=cv2.convertScaleAbs(prod,alpha=1/255.)
def make(start,end):
    dst=partfile(start)
    if dst.exists():return
    then=time.time()
    with tempfile.TemporaryDirectory(dir='/content') as folder:
        data=P(folder)/'baseline.yuv';fresh=P(folder)/'fresh.yuv'
        count=end-start
        print('WINDOW',start,end,flush=True)
        original_yuv(start,end,data)
        base=np.memmap(data,'u1','r+',shape=(count,BYTES))
        for a,z in shots:
            if not start<=a<end:continue
            layout=json.loads(P(f'crop{a}.json').read_bytes()) if (a,z) in distant else None
            color(a,z,layout,fresh)
            new=np.memmap(fresh,'u1','r',shape=(z-a,BYTES))
            for n in range(a,z):
                if layout:paste(base[n-start],new[n-a],layout[str(n)])
                else:base[n-start]=new[n-a]
            del new
            print('POST',a,z,round(time.time()-then,1),flush=True)
        base.flush();del base
        temp=P('building-'+dst.name)
        opts=['superfast' if v=='fast' else v for v in standard]
        ff('-y','-f','rawvideo','-pixel_format','yuv420p','-s','1920x816','-r',24,'-i',data,
           '-vf','setsar=0','-an',*opts,'-refs',2,'-x264-params','chroma-qp-offset=-2','-crf',15,temp)
        assert idr_info(temp)==idr_info(src)
        with av.open(str(temp)) as c:
            assert c.streams.video[0].frames==count
        call('ffmpeg','-hide_banner','-loglevel','error','-xerror','-hwaccel','cuda','-hwaccel_output_format','cuda','-i',temp,'-map','0:v:0','-f','null','-')
        temp.replace(dst)
        print('CLOSED',start,end,round(time.time()-then,1),film.digest(dst),flush=True)
def ready(a,b):
    return all(files_ok(i,j) for i,j in shots if a<=i<b)
if __name__=='__main__':
    started=time.monotonic()
    assert src.is_file() and src.stat().st_size==1595432631
    while any(not partfile(a).is_file() for a in intervals):
        for a,b in intervals.items():
            if not partfile(a).is_file() and ready(a,b):make(a,b)
        if time.monotonic()-started>11200:raise TimeoutError()
        time.sleep(8)
    print('WINDOWS COMPLETE',flush=True)
