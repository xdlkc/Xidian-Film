"""Create a frame-locked offline wipe of the unchanged approach and the rebuilt monument."""
from finish_gate import film,ff,P,standard
import review
film.require_colab()
doc=film.read_timeline(P('timeline.json'))
doc.update(width=960,height=408,shots=doc['shots'][3:5])
meta=P('pair-chapters.txt')
meta.write_text(';FFMETADATA1\n'+''.join(
    f"[CHAPTER]\nTIMEBASE=1/24\nSTART={i*144}\nEND={(i+1)*144}\ntitle="+film.escape(s['title'])+'\n'
    for i,s in enumerate(doc['shots'])))
before=P('pair-before.mp4')
after=P('pair-after.mp4')
for source,dest in [('head_orig.mp4',before),('prime.mp4',after)]:
    ff('-y','-ss',18,'-t',12,'-i',source,'-ss',18,'-t',12,'-i','head_orig.mp4',
       '-f','ffmetadata','-i',meta,'-map','0:v:0','-map','1:a:0','-map_chapters',2,
       '-vf','scale=960:408:flags=lanczos','-af','afade=in:st=0:d=0.4,afade=out:st=11.5:d=0.5',
       *standard,'-crf',14,'-c:a','aac','-b:a','192k','-t',12,dest)
movie=P('wiped.mp4')
if movie.exists():review.make_slider(doc,movie,P('wipe.html'))
else:review.compare(doc,before,after,movie,P('wipe.html'))
print('OFFLINE READY',P('wipe.html').stat().st_size,film.digest('wipe.html'))
