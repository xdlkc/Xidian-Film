from finish import *
gate=doc['shots'][1]
frame=film.clip(work,gate,film.recipe(doc,gate,film.digest(work/gate['blend'])))
if not poster.exists():
 ff('-ss',3.5,'-i',frame,'-i',opening,'-filter_complex',f'[0:v]format=yuv444p,{grade}[bg];[bg][1:v]overlay=format=yuv444','-frames:v',1,'-q:v',1,poster)
