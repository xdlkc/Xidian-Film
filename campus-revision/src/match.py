from assemble import *
from checks import sheet,timecode
from PIL import Image,ImageDraw
import numpy as np,os
os.nice(6)
def picks(path,numbers,w=1920,h=816,start=0,original=False):
    result={}
    for k in range(0,len(numbers),70):
        todo=sorted(numbers[k:k+70])
        lo=max(start,(todo[0]-start)//250*250+start)
        filters="select='"+'+'.join('eq(n,'+str(i-lo)+')' for i in todo)+"',hwdownload,format=nv12"
        if w!=1920 or h!=816:filters+=f',scale={w}:{h}:flags=lanczos:in_color_matrix=bt709'
        else:filters+=',scale=in_color_matrix=bt709'
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-xerror','-hwaccel','cuda','-hwaccel_output_format','cuda','-ss',f'{(lo-start)/24:.9f}',
        '-i',str(path),'-map','0:v:0','-vf',filters,'-frames:v',str(len(todo)),'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-']
        proc=subprocess.Popen(cmd,stdout=subprocess.PIPE)
        with proc.stdout as pipe:
            for i in todo:
                pixels=pipe.read(w*h*3);assert len(pixels)==w*h*3,(i,len(pixels))
                result[i]=Image.frombytes('RGB',(w,h),pixels)
        assert proc.wait()==0
    return result
times=[2352,4176,4356,5484,5904,8346,8892]
def comparison():
    old=picks(src,times,800,340);new=picks(master,times,800,340)
    ims=[];labels=[]
    for i in times:
        ims+=[old[i],new[i]];labels+=[timecode(i)+'    Before',timecode(i)+'    Revised']
    sheet(ims,labels,800,340,2,'compare.jpg')
    print('BEFORE AND AFTER',times,flush=True)
def farviews():
    centers=[2057,3153,3351,3401,3541,3955,4692,5038,6960,7029,7100,7212,7333,8121,8549]
    keys='north fast activity fast fast activity swim activity activity fast fast activity fast research swim'.split()
    table=json.loads(P('projected.json').read_text())
    old=picks(src,centers);new=picks(master,centers)
    ims=[];labels=[]
    for i,key in zip(centers,keys):
        a,z,d=table[key][str(i)]
        x,y=(np.array(a)+z)//2
        x=int(min(max(265,x),1920-265));y=int(min(max(y,107),816-107))
        area=(x-265,y-107,x+265,y+107)
        ims+=[old[i].crop(area),new[i].crop(area)];labels+=[f'{timecode(i)}   {key}   Before',f'{timecode(i)}   Revised']
    sheet(ims[:16],labels[:16],530,214,2,'nearfar.jpg')
    sheet(ims[16:],labels[16:],530,214,2,'returnfar.jpg')
    print('DISTANT',centers,flush=True)
def contact():
    values=[(i+j) for i in times for j in [-10,-5,0,5,10]]
    samples=picks(master,values,320,136)
    sheet([samples[i] for i in values],[timecode(i) for i in values],320,136,5,'motionstrip.jpg')
    print('MOTION STRIPS',len(samples),flush=True)
def joined():
    cuts=sorted({i for r in list(intervals.items())+shots for i in r})
    vals=sorted({i+d for i in cuts for d in (-6,-1,0,6)})
    frames=picks(master,vals,336,142)
    for n,i in enumerate(range(0,len(cuts),10)):
        sample=[j+d for j in cuts[i:i+10] for d in (-6,-1,0,6)]
        sheet([frames[k] for k in sample],[timecode(k) for k in sample],336,142,4,f'edges{n}.jpg')
    print('ALL SEAMS',len(cuts),flush=True)
def first():
    nums=[4043,4176,4356,4478,4601]
    old=picks(src,nums,654,278)
    ims=[];labels=[]
    for i in nums:
        ims+=[old[i],Image.open(f"frames/f{i+1:04d}.bmp").resize((654,278))]
        labels+=[timecode(i)+'    Before',timecode(i)+'    Cycles']
    sheet(ims,labels,654,278,2,'fastraw.jpg')
def lightcheck():
    import review
    assert phone.is_file() and master.is_file()
    cmd=['ffmpeg','-hide_banner','-nostats','-nostdin','-xerror','-hwaccel','cuda','-hwaccel_output_format','cuda',
        '-i',str(phone),'-map','0:v:0','-vf','settb=1/24,showinfo=checksum=0,scale_cuda=w=224:h=96:format=nv12,hwdownload,format=nv12,format=gray',
        '-fps_mode','passthrough','-f','rawvideo','-']
    cp=subprocess.run(cmd,capture_output=True)
    if cp.returncode:raise RuntimeError(cp.stderr[-1000:])
    review.check_grid(cfg,cp.stderr.decode(errors='replace'))
    lite=np.frombuffer(cp.stdout,dtype=np.uint8).reshape(-1,96,224)
    assert len(lite)==N
    main=np.memmap('master.luma',dtype=np.uint8,mode='r',shape=lite.shape)
    error=np.concatenate([np.abs(lite[i:i+120].astype(np.int16)-main[i:i+120]).mean(axis=(1,2)) for i in range(0,N,120)])
    report=dict(frames=N,grid='24 fps',method='mean absolute difference of 8-bit luminance at 224 x 96',
                mean=float(error.mean()),peak=float(error.max()),peak_frame=int(error.argmax()),above_12=np.where(error>12)[0].tolist())
    P('mobile-audit.json').write_text(json.dumps(report,indent=2))
    print("Mobile",report,flush=True)
    assert not report['above_12']
    times=[576,5484,5904]
    large=picks(master,times,1280,544)
    small=picks(phone,times,1280,544)
    # Same field of view at the mobile film's pixel size, with tight crops around the signs.
    areas=[(330,50,950,490),(0,40,620,480),(0,40,620,480)]
    images=[];labels=[]
    for i,area in zip(times,areas):
        images.extend([large[i].crop(area),small[i].crop(area)])
        labels.extend([timecode(i)+'   Master  /  at 1280',timecode(i)+'   Mobile  /  actual pixels'])
    sheet(images,labels,620,440,2,'legibility.jpg')
    print('MOBILE OK',flush=True)
if __name__=='__main__':
    for task in sys.argv[1:] or ['comparison','contact','farviews','joined','lightcheck']:
        globals()[task]()
    print('COMPARISONS COMPLETE')
