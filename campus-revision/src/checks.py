"""Validate decoded frame order and inspect all edit points on the hosted runtime."""
from assemble import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import review
cuts=sorted({i for pair in list(intervals.items())+shots for i in pair if i})
font=ImageFont.load_default(size=14)
def sheet(images,labels,w,h,cols,name):
    row=h+25
    out=Image.new('RGB',(cols*(w+4)+4,((len(images)+cols-1)//cols)*row+4),'#121c24')
    draw=ImageDraw.Draw(out)
    for i,(im,label) in enumerate(zip(images,labels)):
        x=4+i%cols*(w+4);y=4+i//cols*row
        out.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+3,y+h+2),label,fill='#f6eedd',font=font)
    out.save(name,quality=94,subsampling=0)
def timecode(f):
    return '%02d:%02d.%02d'%(f//1440,(f//24)%60,f%24)
def audit():
    cmd=['ffmpeg','-hwaccel','cuda','-hwaccel_output_format','cuda','-loglevel','error','-xerror','-i',str(master),'-map','0:v:0',
        '-vf','scale_cuda=w=224:h=96:format=nv12,hwdownload,format=nv12,format=gray','-fps_mode','passthrough','-f','rawvideo','-']
    a=np.frombuffer(subprocess.check_output(cmd),dtype=np.uint8).reshape(-1,96,224)
    assert len(a)==N
    a.tofile('luma.work')
    P('luma.work').replace('master.luma')
    d=np.concatenate([np.abs(np.diff(a[i:i+121].astype(np.int16),axis=0)).mean(axis=(1,2))
                      for i in range(0,N-1,120)])
    assert len(d)==N-1
    score={}
    for i in cuts:
        ref=np.median(d[i-12:i+11])
        score[i]=[round(float(d[i-1]),3),round(float(ref),3),round(float(d[i-1]/max(ref,1.e-8)),3)]
    stats=dict(joins=score,largest=round(float(d.max()),3),largest_at=int(d.argmax()+1),
               high=(np.where(d>30)[0]+1).tolist(),duplicates=(np.where(d==0)[0]+1).tolist())
    P('motion.json').write_text(json.dumps(stats,indent=2))
    print('MOTION',stats,flush=True)
def extract_chapters(doc,movie,numbers,folder):
    # The stock 66-chapter filter exceeds FFmpeg's expression depth.
    # All chapters are 144 frames long. A periodic filter gives the exact
    # same grid with four extra end-cap samples, which we discard.
    assert all(s['frames']==144 for s in doc['shots'])
    offsets=sorted(set(n%144 for n in numbers))
    actual=[n for n in range(film.total(doc)) if n%144 in offsets]
    assert set(numbers)<=set(actual)
    pick='+'.join(f'eq(mod(n,144),{i})' for i in offsets)
    filters=(f"setpts=PTS-STARTPTS,settb=1/{doc['fps']},showinfo=checksum=0,"
             f"select='{pick}',hwdownload,format=nv12,scale=400:400:force_original_aspect_ratio=decrease:"
             "force_divisible_by=2,setsar=1,format=rgb24")
    cmd=['ffmpeg','-hide_banner','-nostdin','-nostats','-xerror','-hwaccel','cuda',
         '-hwaccel_output_format','cuda','-i',str(movie),'-map','0:v:0','-vf',filters,
         '-fps_mode','passthrough','-start_number','0',str(folder/'%06d.png')]
    proc=subprocess.run(cmd,capture_output=True,text=True)
    if proc.returncode:raise RuntimeError(proc.stderr[-1500:])
    log=proc.stderr
    review.check_grid(doc,log)
    files=sorted(folder.glob('*.png'))
    assert len(actual)==len(files)
    return {n:files[i] for i,n in enumerate(actual) if n in numbers}
def allshots():
    review.extract=extract_chapters
    dest=P('cut-review')
    if not dest.is_dir():review.inspect(cfg,master,dest)
    report=json.loads((dest/'index.json').read_text())
    assert report['sha256']==film.digest(master)
    tiles=[];labels=[]
    for panel in report['panels']:
        if not panel['file'].startswith('shots-'):continue
        im=Image.open(dest/panel['file'])
        for row,frames in enumerate(panel['frames']):
            tiles.append(im.crop((404,row*174,804,row*174+170)))
            labels.append(timecode(frames[1])+'   '+panel['shots'][row])
    assert len(tiles)==66
    sheet(tiles,labels,264,112,6,'journey.jpg')
    print('Panorama 66 chapters, 65 boundaries, 9504 decoded timestamps checked')
if __name__=='__main__':
    for task in sys.argv[1:] or ['audit','allshots']:
        {'audit':audit,'allshots':allshots}[task]()
    print('CHECKS COMPLETE')
