"""Run on the private GPU host after the near pass and the four distant passes start."""
from assemble import *
import time
def run(log,*args):
    with P(log+'.log').open('w') as out:
        print('Launch',args,flush=True)
        return subprocess.Popen([sys.executable,'-u',*args],stdout=out,stderr=subprocess.STDOUT)
def wait(task):
    rc=task.wait()
    if rc:raise RuntimeError((task.args,rc))
since=time.monotonic()
while not all(partfile(a).is_file() for a in intervals):
    if time.monotonic()-since>900:raise TimeoutError('The rendered ranges have not been verified')
    time.sleep(3)
assert film.digest(src)==original_hash
wait(run('final','assemble.py','master'))
bundle=run('parcel','parcel.py','master.mp4')
check=run('checks','checks.py')
light=run('phone','assemble.py','phone')
# Short samples from the assembled file for listening at scene and sound transitions.
spans=[(28,6),(129,6),(333,5),(390,6)]
args=[]
for t,d in spans:args.extend(['-ss',t,'-t',d,'-i',master])
fc=''.join(f'[{i}:a]asetpts=PTS-STARTPTS[a{i}];' for i in range(len(spans)))+''.join(f'[a{i}]' for i in range(len(spans)))+'concat=n=4:v=0:a=1[listen]'
ff('-y',*args,'-filter_complex',fc,'-map','[listen]','-ar',24000,'-ac',1,'-c:a','pcm_s16le','listen.wav')
wait(bundle)
wait(light)
wait(run('parcels','parcel.py','phone.mp4'))
wait(check)
print('ALL CLOUD CHECKS COMPLETE')
