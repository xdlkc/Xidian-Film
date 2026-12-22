"""The edit. Keep unlettered clean plate, score and typography separate."""
from pathlib import Path
import sys,json,subprocess,os
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,os.environ.get('FILM_TOOLS',str(Path.home()/'.codex/skills/colab-blender-film/scripts')))
import film
os.chdir(root)
out=root/'output'
doc=film.read_timeline(root/'timeline.json')
clean=out/'长安光影-无字幕版.mp4'
movie=out/'长安光影-西安电子科技大学南校区.mp4'
mobile=out/'长安光影-轻量版.mp4'
cover=out/'西电南校区-封面.jpg'
grade="eq=contrast=1.036:saturation=1.072:gamma=0.985,vignette=angle=PI/10:eval=init"
def ff(*args):
 args=[film.ffmpeg(),'-nostdin','-hide_banner','-loglevel','error','-n',*map(str,args)]
 subprocess.run(args,check=True)
if 'poster' in sys.argv:
 ff('-i','build/poster93.png','-i','build/opening2x.png','-filter_complex',f"[0:v]format=yuv444p,{grade}[bg];[bg][1:v]overlay=format=yuv444",'-frames:v','1','-q:v','1',cover)
 print(cover)
 sys.exit()
if not clean.exists():film.assemble(root,doc,clean)
film.validate(clean,doc,film.total(doc),master=True)
layers=';'.join([
 f"[0:v]hqdn3d=1.35:1.2:2.3:1.8,{grade}[main]",
 "[1:v]format=rgba,fade=in:s=74:n=12:alpha=1,fade=out:s=145:n=13:alpha=1[loc]",
 "[main][loc]overlay=shortest=1:enable='between(n,73,161)'[hero]",
 "color=color=0x061728@0.655:s=1920x816:r=24,format=yuva420p,fade=in:s=724:n=23:alpha=1[dark]",
 "[hero][dark]overlay=shortest=1:enable='gte(n,724)'[evening]",
 "[2:v]format=rgba,fade=in:s=731:n=17:alpha=1,fade=out:s=782:n=10:alpha=1[title]",
 "[evening][title]overlay=shortest=1:enable='gte(n,731)',fade=t=out:s=780:n=12:color=0x050d16,format=yuv420p[final]"])
settings=['-map_metadata','0','-map_chapters','0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-movflags','+faststart','-c:a','copy']
if not movie.exists():
 ff('-i',clean,'-loop',1,'-framerate',24,'-i','build/opening.png','-loop',1,'-framerate',24,'-i','build/close.png','-filter_complex',layers,'-map','[final]','-map','0:a:0',*settings,'-metadata','comment=Original 3D animation | Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright','-preset','fast','-crf',15,movie)
film.validate(movie,doc,film.total(doc),master=True)
if not mobile.exists():
 ff('-i',movie,'-map','0:v:0','-map','0:a:0','-vf','scale=1280:544:flags=lanczos,format=yuv420p',*settings,'-preset','fast','-crf','21',mobile)
film.validate(mobile,dict(doc,width=1280,height=544),film.total(doc),master=True)
print('Saved',movie,mobile)
