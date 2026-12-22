"""Grade the entrance with the existing title and make the 36-second review."""
from pathlib import Path as P
import sys,json,subprocess as sp,hashlib
sys.path.insert(0,str(next(P('/content').glob('film-*/scripts'))))
import film
film.require_colab()
import av
from PIL import Image,ImageDraw
ff=film.ff
grade="eq=contrast=1.036:saturation=1.072:gamma=0.985,vignette=angle=PI/10:eval=init"
colors=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p']
standard=[*colors,'-c:v','libx264','-preset','fast','-movflags','+faststart']
def idr_info(path):
    with av.open(str(path)) as c:
        v=c.streams.video[0]
        return v.time_base, v.codec_context.extradata
def gate():
    cfg=film.read_timeline(P('timeline.json'))
    old=P('head_orig.mp4')
    fresh=P('revised-raw.mp4')
    first=P('prime.mp4')
    assert film.digest('opening.png')=='0052b36d17bc4b69e28e402a3b9221dbac5024861c9f40b7f5754bd0252ccbd4'
    f=f"[0:v]hqdn3d=1.35:1.2:2.3:1.8,{grade}[main];"+(
    "[1:v]format=rgba,fade=in:s=14:n=21:alpha=1,fade=out:s=107:n=25:alpha=1[loc];"
    "[main][loc]overlay=shortest=1:enable='between(n,13,135)',format=yuv420p[hero]")
    if not first.is_file():
        film.validate(fresh,cfg,750)
        ff('-y','-i',fresh,'-loop',1,'-framerate',24,'-i','opening.png','-filter_complex',f,
           '-map','[hero]','-frames:v',750,*standard,'-crf',15,'-an','prime-candidate.mp4')
        film.validate(P('prime-candidate.mp4'),cfg,750)
        P('prime-candidate.mp4').rename(first)
    print('Codec matches',idr_info(old)==idr_info(first),idr_info(first),flush=True)
    # Use original grade after the first independent access point past the plaza.
    fx=('[0:v]setpts=PTS-STARTPTS[v1];[1:v]trim=start_frame=750:end_frame=864,setpts=PTS-STARTPTS[v2];'
        '[v1][v2]concat=n=2:v=1:a=0,scale=1280:544:flags=lanczos,fade=out:s=849:n=14[short]')
    ff('-y','-i',first,'-t',37,'-i',old,'-filter_complex',fx,'-map','[short]','-map','1:a:0','-map_chapters',-1,
        *standard,'-crf',17,'-af','atrim=duration=36,afade=out:st=34.75:d=1.25','-c:a','aac','-b:a','256k',
        '-metadata','title=长安光影 · 东门与题词碑','-t',36,'preview.mp4')
    film.validate(P('preview.mp4'),dict(cfg,width=1280,height=544),864)
    print('Preview',film.digest(P('preview.mp4')),flush=True)
    ff('-y','-ss','9.5','-i',first,'-i','opening.png','-filter_complex','[0:v][1:v]overlay=format=yuv444','-frames:v',1,'-q:v',1,'cover.jpg')
    ff('-y','-ss','24','-i',first,'-frames:v',1,'-q:v',1,'stone.jpg')
    ff('-y','-ss','22','-i',first,'-frames:v',1,'-q:v',1,'plaza.jpg')
    for idx,p in enumerate([old,first]):
        ff('-y','-ss',24,'-i',p,'-frames:v',1,'-vf','scale=1440:612:flags=lanczos',f'view-{idx}.png')
    pair=Image.new('RGB',(1440,1230),'#fff9f0')
    for idx in range(2):
        pair.paste(Image.open(f'view-{idx}.png'),(0,618*idx))
    pair.save('compare.jpg',quality=95,subsampling=0)
    # A synchronized, moving before/after, with the same music.
    fc='[0:v]scale=1080:460:flags=lanczos[top];[1:v]scale=1080:460:flags=lanczos[bottom];[top][bottom]vstack=inputs=2[cmp]'
    ff('-y','-ss',18,'-i',old,'-ss',18,'-i',first,'-filter_complex',fc,'-map','[cmp]','-map','0:a:0',
        '-t',12,'-af','afade=in:st=0:d=.4,afade=out:st=11.5:d=.5'.replace('d=.','d=0.'),'-map_chapters',-1,*standard,'-crf',17,
        '-c:a','aac','-b:a','192k','compare.mp4')
    film.validate(P('compare.mp4'),dict(cfg,width=1080,height=920),288)
    print('Pair',film.digest(P('compare.mp4')))
    print('GATE COMPLETE')
if __name__=='__main__':gate()
