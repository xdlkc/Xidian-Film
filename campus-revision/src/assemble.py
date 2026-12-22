"""Replace complete closed H.264 groups, then copy the original tracks. Colab only."""
import sys,subprocess,hashlib,json,re,os,contextlib
from pathlib import Path as P
import imageio_ffmpeg,av
from finish_gate import film,ff,standard,idr_info
film.require_colab()
src=P('original.mp4')
cfg=film.read_timeline(P('timeline.json'))
N=film.total(cfg)
assert N==9504 and cfg['fps']==24
master=P('master.mp4')
phone=P('phone.mp4')
from schedule import intervals, shots
replaced=sum(b-a for a,b in intervals.items())
original_hash='3a60c06c640c9ccc6116a9d99aeddf1975942f7d991592d675767ee383ace3bf'
def join():
    if not src.exists():
        tmp=P('source.tmp')
        with tmp.open('wb') as dst:
            for n in range(127):
                dst.write(P(f'/cinema_{n:04}').read_bytes())
        assert film.digest(tmp)==original_hash
        tmp.rename(src)
    assert film.digest(src)==original_hash
    print('Original verified',src.stat().st_size,'bytes,',idr_info(src),flush=True)
def is_patch(i):
    return any(a<=i<b for a,b in intervals.items())
def packets(c,kind='video'):
    for p in c.demux(getattr(c.streams,kind)[0]):
        if p.dts is not None:yield p
def partfile(a):return P('prime.mp4' if a==0 else f'part{a}.mp4')
def splice(original,output,groups,n):
    ref=idr_info(original)
    tick=int(1/ref[0]/cfg['fps'])
    assert ref[0]*tick*cfg['fps']==1
    with contextlib.ExitStack() as stack:
        orig=stack.enter_context(av.open(str(original)))
        dest=stack.enter_context(av.open(str(output),'w'))
        v=dest.add_stream_from_template(orig.streams.video[0])
        v.time_base=ref[0]
        seen=set()
        piece=None
        for i,p in enumerate(packets(orig)):
            if i==n:break
            if i in groups:
                assert p.is_keyframe and p.pts==i*tick
                path=partfile(i)
                assert idr_info(path)==ref,(path,ref,idr_info(path))
                piece=packets(stack.enter_context(av.open(str(path))))
                start=i
                stop=groups[start]
                print('Replacing',i,stop,path,flush=True)
            if piece is not None:
                rp=next(piece)
                assert rp.time_base==p.time_base and rp.duration==p.duration==tick
                rp.pts+=tick*start
                rp.dts+=tick*start
                assert rp.dts==p.dts and tick*start<=rp.pts<tick*stop
                if i==start:assert rp.is_keyframe and rp.pts==p.pts
                if i+1==stop:
                    assert next(piece,None) is None
                    piece=None
                p=rp
            elif i in groups.values():
                assert p.is_keyframe and p.pts==i*tick
            assert p.dts==(i-2)*tick and p.pts%tick==0
            seen.add(p.pts//tick)
            p.stream=v
            dest.mux(p)
        assert seen==set(range(n))
def signature(pkt):
    return (pkt.pts*pkt.time_base,pkt.dts*pkt.time_base,pkt.duration*pkt.time_base,hashlib.sha256(pkt).digest())
def sound(path):
    h=hashlib.sha256()
    with av.open(str(path)) as inp:
        s=inp.streams.audio[0]
        assert s.rate==48000 and s.channels==2
        count=0
        for packet in packets(inp,'audio'):
            h.update(str((packet.pts,packet.dts,packet.duration,packet.time_base)).encode())
            h.update(packet)
            count+=1
    return [count,h.hexdigest()]
def confirm(path):
    with av.open(str(src)) as old,av.open(str(path)) as new:
        fresh=packets(new)
        unchanged=edited=0
        for i,p in enumerate(packets(old)):
            q=next(fresh)
            if not is_patch(i):
                assert signature(p)==signature(q),i
                unchanged+=1
            else:edited+=1
        assert next(fresh,None) is None and (unchanged,edited)==(N-replaced,replaced)
    print('Outside replaced ranges, packet timestamps and bytes match for all',unchanged,'frames',flush=True)
    return dict(untouched_video_packets=unchanged,replaced_video_packets=edited,blender_frames=sum(b-a for a,b in shots),blender_ranges=shots)
# Reuse the original film's optional Chinese guide track checks.
def optional_guide(path):
 # Our MOV muxer enables the first subtitle track, even with -disposition 0.
 # Touch only the enabled bit in the Chinese sbtl track header. A chapter
 # track with a different handler must stay intact. Timed media never moves.
 def boxes(f,start,end,kind):
  while start<end:
   f.seek(start)
   size=int.from_bytes(f.read(4),'big')
   typ=f.read(4)
   if size==1:size=int.from_bytes(f.read(8),'big')
   if size==0:size=end-start
   assert f.tell()<=start+size<=end
   if typ==kind:yield (f.tell(),start+size)
   start+=size
 with path.open('r+b') as f:
  moov,=boxes(f,0,path.stat().st_size,b'moov')
  targets=[]
  for track in boxes(f,*moov,b'trak'):
   mdia,=boxes(f,*track,b'mdia')
   handler,=boxes(f,*mdia,b'hdlr')
   f.seek(handler[0]+8)
   if f.read(4)!=b'sbtl':continue
   tkhd,=boxes(f,*track,b'tkhd')
   targets.append(tkhd[0]+3)
  pos,=targets
  f.seek(pos);flags=f.read(1)[0]
  if flags&1:
   f.seek(pos);f.write(bytes([flags&~1]))
def guide_check(path,source=P('guide.srt')):
 report=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-i',str(path),
   '-map','0:s:0','-f','srt','-'],capture_output=True,check=True,text=True)
 track,=[l for l in report.stderr.split('Output #')[0].splitlines() if 'Subtitle: mov_text' in l]
 assert '(zho)' in track and '(default)' not in track and '(forced)' not in track
 assert report.stdout.strip()==source.read_text().strip()
 print('Guide matches all source cues, optional',path.name)
soft=['-disposition:s:0','0','-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=建筑导览']
def chapter_titles(path):
    _,log=ff('-i',path,'-map','0:v:0','-t',0,'-c','copy','-f','null','-')
    info=log.split('Stream mapping:')[0].split('Chapters:')[-1]
    return re.findall(r'\btitle\s*:\s*([^\n]+)',info)[:66]
def verify(path,mobile=False):
    optional_guide(path)
    guide_check(path)
    cues=P('guide.srt').read_text().count('-->')
    assert cues==49
    titles=chapter_titles(path)
    assert len(titles)==66 and titles==chapter_titles(src)
    au=sound(path)
    assert au==sound(src)
    print('Verified 66 chapter names & all AAC data with timing',au,flush=True)
    result={} if mobile else confirm(path)
    layout=dict(cfg,width=1280,height=544) if mobile else cfg
    # Same full decode and signal checks via Colab NVDEC. Preserve the software decoder fallback.
    previous=film.ff
    def nvdec(*args):
        cmd=['ffmpeg','-hide_banner','-nostats','-nostdin','-xerror','-hwaccel','cuda',*map(str,args)]
        result=subprocess.run(cmd,capture_output=True,text=True)
        if result.returncode:raise RuntimeError(result.stderr[-800:])
        return result.stdout,result.stderr
    try:
        film.ff=nvdec
        film.validate(path,layout,N,True)
    except (RuntimeError,ValueError) as err:
        print('Using secondary decode path',str(err)[-300:],flush=True)
        film.ff=previous
        film.validate(path,layout,N,True)
    finally:
        film.ff=previous
    result.update(size=path.stat().st_size,width=layout['width'],height=layout['height'],fps=24,
        sha256=film.digest(path),original_sha256=original_hash,frames=N,audio_packets=au[0],
        timed_aac_sha256=au[1],guide_cues=cues,chapters=len(titles),seconds=N/24,packet_ranges=list(intervals.items()))
    return result
def make_master():
    if not master.exists():
        if not P('visual.mp4').exists():
            splice(src,P('visual-check.mp4'),intervals,N)
            P('visual-check.mp4').rename('visual.mp4')
        tmp=P('master-check.mp4')
        ff('-y','-i','visual.mp4','-i',src,'-i','guide.srt','-map','0:v:0','-map','1:a:0','-map','2:s:0',
            '-map_metadata',1,'-map_chapters',1,'-c','copy','-c:s','mov_text',*soft,'-movflags','+faststart',tmp)
        report=verify(tmp)
        P('master.json').write_text(json.dumps(report,indent=2))
        tmp.rename(master)
        print('MASTER VERIFIED',flush=True)
def mobile():
    if not phone.exists():
        tmp=P('phone-check.mp4')
        cmd=['ffmpeg','-hide_banner','-xerror','-loglevel','error','-y','-hwaccel','cuda','-hwaccel_output_format','cuda','-i',master,
            '-map','0:v:0','-map','0:a:0','-map','0:s:0','-map_metadata','0','-map_chapters','0',
            '-vf','scale_cuda=w=1280:h=544:interp_algo=lanczos:format=nv12','-c:v','h264_nvenc','-preset','p6','-profile:v','high',
            '-rc','vbr','-cq','23','-b:v','3600k','-maxrate','5900k','-bufsize','10M','-g','120','-bf','3',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',
            '-c:a','copy','-c:s','copy',*soft,tmp]
        try:
            subprocess.run(cmd,check=True)
            report=verify(tmp,True)
        except (subprocess.CalledProcessError,RuntimeError,AssertionError,ValueError) as err:
            print('Retest with software encoder',str(err)[-280:],flush=True)
            ff('-y','-i',master,'-map','0:v:0','-map','0:a:0','-map','0:s:0',
               '-map_metadata',0,'-map_chapters',0,'-vf','scale=1280:544:flags=lanczos,format=yuv420p',
               *standard,'-crf',22,'-c:a','copy','-c:s','copy',*soft,tmp)
            report=verify(tmp,True)
        P('phone.json').write_text(json.dumps(report,indent=2))
        tmp.rename(phone)
        print('PHONE VERIFIED',flush=True)
if __name__=='__main__':
    for action in sys.argv[1:] or ['join','master','phone']:
        if action=='join':join()
        elif action=='master':make_master()
        elif action=='phone':mobile()
        else:raise ValueError(action)
