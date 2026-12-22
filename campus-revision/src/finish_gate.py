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
