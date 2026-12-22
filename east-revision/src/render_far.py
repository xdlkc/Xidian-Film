"""Render distant views on the same GPU in whole independent decode groups."""
from finish_gate import film,ff,grade,standard,idr_info,P,sys
base=P('/content')
cfg=film.read_timeline(base/'timeline.json')
cfg.pop('music')
assert film.digest('corrected.blend')=='3affa3356c7d1174b7979db64c9227566ac1e4f8509b9b98282eb801b5a9f70e'
for start in map(int,sys.argv[1:]):
    count={4500:250,7250:500,8000:250,8500:250}[start]
    cut=dict(id=f'distant-{start}',title='东门广场远景',first=start+1,frames=count,blend='corrected.blend')
    cfg['shots']=[cut]
    path=film.render(base,cfg,cut)
    part=P(f'part{start}.mp4')
    if not part.is_file():
        tmp=P(f'draft{start}.mp4')
        ff('-y','-i',path,'-vf',f'hqdn3d=1.35:1.2:2.3:1.8,{grade},format=yuv420p',
           *standard,'-crf',15,'-an',tmp)
        film.validate(tmp,cfg,count)
        tmp.rename(part)
    print('COMPLETED',start,count,film.digest(part),'codec match',idr_info(part)==idr_info('head_orig.mp4'),flush=True)
