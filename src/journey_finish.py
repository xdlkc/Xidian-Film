"""Grade the continuous camera take. The grade, title plates and music stay separate."""
from pathlib import Path
import sys,os,subprocess,tempfile
import imageio_ffmpeg
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,os.environ.get('FILM_TOOLS',str(Path.home()/'.codex/skills/colab-blender-film/scripts')))
import film
work=root/'long'
out=root/'output'
plates=root/'build'
doc=film.read_timeline(work/'timeline.json')
total=film.total(doc)
fps=doc['fps']
clean=work/'长安光影-漫游无字幕版.mp4'
movie=out/'长安光影-连续漫游版.mp4'
mobile=out/'长安光影-漫游轻量版.mp4'
poster=out/'西电南校区-漫游版封面.jpg'
opening=plates/'opening.png'
closing=plates/'close.png'
grade="eq=contrast=1.036:saturation=1.072:gamma=0.985,vignette=angle=PI/10:eval=init"
def ff(*args):
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-nostdin','-xerror','-n',*map(str,args)],check=True)
def filters(n):
 # Starting the end sequence at n-132 gives the title 3 s at full opacity.
 return ';'.join([
  f"[0:v]hqdn3d=1.35:1.2:2.3:1.8,{grade}[main]",
  "[1:v]format=rgba,fade=in:s=12:n=18:alpha=1,fade=out:s=118:n=24:alpha=1[loc]",
  "[main][loc]overlay=shortest=1:enable='between(n,11,143)'[hero]",
  f"color=color=0x061728@0.67:s=1920x816:r=24,format=yuva420p,fade=in:s={n-132}:n=36:alpha=1[dark]",
  f"[hero][dark]overlay=shortest=1:enable='gte(n,{n-132})'[evening]",
  f"[2:v]format=rgba,fade=in:s={n-117}:n=23:alpha=1,fade=out:s={n-22}:n=19:alpha=1,split=2[title][credit]",
  "[title]crop=iw:590:0:0[headline]",
  "[credit]crop=iw:226:0:590[map]",
  f"[evening][headline]overlay=y=-124:shortest=1:enable='gte(n,{n-117})'[name]",
  f"[name][map]overlay=y=590:shortest=1:enable='gte(n,{n-117})',fade=t=out:s={n-19}:n=18:color=0x050d16,format=yuv420p[final]"])
def overlay(src,n):
 return ['-i',src,'-loop',1,'-framerate',fps,'-i',opening,'-loop',1,'-framerate',fps,
         '-i',closing,'-filter_complex',filters(n),'-map','[final]']
def proof():
 # Test the actual title timing before the complete master is available.
 initial=next((work/'build'/'clips').glob('esplanade-*.mp4'))
 last=next((work/'build'/'previews').glob('dusk-*/001872.png'))
 with tempfile.TemporaryDirectory(dir=work/'build') as tmp:
  demo=Path(tmp)/'bookends.mp4'
  ff('-i',initial,'-loop',1,'-framerate',fps,'-i',last,'-filter_complex',
     '[1:v]scale=1920:816:flags=lanczos,format=yuv420p[ed];[0:v][ed]concat=n=2:v=1:a=0[demo]',
     '-map','[demo]','-frames:v',288,'-c:v','libx264','-preset','veryfast','-crf',15,demo)
  ff(*overlay(demo,288),'-c:v','libx264','-crf',15,'-preset','veryfast',work/'build'/'titles-mix.mp4')
def cover():
 ff('-i',plates/'journey39.png','-i',plates/'opening2x.png','-filter_complex',
    f"[0:v]format=yuv444p,{grade}[bg];[bg][1:v]overlay=format=yuv444",'-frames:v',1,'-q:v',1,poster)
def master():
 assert total==1872 and fps==24
 if not clean.exists():film.assemble(work,doc,clean)
 else:film.validate(clean,doc,total,master=True)
 settings=['-map_metadata','0','-map_chapters','0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-movflags','+faststart','-c:a','copy',
           '-metadata','comment=Original 3D animation | Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright']
 # Keep partially encoded files out of the delivery directory.
 with tempfile.TemporaryDirectory(dir=out) as tmp:
  for dst,args,layout in [
   (movie,[*overlay(clean,total),'-map','0:a:0',*settings,'-preset','fast','-crf',15],doc),
   (mobile,['-i',movie,'-map','0:v:0','-map','0:a:0','-vf','scale=1280:544:flags=lanczos,format=yuv420p',*settings,'-preset','fast','-crf',21],dict(doc,width=1280,height=544))]:
   candidate=Path(tmp)/dst.name
   if not dst.exists():
    ff(*args,candidate)
    film.validate(candidate,layout,total,master=True)
    os.link(candidate,dst)
    print('Saved',dst)
   else:
    film.validate(dst,layout,total,master=True)
if __name__=='__main__':
 if 'proof' in sys.argv:proof()
 elif 'poster' in sys.argv:cover()
 else:master()
