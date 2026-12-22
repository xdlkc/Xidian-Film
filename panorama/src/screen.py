"""Visual checks of the actual full-resolution takes or the delivered master."""
from finish import *
import numpy as np
def run(*args):
 return subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-xerror',*map(str,args)])
plate=work/'build'
def still(p,t):
 return run('-ss',f'{t:.6f}','-i',p,'-vf','scale=340:144:flags=lanczos','-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1')
def show(mode,times,name):
 h=film.digest(work/doc['shots'][0]['blend'])
 frames=[]
 for t in times:
  if mode=='takes':
   s=doc['shots'][int(t//6)]
   clip=film.clip(work,s,film.recipe(doc,s,h))
   assert film.cached(clip,doc,s,film.recipe(doc,s,h))
   frames.append(still(clip,t%6))
  else:frames.append(still(movie,t))
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','340x144','-i','pipe:0','-vf',f'tile=3x{(len(frames)+2)//3}:padding=2:nb_frames={len(frames)}','-frames:v','1','-q:v','2',str(plate/name)],input=b''.join(frames),check=True)
 print('Checked',mode,times,name)
if __name__=='__main__':
 show(sys.argv[1],[float(t) for t in sys.argv[3:]],sys.argv[2])
