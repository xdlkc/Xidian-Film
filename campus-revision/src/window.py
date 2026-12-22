"""Prepare one independent H.264 window using original decoded frames at its ends."""
from assemble import *
from finish_gate import grade
import time
from schedule import primary
os.nice(6)
def encode(start,end,parts,dest,source=src,check=True):
    assert start%250==0
    n=end-start
    inputs=['-ss',f'{start/24:.9f}','-i',str(source)]
    filters=[];pieces=[];total=0;prev=start;lookup={}
    for j,(a,b) in enumerate(parts,1):
        if prev<a:pieces.append(('hold',prev,a))
        pieces.append(('scene',a,b))
        prev=b
        inputs+=['-framerate',24,'-start_number',a+1,'-i','frames/f%04d.bmp']
        lookup[a]=j
    if prev<end:pieces.append(('hold',prev,end))
    cnt=sum(k=='hold' for k,a,b in pieces)
    if cnt>1:filters.append(f'[0:v]split={cnt}'+''.join(f'[keep{j}]' for j in range(cnt)))
    k0=0
    for i,(kind,a,b) in enumerate(pieces):
        assert b>a
        total+=b-a
        if kind=='hold':
            tag='[0:v]' if cnt==1 else f'[keep{k0}]';k0+=1
            filters.append(f'{tag}trim=start_frame={a-start}:end_frame={b-start},settb=1/24,setpts=N,setsar=0,format=yuv420p[p{i}]')
        else:
            filters.append(f'[{lookup[a]}:v]trim=end_frame={b-a},settb=1/24,setpts=N,setsar=0,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,hqdn3d=1.35:1.2:2.3:1.8,{grade},format=yuv420p[p{i}]')
    assert total==n
    filters.append(''.join(f'[p{i}]' for i in range(len(pieces)))+f'concat=n={len(pieces)}:v=1:a=0,format=yuv420p[out]')
    print('Grade',start,end,pieces,flush=True)
    tmp=P('staging-'+dest.name)
    ff('-y',*inputs,'-filter_complex',';'.join(filters),'-map','[out]','-map_metadata',-1,'-map_chapters',-1,
        '-frames:v',n,'-r',24,*standard,'-crf',15,'-an',tmp)
    assert idr_info(tmp)==idr_info(source),[idr_info(tmp),idr_info(source)]
    if check:film.validate(tmp,cfg,n)
    tmp.rename(dest)
    print('WINDOW READY',start,end,film.digest(dest),flush=True)
def go(start):
    end=intervals[start]
    parts=[(a,b) for a,b in shots if a>=start and b<=end]
    assert parts
    for a,b in parts:
        for i in range(a,b):
            p=P(f'frames/f{i+1:04d}.bmp')
            assert p.exists() and p.stat().st_size>=1920*816*3,i
    dest=partfile(start)
    if not dest.exists():encode(start,end,parts,dest)
if __name__=='__main__':
    if sys.argv[1]=='test':
        encode(4000,4046,[(4032,4043)],P('trial.mp4'),P('look.mp4'))
    else:
        for start in map(int,sys.argv[1:]):go(start)
