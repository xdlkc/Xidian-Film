"""Stage checksum-verified byte ranges for the Colab CLI transfer."""
from pathlib import Path as P
import sys,hashlib,json
from finish_gate import film
film.require_colab()
def prepare(path,mb=28):
    label=path.stem
    ranges=[]
    with path.open('rb') as f:
        offset=0
        while data:=f.read(mb*1024**2):
            name=f'{label}.block{len(ranges):03d}'
            P(name).write_bytes(data)
            ranges.append([name,offset,len(data),hashlib.sha256(data).hexdigest()])
            offset+=len(data)
    assert offset==path.stat().st_size
    manifest=dict(name=path.name,sha256=film.digest(path),size=offset,ranges=ranges)
    temp=P(label+'.manifest.tmp')
    temp.write_text(json.dumps(manifest,indent=2))
    temp.rename(f'{label}.manifest.json')
    print('READY',path.name,offset,manifest['sha256'],len(ranges))
if __name__=='__main__':
    for file in sys.argv[1:]:prepare(P(file))
