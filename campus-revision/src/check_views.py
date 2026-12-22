"""Sample the exact projected areas of the East Gate release, including distant sightings."""
from finish_gate import *
import numpy as np,os,shutil
os.nice(4)
sight=json.loads(P('projected.json').read_bytes())
def pick(table,lo,hi):
    group=[]
    nums=[int(i) for i in table if lo<=int(i)<hi]
    for rng in np.split(nums,np.where(np.diff(nums)>2)[0]+1):
        if len(rng)==0:continue
        for chunk in np.array_split(rng,1+(len(rng)-1)//83):
            n=max(chunk,key=lambda j:table[str(j)][2])
            group.append(int(n))
    return group
def contact(lo,hi,tag):
    picks=[]
    keys=['fast','activity','swim','north','research','west']
    for key in keys:
        table=sight[key]
        for i in pick(table,lo,hi):
            a,z,d=table[str(i)]
            picks.append((key,i,a,z,d))
    picks.sort(key=lambda tup:tup[1])
    if not picks:return
    board=Image.new('RGB',(4*375,((len(picks)+3)//4)*178),'#141719')
    def stamp(im,row,xy):
        key,i,a,z,d=row
        x,y=(np.array(a)+z)//2
        ox=int(min(1920-370,max(0,x-185)));oy=int(min(816-154,max(0,y-77)))
        crop=im.crop((ox,oy,ox+370,oy+154))
        dr=ImageDraw.Draw(crop)
        dr.rectangle((a[0]-ox-4,a[1]-oy-4,z[0]-ox+4,z[1]-oy+4),outline='#ffbe55',width=1)
        board.paste(crop,xy)
        ImageDraw.Draw(board).text((xy[0]+5,xy[1]+155),f'{key.upper()}   #{i}  {i/24:.1f}s   {d}px',fill='white')
    import subprocess as sp
    source='original.mp4' if P('original.mp4').exists() else 'look.mp4'
    wanted=sorted(set(row[1] for row in picks))
    first=(min(wanted)//250)*250
    args=['ffmpeg','-loglevel','error','-hwaccel','cuda','-hwaccel_output_format','cuda','-ss',str(first/24),'-i',source,'-map','0:v:0','-vf',
          "select='"+'+'.join('eq(n,'+str(i-first)+')' for i in wanted)+"',hwdownload,format=nv12",
          '-frames:v',str(len(wanted)),'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
    child=sp.Popen(args,stdout=sp.PIPE)
    for i in wanted:
        data=child.stdout.read(1920*816*3)
        if len(data)!=1920*816*3:break
        im=Image.frombytes('RGB',(1920,816),data)
        for jj,row in enumerate(picks):
            if row[1]==i:stamp(im,row,(375*(jj%4),178*(jj//4)))
        print('Frame',i,flush=True)
        prev=i
    child.wait()
    board.save(tag+'.jpg',quality=92)
    print(tag,len(picks),'until',prev)
for arg in sys.argv[1:]:
    a,z,label=arg.split('-');contact(int(a),int(z),label)
