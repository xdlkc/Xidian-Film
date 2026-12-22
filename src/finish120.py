"""Grade the continuous camera take. The grade, title plates and music stay separate."""
from pathlib import Path
import sys,os,subprocess,tempfile
import imageio_ffmpeg
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,os.environ.get('FILM_TOOLS',str(Path.home()/'.codex/skills/colab-blender-film/scripts')))
import film
work=root/'tour'
out=root/'output'
plates=root/'build'
doc=film.read_timeline(work/'timeline.json')
total=film.total(doc)
fps=doc['fps']
clean=work/'长安光影-两分钟无字幕版.mp4'
movie=out/'长安光影-南校区两分钟版.mp4'
mobile=out/'长安光影-两分钟轻量版.mp4'
poster=out/'西电南校区-两分钟版封面.jpg'
captions=work/'建筑导览.srt'
opening=plates/'opening.png'
closing=plates/'close.png'
grade="eq=contrast=1.036:saturation=1.072:gamma=0.985,vignette=angle=PI/10:eval=init"
def ff(*args):
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-nostdin','-xerror','-n',*map(str,args)],check=True)
def filters(n):
 # Starting the end sequence at n-132 gives the title 3 s at full opacity.
 return ';'.join([
  f"[0:v]hqdn3d=1.35:1.2:2.3:1.8,{grade}[main]",
  "[1:v]format=rgba,fade=in:s=315:n=20:alpha=1,fade=out:s=425:n=25:alpha=1[loc]",
  "[main][loc]overlay=shortest=1:enable='between(n,312,455)'[hero]",
  f"color=color=0x061728@0.67:s=1920x816:r=24,format=yuva420p,fade=in:s={n-132}:n=36:alpha=1[dark]",
  f"[hero][dark]overlay=shortest=1:enable='gte(n,{n-132})'[evening]",
  f"[2:v]format=rgba,fade=in:s={n-117}:n=23:alpha=1,fade=out:s={n-22}:n=19:alpha=1,split=2[title][credit]",
  "[title]crop=iw:590:0:0[headline]",
  "[credit]crop=iw:226:0:590[map]",
  f"[evening][headline]overlay=y=-124:shortest=1:enable='gte(n,{n-117})'[name]",
  f"[name][map]overlay=y=590:shortest=1:enable='gte(n,{n-117})',fade=t=out:s={n-19}:n=18:color=0x050d16,format=yuv420p[final]"])
def overlay(src,n):
 return ['-i',src,'-loop',1,'-framerate',fps,'-i',opening,'-loop',1,'-framerate',fps,
         '-i',closing,'-i',captions,'-filter_complex',filters(n),'-map','[final]']
def proof():
 # Try both fades early, using a 25-second local proxy. Chapter boundaries
 # in the full-length film will never cut between these images.
 with tempfile.TemporaryDirectory(dir=work/'build') as tmp:
  demo=Path(tmp)/'bookends.mp4'
  square=next((work/'build'/'previews').glob('square-*/000360.png'))
  last=next((work/'build'/'previews').glob('dusk-*/002880.png'))
  ff('-loop',1,'-framerate',fps,'-t',19,'-i',square,'-loop',1,'-framerate',fps,'-t',6,'-i',last,
     '-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0,scale=1920:816,format=yuv420p[demo]',
     '-map','[demo]','-frames:v',600,'-c:v','libx264','-preset','veryfast','-crf',17,demo)
  ff(*overlay(demo,600),'-t',25,'-map','3:s:0',*soft,'-c:v','libx264','-crf',16,
     '-preset','veryfast','-frames:v',600,work/'build'/'titles-mix.mp4')
  optional_guide(work/'build'/'titles-mix.mp4')
soft=['-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=建筑导览',
      '-disposition:s:0','0']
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
def guide_check(path):
 report=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-i',str(path),
   '-map','0:s:0','-f','srt','-'],capture_output=True,check=True,text=True)
 track,=[l for l in report.stderr.split('Output #')[0].splitlines() if 'Subtitle: mov_text' in l]
 assert '(zho)' in track and '(default)' not in track and '(forced)' not in track
 assert report.stdout.strip()==captions.read_text().strip()
 print('Guide matches all source cues, optional',path.name)
def cover():
 ff('-i',plates/'tourposter390.png','-i',plates/'opening2x.png','-filter_complex',
    f"[0:v]format=yuv444p,{grade}[bg];[bg][1:v]overlay=format=yuv444",'-frames:v',1,'-q:v',1,poster)
def master():
 assert total==2880 and fps==24
 if not clean.exists():film.assemble(work,doc,clean)
 else:film.validate(clean,doc,total,master=True)
 settings=['-map_metadata','0','-map_chapters','0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-movflags','+faststart','-c:a','copy',
           '-metadata','comment=Original 3D animation | Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright']
 # Keep partially encoded files out of the delivery directory.
 with tempfile.TemporaryDirectory(dir=out) as tmp:
  for dst,args,layout in [
   (movie,[*overlay(clean,total),'-map','0:a:0','-map','3:s:0',*soft,*settings,'-preset','fast','-crf',15],doc),
   (mobile,['-i',movie,'-map','0:v:0','-map','0:a:0','-map','0:s:0',*soft,'-vf','scale=1280:544:flags=lanczos,format=yuv420p',*settings,'-preset','fast','-crf',21],dict(doc,width=1280,height=544))]:
   candidate=Path(tmp)/dst.name
   if not dst.exists():
    ff(*args,candidate)
    optional_guide(candidate)
    guide_check(candidate)
    film.validate(candidate,layout,total,master=True)
    os.link(candidate,dst)
    print('Saved',dst)
   else:
    guide_check(dst)
    film.validate(dst,layout,total,master=True)
if __name__=='__main__':
 if 'proof' in sys.argv:proof()
 elif 'poster' in sys.argv:cover()
 else:master()
