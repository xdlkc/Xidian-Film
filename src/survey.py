"""Local campus axes from public OSM data. No projection onto a visual backdrop."""
import xml.etree.ElementTree as ET
from math import *
from pathlib import Path
doc=ET.parse(Path(__file__).resolve().parents[1]/'research/site.osm')
lon0,lat0=108.829,34.125
t=sin(radians(lat0))
k=sqrt(1-0.00669437999*t*t)
u=pi/180*6378137/k*cos(radians(lat0))
v=pi/180*6378137*(1-0.00669437999)/k**3
xy={n.get('id'):((float(n.get('lon'))-lon0)*u,(float(n.get('lat'))-lat0)*v) for n in doc.findall('node')}
ways={int(w.get('id')):({e.get('k'):e.get('v') for e in w.findall('tag')},[xy[i.get('ref')] for i in w.findall('nd')]) for w in doc.findall('way')}
if __name__=='__main__':
 for i,(tags,pts) in ways.items():
  if i in [159457645,158043094,159349111,1434552854,158043081]:
   print(i,tags.get('name'),[(round(x,2),round(y,2)) for x,y in pts])
   print([(round(dist((a,b),(c,d)),2),round(degrees(atan2(d-b,c-a)),2)) for (a,b),(c,d) in zip(pts,pts[1:])])
th=radians(27.35)
def local(p):
 x,y=p[0]-136.30,p[1]-169.84
 return (x*cos(th)-y*sin(th),x*sin(th)+y*cos(th))
def bounds(pts):
 xx,yy=zip(*pts)
 return min(xx),max(xx),min(yy),max(yy)
localways={i:(tags,list(map(local,pts))) for i,(tags,pts) in ways.items()}
if __name__=='__main__':
 for i,(tg,pts) in localways.items():
  x1,x2,y1,y2=bounds(pts)
  if -660<x1<710 and -550<y2<510 and ('building' in tg or 'leisure' in tg or 'area' in tg or 'place' in tg or 'natural' in tg):
   print(i,tg.get('name',''),tg.get('building',tg.get('leisure',tg.get('natural',''))),[round(x) for x in (x1,x2,y1,y2)])
