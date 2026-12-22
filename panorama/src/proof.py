"""Short in-process check of the final fade and parallel layers."""
from finish import *
with tempfile.TemporaryDirectory(dir=work/'build') as tmp:
 tmp=Path(tmp)
 gate=work/'build/quick/f265.png';gym=work/'build/checks/09504.png'
 ff('-loop',1,'-framerate',24,'-t',7,'-i',gate,'-loop',1,'-framerate',24,'-t',7,'-i',gym,
    '-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0,scale=1920:816,format=yuv420p[footage]',
    '-map','[footage]','-frames:v',336,'-preset','ultrafast','-c:v','libx264',tmp/'bookends.mp4')
 proof=work/'build/title-test.mp4'
 ff('-i',tmp/'bookends.mp4','-loop',1,'-framerate',24,'-i',opening,'-loop',1,'-framerate',24,'-i',closing,
  '-filter_complex',filters(336),'-map','[final]','-c:v','libx264','-crf',16,'-preset','veryfast','-frames:v',336,proof)
 ff('-ss',10.6,'-i',proof,'-vf','scale=960:-2','-frames:v',1,'-q:v',1,work/'build/close-check.jpg')
