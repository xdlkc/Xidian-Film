"""Grade the continuous camera take. The grade, title plates and music stay separate."""
from pathlib import Path
import sys,os,subprocess,tempfile
import imageio_ffmpeg
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,os.environ.get('FILM_TOOLS',str(root/'build/toolkit')))
import film
work=root
out=root
plates=root/'build'
doc=film.read_timeline(work/'timeline.json')
total=film.total(doc)
fps=doc['fps']
movie=out/'长安光影-南校区全景漫游.mp4'
mobile=out/'长安光影-全景漫游轻量版.mp4'
poster=out/'西电南校区-全景漫游封面.jpg'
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
  "[1:v]format=rgba,fade=in:s=14:n=21:alpha=1,fade=out:s=107:n=25:alpha=1[loc]",
  "[main][loc]overlay=shortest=1:enable='between(n,13,135)'[hero]",
  f"color=color=0x061728@0.67:s=1920x816:r=24,format=yuva420p,fade=in:s={n-132}:n=36:alpha=1[dark]",
  f"[hero][dark]overlay=shortest=1:enable='gte(n,{n-132})'[evening]",
  f"[2:v]format=rgba,fade=in:s={n-117}:n=23:alpha=1,fade=out:s={n-22}:n=19:alpha=1,split=2[title][credit]",
  "[title]crop=iw:590:0:0[headline]",
  "[credit]crop=iw:226:0:590[map]",
  f"[evening][headline]overlay=y=-124:shortest=1:enable='gte(n,{n-117})'[name]",
  f"[name][map]overlay=y=590:shortest=1:enable='gte(n,{n-117})',fade=t=out:s={n-19}:n=18:color=0x050d16,format=yuv420p[final]"])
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
def guide_check(path,source=captions):
 report=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-i',str(path),
   '-map','0:s:0','-f','srt','-'],capture_output=True,check=True,text=True)
 track,=[l for l in report.stderr.split('Output #')[0].splitlines() if 'Subtitle: mov_text' in l]
 assert '(zho)' in track and '(default)' not in track and '(forced)' not in track
 assert report.stdout.strip()==source.read_text().strip()
 print('Guide matches all source cues, optional',path.name)
import guide
def stream_table(layout,folder):
 listing=work/'build'/'clips'/'assembly.ffconcat'
 meta=folder/'chapters.ffmetadata'
 lines=['ffconcat version 1.0']
 markers=[';FFMETADATA1']
 h=film.digest(work/layout['shots'][0]['blend'])
 for first,end,sh in film.cuts(layout):
  key=film.recipe(layout,sh,h)
  clip=film.clip(work,sh,key)
  assert film.cached(clip,layout,sh,key),sh['id']
  lines.extend([f"file '{clip.name}'",f"duration {(end-first)/fps:.9f}"])
  markers.extend(['[CHAPTER]',f'TIMEBASE=1/{fps}',f'START={first}',f'END={end}','title='+film.escape(sh['title'])])
 listing.write_text('\n'.join(lines)+'\n')
 meta.write_text('\n'.join(markers)+'\n')
 return listing,meta
settings=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-movflags','+faststart','-metadata','comment=Original 3D animation | Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright']
def produce(k=66):
 short=k<len(doc['shots'])
 assert 1<=k<=len(doc['shots'])
 dst=work/f'东门-{6*k}秒预览.mp4' if short else movie
 if k==33:dst=work/"build/全景漫游-上半程预览.mp4"
 layout=dict(doc,shots=doc['shots'][:k])
 n=film.total(layout)
 duration=n/fps
 score=film.score(work,layout)
 with tempfile.TemporaryDirectory(dir=work/'build') as temp:
  temp=Path(temp)
  sub=temp/'guide.srt' if short else captions
  if short:guide.save(sub,duration)
  if dst.exists():
   guide_check(dst,sub);film.validate(dst,dict(layout,width=1280,height=544) if short else layout,n,True);return
  listing,markers=stream_table(layout,temp)
  f=filters(n)
  sound=f'atrim=duration={duration},aresample=48000'
  if short:
   f=f.split(';color=')[0]+f';[hero]scale=1280:544:flags=lanczos,fade=out:s={n-15}:n=14,format=yuv420p[final]'
   layout=dict(layout,width=1280,height=544)
   sound+=f',afade=out:st={duration-1.25}:d=1.25'
  candidate=temp/dst.name
  ff('-f','concat','-safe',1,'-i',listing,'-loop',1,'-framerate',24,'-i',opening,
     '-loop',1,'-framerate',24,'-i',closing,'-i',sub,'-i',score,'-f','ffmetadata','-i',markers,
     '-filter_complex',f,'-map','[final]','-map','4:a:0','-map','3:s:0','-map_chapters',5,
     '-metadata','title=长安光影  |  南校区上半程' if k==33 else 'title=东门  |  西安电子科技大学南校区' if short else 'title='+doc['title'],
     *soft,*settings,'-preset','fast','-crf',18 if short else 15,
     '-af',sound,'-c:a','aac','-b:a','256k','-t',duration,candidate)
  optional_guide(candidate);guide_check(candidate,sub)
  film.validate(candidate,layout,n,True)
  os.link(candidate,dst)
  print('Saved',dst)
def phone():
 layout=dict(doc,width=1280,height=544)
 if mobile.exists():
  guide_check(mobile);film.validate(mobile,layout,total,True);return
 with tempfile.TemporaryDirectory(dir=work/'build') as folder:
  candidate=Path(folder)/mobile.name
  ff('-i',movie,'-map','0:v:0','-map','0:a:0','-map','0:s:0','-map_metadata',0,'-map_chapters',0,
     *soft,'-vf','scale=1280:544:flags=lanczos,format=yuv420p',*settings,'-c:a','copy','-preset','fast','-crf',22,candidate)
  optional_guide(candidate);guide_check(candidate)
  film.validate(candidate,layout,total,True)
  os.link(candidate,mobile)
  print('Saved',mobile)
if __name__=='__main__':
 if 'phone' in sys.argv:phone()
 elif len(sys.argv)>1:produce(int(sys.argv[1]))
 else:produce();phone()
