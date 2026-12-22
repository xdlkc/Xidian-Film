"""Read the first completed segment and compare the actual composite in Colab."""
from match import *
import time
if __name__=='__main__':
    a=3750
    stage=partfile(a)
    start=time.monotonic()
    while not stage.is_file():
        if time.monotonic()-start>5000:raise TimeoutError
        time.sleep(8)
    times=[3955,4031,4032,4176,4356,4655,4656]
    prev=picks(src,times,612,260)
    now=picks(stage,times,612,260,start=a)
    ims=[];labels=[]
    for i in times:
        ims+=[prev[i],now[i]]
        labels+=[timecode(i)+'    Before',timecode(i)+'    Composite']
    sheet(ims,labels,612,260,2,'first-composite.jpg')
    nums=list(range(4350,4374))
    stills=picks(stage,nums,306,130,start=a)
    sheet([stills[i] for i in nums],[timecode(i) for i in nums],306,130,4,'second.jpg')
    print('PREVIEW OK')
