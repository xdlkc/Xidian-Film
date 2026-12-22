"""Run on the private GPU host after the near pass and the distant passes start."""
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
    if time.monotonic()-since>9600:raise TimeoutError('The rendered ranges have not been verified')
    time.sleep(3)
assert film.digest(src)==original_hash
wait(run('final','assemble.py','master'))
bundle=run('parcel','parcel.py','master.mp4')
check=run('checks','checks.py','audit','allshots')
light=run('phone','assemble.py','phone')
wait(bundle)
wait(light)
wait(run('parcels','parcel.py','phone.mp4'))
quality=run('quality','match.py')
listen=run('listen','listen.py')
wait(check)
wait(quality)
wait(listen)
print('ALL CLOUD CHECKS COMPLETE')
