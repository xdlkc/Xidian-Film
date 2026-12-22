"""Build a self-contained expansion in the metric coordinates of the south campus."""
from pathlib import Path
import sys,subprocess,imageio_ffmpeg
from scipy.ndimage import gaussian_filter, label
dest=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(dest.parent/'src'))
import atelier as art
from atelier import *
b.ops.wm.open_mainfile(filepath=str(ROOT/'tour/build/setting.blend'),load_ui=False,use_scripts=False)
sc=art.sc=b.context.scene
M.clear();M.update({m.name:m for m in b.data.materials})
front='19  东门与题词石  |  East entrance'
gate='20  西门与北门  |  West and north gates'
radio='21  模型试验场  |  FAST demonstrator'
sport='22  运动及水岸  |  Recreation'
for ob in list(sc.objects):
 if ob.name.startswith(('行政楼  ·','行政立面  ·')):b.data.objects.remove(ob,do_unlink=True);continue
 if ob.type!='MESH' or not ob.data.name.startswith('树冠'):continue
 x,y,z=ob.location
 if any(abs(x-cx)<55 and abs(y-cy)<34 for cx,cy in [(-625,439),(-619,-392),(-646,44)]) or (379<x<682 and -189<y<30) or (-375<x<-268 and -280<y<-192) or (-680<x<-578 and 120<y<211) or (-805<x<-681 and 38<y<121) or (-42<x<38 and 436<y<587):
  b.data.objects.remove(ob,do_unlink=True)
mat('leaf17','803c19');mat('leaf8','bf632e');mat('rock','edca99',texture=(3,.46));mat('vein','ddad82',texture=(4,.4))
mat('seal','ac1622',rough=.4,metal=.09)
mat('bay','58696b',rough=.26,metal=.46,glass=True)
mat('granite','dfd8c8',texture=(2,.23),panel=(1.26,.84,'z'))
mat('courtRed','bd9275',texture=(.87,.33),panel=(.49,.41,'z'))
mat('tealpool','28b2bc',rough=.16,metal=.15,glass=True)
mat('fleck','ec6c4e');mat('spruce','365137',texture=(2,.55))
mat('mirror','acb4bb',rough=.59,metal=.37)
def tree(x,y,idx=1,s=1,group=front):
 instance(b.data.meshes['树冠 %02d'%idx],'庭树',group,(x,y,.14),s,rand(0,tau))
def lamp(A,x,y,h=6,a=0):
 A.cyl(x,y,.08,.13,.71,'blackmetal',10,.089)
 A.cyl(x,y,.09,.077,h,'blackmetal',10,.047)
 for sg in [-1,1]:
  u=x+sg*.51*cos(a);v=y+sg*.51*sin(a)
  A.line(x,y,u,v,h-.26,.069,.082,'blackmetal')
  A.box(u,v,h-.28,.51,.25,.13,'trim',a)
  A.box(u,v,h-.301,.47,.21,.025,'letter',a)
def hedge(A,x,y,w,d,h=.55):
 A.box(x,y,.185,w+.27,d+.27,.19,'stone')
 A.box(x,y,.33,w,d,h,'hedge2')
 for _ in range(round(w*d*3.5)):
  xx=x+rand(-w*.49,w*.49);yy=y+rand(-d*.49,d*.49)
  A.cyl(xx,yy,.33+h*.79,rand(.15,.27),rand(.13,.25),choice(('leaf17','leaf8','hedge2','leaf11','leaf14')),5,.08)
def stone(A,x,y,z,w,d,h):
 # Rough split edges with a flat dressed inscription face.
 border=[]
 for l,r in [((-w/2,0),(w/2,0)),((w/2,0),(w/2,h)),((w/2,h),(-w/2,h)),((-w/2,h),(-w/2,0))]:
  for t in np.arange(0,1,1/max(5,round(hypot(l[0]-r[0],l[1]-r[1])/.28))):
   border.append((l[0]*(1-t)+r[0]*t+rand(-.045,.045),l[1]*(1-t)+r[1]*t+rand(-.05,.05)))
 v=[];n=len(border)
 for k in range(4):
  for u,q in border:
   f=rand(.72,1.3) if k in (0,3) else -.2
   v.append((x+[d/2,d/2-rand(.08,.22),-d/2+rand(.08,.22),-d/2][k],y+u*(1-.19*f/w),z+q*(1-.16*f/h)+.08*f))
 A.add(v,[tuple(range(n)),tuple(reversed(range(n*3,n*4)))],'rock')
 for i in range(n):
  for k in range(3):
   a=k*n+i;c=k*n+(i+1)%n
   A.add([v[a],v[a+n],v[c+n],v[c]],[(0,1,2),(0,2,3)],choice(('rock','rock','vein')))
def trace():
 """Convert the red lettering in the close view into contours, discarding the picture."""
 cache=dest/'src'/'inscription.json'
 if cache.is_file():return json.loads(cache.read_text())
 img=np.frombuffer(subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',dest/'ref/sina9.jpg','-pix_fmt','rgb24','-f','rawvideo','-']),dtype=np.uint8).reshape(427,640,3)
 r,g,d=img[253:303,105:535,:].astype(float).transpose(2,0,1)
 signed=gaussian_filter(.67*(r-g-68)+.33*(150-g),.41)
 lab,n=label(signed>0,np.ones((3,3)))
 for i in range(1,n+1):
  if (lab==i).sum()<3:signed[lab==i]=-1
 out=[]
 for j,i in np.argwhere((signed[:-1,:-1]>0)|(signed[1:,:-1]>0)|(signed[:-1,1:]>0)|(signed[1:,1:]>0)):
  pts=[(i,j+1),(i+1,j+1),(i+1,j),(i,j)]
  for poly in ([pts] if all(signed[q,p]>=0 for p,q in pts) else [pts[:3],pts[2:]+pts[:1]]):
   face=[]
   for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1]):
    a,c=signed[y,x],signed[v,u]
    if a>0:face.append((int(x),int(y)))
    if (a>0)!=(c>0):
     t=a/(a-c);face.append((round(x+(u-x)*t,3),round(y+(v-y)*t,3)))
   if len(face)>2:out.append(face)
 cache.write_text(json.dumps(out,separators=(',',':')))
 return out
outlines=trace()
def inscription(A,x,y,z,w,h,m='seal',vertical=False):
 for face in outlines:
  pts=[]
  for u,q in face:
   if vertical:
    i=min(7,int(u/54));dy=(u-[19,74,129,184,241,299,355,410][i])/50*w
    pt=(x,y-dy,z+h*(.5-(i+q/50)/8))
   else:pt=(x,y+(u/429-.5)*w,z+h*(.5-q/49))
   pts.append(pt)
  A.add(pts,[tuple(range(len(pts)))],m)
def east():
 A=Mesh('东门  ·  外街、广场与校名石',0,-78,group=front)
 A.box(608,0,.08,51,500,.08,'asphalt')
 for x in [583,606.8,607.25,632]:
  A.box(x,0,.167,.16,500,.008,'yellow' if 603<x<612 else 'stripe')
 for x in [589,595,601,614,620,626]:
  for y in range(-242,244,9):A.box(x,y,.166,.16,4,.012,'white')
 for y in (-52,52):
  for j in range(26):A.box(584+1.85*j,y,.173,1.16,4.6,.012,'chalk')
 for x in [579,637]:A.box(x,0,.065,6.93,323,.2,'granite')
 A.box(487,0,.046,180,176,.124,'granite')
 for dy in [-33,33]:A.box(560,dy,.171,43,20,.109,'asphalt')
 A.box(560,0,.171,33,40,.157,'stone')
 A.box(560,0,.3,32,39.25,.107,'turf')
 stone(A,562,0,.27,22.1,1.62,2.85)
 inscription(A,562.82,-.10,1.69,16.45,1.88)
 for i in range(380):
  x=rand(563,576);y=rand(-19.4,19.4)
  A.cyl(x,y,.403,.039,rand(.025,.096),choice(('leaf3','leaf2','leaf10')),4,.003)
 for s in [-1,1]:
  for y in [13.6,16.8,19.7,22.1]:
   tree(rand(551,559),-78+s*y,1,rand(.72,1.14))
  for y in np.arange(47,155,7.1):tree(rand(567,572),-78+s*y,choice([0,5,6]),rand(.71,1.32))
  for x in [548,555,562,569,576]:
   A.cyl(x,s*21.82,.27,.145,.56,'concrete',12,.102);A.cyl(x,s*21.82,.68,.121,.054,'yellow',12)
  for y in [24,43]:
   A.box(549,s*y,.22,6,2.57,2.67,'g3')
   for z in [.25,2.52,2.93]:A.box(549,s*y,z,6.52,3.06,.19,'ivory')
   for i in [-1,1]:
    for x in grid(546,552,5):A.box(x,s*y+i*1.3,.29,.1,.125,2.63,'al')
  for y in range(46,155):
   for k in range(5):A.cyl(548.5,s*(y+k*.2),.28,.029,1.74+.065*(k%2),'trim',6)
  for z in [.32,1.62]:A.box(548.5,100*s,z,.12,110,.13,'trim')
  for y in range(46,154,6):A.box(548.5,s*y,.18,.44,.44,2.23,'stone')
  for x in range(474,548,16):
   lamp(A,x,s*39,6.5,pi/2)
   tree(x-4,-78+s*47,choice([0,2,5]),rand(.65,1))
  for x in [470,489,508,527]:hedge(A,x,44*s,17,4.2)
  for x in [525,540]:hedge(A,x,11.8*s,13.7,4.7)
  for y in np.arange(6,39,2.7):
   A.cyl(533,s*y,.18,.22,.57,'concrete',16,.14)
   A.cyl(533,s*y,.61,.18,.053,'yellow',16)
 A.cyl(492,0,.176,38,.02,'courtRed',128)
 A.cyl(492,0,.202,29,.021,'granite',128)
 for i in [-1,1]:
  for j in range(1,10):
   r=j*2.83;A.box(492,i*r,.223,2*sqrt(29**2-r*r),.29,.011,'bronze')
 for r in [12.3,18,29,36.9,37.8]:A.ring(492,0,.239,r,.28,.016,'ivory',160)
 A.cyl(492,0,.25,9,.2,'stone',80);A.cyl(492,0,.45,8.7,.095,'grass',80)
 stone(A,492,0,.51,12.8,2.55,2.59)
 lettering('全心全意为人民服务',10.74,1.05,(493.31,-78,1.89),pi/2,'seal',front,True,.04)
 for s in [-1,1]:
  for i in range(8):A.box(450+i*1.64,19.4*s,.18,1.78,11.6,1.36-i*.159,'sandtile')
 A.build()
def site_finish():
 old=b.data.objects['校园路网与铺装'].data
 for v in old.vertices:
  x,y,z=v.co
  if x>368 and z>0.032 and abs(y+78)<1.7 and abs((x+469+14.5)%29-14.5)<.29:
   v.co.y+=37 if x>440 else -13
 old.update()
 A=Mesh('教学翼  ·  遮阳窗、侧廊与格栅',group=front)
 for f in range(5):
  h=1+f*4.43
  for y in [-69,-59,-49]:
   A.box(362.21,y,h,.63,7.1,3.3,'bay')
   for j in range(6):A.box(362.62,y-3.5+1.4*j,h,.31,.16,3.49,'al')
   A.box(362.54,y,h+3.27,1.17,8,.25,'ivory')
  for x in grid(352.4,427.9,17):
   A.box(x,-149.74,h,.19,.86,3.57,'rim')
  for x in grid(357,401,8):
   A.box(x,-75.3,h,.18,.92,3.45,'ivory')
 for sy in [-1,1]:
  for x in [387,398,409,420]:
   tree(x,-78+sy*11.4,0,.77)
  for x in [395,411,424]:
   hedge(A,x,-78+sy*9.5,9.5,1.26)
  for z in grid(.23,29.9,7):
   A.box(435,-78+sy*13.69,z,20.88,.38,.18,'stone')
  for x in [428,433,438,443]:
   A.box(x,-78+sy*13.66,1,.13,.41,28.82,'concrete')
  for x in [442,449,456,463]:
   hedge(A,x,-78+sy*31,6.49,1.67,.73)
  for y in [49.6,56,62.4]:
   A.box(556,-78+sy*y,.17,24,5.31,.22,'turf')
   hedge(A,552,-78+sy*y,9,3.14,.54)
 for h in [2,7.12,12.24,17.36,22.48]:
  for y in grid(-156,-96,12):
   A.box(-283.14,y,h,.23,3.78,3.99,'slateglass')
   A.box(-283.26,y,h+1.94,.23,3.78,.126,'rim')
   A.box(-283.32,y,h+4,.62,4.56,.27,'rim')
 A.build()
def twins():
 for s in (-1,1):
  A=Mesh(('南侧行政楼' if s<0 else '北侧教学楼')+'  ·  七层玻璃门廊',0,-78,group=front)
  # The north wing continues into the existing G block. The south wing returns along the avenue.
  if s==-1:
   A.box(398,-82,0,85,22,26.9,'wall')
   for st in (-1,1):
    for z in grid(1.1,23.1,5):
     A.box(398,-82+11.1*st,z,84,.22,3.42,'g2')
     A.box(398,-82+11.3*st,z+3.42,85,.62,.57,'rim')
     for u in grid(356,440,52):A.box(u,-82+11.23*st,z,.103,.22,3.51,'al')
   A.box(398,-82,26.9,86,22.4,.36,'stone')
   for i in grid(361,431,9):A.box(i,-79,27.2,4.6,3.1,1.6,'slat')
  for ymin,ymax,f0 in [(15,36,0),(36,69,4),(69,84,0)]:
   c=s*(ymin+ymax)/2;w=ymax-ymin
   A.box(439,c,f0*4.39,21.46,w,(7-f0)*4.39,'recess')
   for i in [1,-1]:
    for j in range(f0,7):
     z=j*4.39+.045
     for y in mid(ymin,ymax,w//3):
      A.box(439+i*10.81,y*s,z,.27,2.94,4.31,choice(('g1','g2','g3','g5','bay')))
      for m in [-.79,.79]:A.box(439+i*11.055,(y+m)*s,z,.24,.059,4.38,'trim')
      A.box(439+i*11.09,s*(y-1.5),z,.26,.29,4.35,'bronze')
     for u in [.94,3.35]:A.box(439+i*11.08,c,z+u,.25,w,.073,'trim')
     A.box(439+i*11.11,c,z-.12,.48,w,.32,'ink')
   for y in [ymin+.05,ymax-.05]:
    A.box(439,s*y,f0*4.39,21.9,.17,(7-f0)*4.39,'bay')
    for u in grid(428.1,449.9,12):A.box(u,s*y,f0*4.39,.13,.4,(7-f0)*4.39,'trim')
    for z in grid(f0*4.39,7*4.39,7-f0):A.box(439,s*y,z,22.3,.45,.24,'blackmetal')
  A.box(438,52.5*s,10.75,19,33,6.85,'sand')
  for x in [428.36,447.66]:
   for y in mid(36,69,9):
    A.box(x,y*s,12.41,.45,1.41,3.86,'g2')
    for z in [13.48,15.23]:A.box(x,y*s,z,.57,1.48,.094,'al')
  for y in [36.6,65.8,68.3]:
   for x in [430,446]:A.box(x,s*y,0,1.52,1.66,11,'stone')
  for y in [14.47,84.4]:
   A.box(435,y*s,0,21,1.24,30.03,'wall')
   A.box(445,y*s,.1,2.77,1.83,29.76,'slateglass')
   for z in grid(.17,29.85,38):A.box(445,y*s,z,3.12,1.93,.14,'al')
  A.box(439,49.5*s,30.71,22.6,70,.43,'trim')
  A.box(439,49.5*s,31.14,21.5,69,.21,'terrace')
  for y in [19,33,70,79]:
   A.box(438,y*s,31.36,8.12,5.28,1.35,'concrete')
   for m in [-1,1]:A.cyl(438+m*1.8,y*s,32.7,1.2,.063,'trim',24)
  A.box(478,s*71.1,.1,63,20.37,13.52,'g2')
  for x in [446,509.6]:
   for y in grid(61,81,13):A.box(x,y*s,.14,.19,.15,13.5,'al')
  for y in [61,81.2]:
   for x in grid(446,509.7,39):A.box(x,y*s,.19,.14,.36,13,'rim')
   for x in [450,479,505]:A.box(x,y*s,.1,2.87,.64,13.2,'concrete')
  for z in [0.22,1.27,3.56,4.32,5.04,7.85,8.5,9.3,11.72,12.54,13.25]:
   A.box(478,s*71.1,z,64.91,21.8,.49,'chalk')
  A.box(478,s*71.1,13.72,64,20.85,.1,'terrace')
  for x in [462,484]:A.box(x,s*71.1,13.85,7,5,1.19,'slat')
  A.build()
  for y in [26,57,86]:
   for x in [407,420]:tree(x,s*y-78,1,rand(.96,1.36))
def side_gates():
 A=Mesh('西门  ·  立石与白廊',-720.5,85.3,group=gate)
 A.box(0,0,.1,59,75,.12,'granite')
 A.box(-2,15.3,.16,2.2,5.54,10.8,'ivory')
 A.box(-.91,15.3,.16,1,6.46,10.49,'slate')
 inscription(A,-3.116,14.03,5.14,1.06,8.81,'brass',True)
 for r in [1.08,.94,.66]:
  for a in loop(40):
   def circ(t):return (-3.112,16.2+r*cos(t),8.74+r*sin(t))
   A.rod(circ(a),circ(a+tau/40),.021,'brass',5)
 lettering('西电',1.11,.58,(-723.64,101.5,8.74),-pi/2,'brass',gate,True)
 A.box(3,-15.45,.2,9.5,8.66,5.04,'g2')
 for z,h in [(.16,1.29),(4.49,1.15)]:A.box(3,-15.45,z,9.9,9.03,h,'chalk')
 A.box(3,-15.47,5.3,12.38,12.7,.48,'white')
 for y in [-9.52,-11.25,-14.2,-17.3,-19.71]:A.box(-2.88,y,.17,.57,.62,5.56,'ivory')
 for y in grid(-19.4,-11.46,14):A.box(-1.83,y,1.29,.176,.12,3.21,'blackmetal')
 for yy in [-10,11]:
  for k in range(20):
   y=yy+(1 if yy<0 else -1)*k*.224
   A.box(0,y,.24,.1,.078,1.11,'al')
   if k<19:A.beam((0,y,.26),(0,y+(.224 if yy<0 else -.224),1.38),.067,.06,'rim')
  A.box(0,yy*.79,1.33,.19,4.44,.14,'rim')
 for s in (-1,1):
  for k in range(8):
   tree(-701+k*11,85+s*15,choice([0,1,6]),rand(.84,1.16),gate)
   if k%2==0:lamp(A,19+k*11,s*11,6.3,pi/2)
  for k in range(40):A.cyl(0,(20.3+k*.33)*s,.1,.047,2,'trim',6)
 A.build()
 # North entrance. The smaller pavilion is approximate.
 A=Mesh('北门  ·  学生生活区入口',-3,470,group=gate)
 A.box(0,-1,.098,75,29,.082,'granite')
 for s in [-1,1]:
  A.box(s*21,0,.19,8,5.6,3.48,'g1')
  for z in [.19,3.4]:A.box(s*21,0,z,9.5,7,.48,'concrete')
  for x in grid(-4,4,8):A.box(s*21+x,2.84,.18,.12,.17,3.34,'rim')
  for y in [4,-4]:
   for x in [15,25]:A.box(s*x,y,0,.76,.73,4.63,'chalk')
  A.box(20*s,0,4.6,18,9.84,.88,'ivory')
  A.box(20*s,0,5.49,18.5,10.23,.25,'trim')
  for x in grid(29,72,20):A.cyl(s*x,0,.09,.084,1.69,'blackmetal',6)
  for y in [443,454,462]:tree(-3+36*s,y,1,.95,gate)
  for x in [13,26,38,50]:lamp(A,x*s,-6,5.34)
 A.box(0,0,.2,5,6,.31,'stone')
 A.box(0,0,.52,4.14,1.12,2.63,'slate')
 lettering('北 门',2.61,1.23,(-3,470.62,1.89),pi,'ivory',gate,True)
 A.build()
def demonstrator():
 # Six towers and the suspended feed are documented. Reflector mesh and engineering are illustrative.
 A=Mesh('50 米试验场  ·  六塔、支索与馈源舱',-323,-233.5,group=radio)
 A.cyl(0,0,.096,39,.106,'grass',120)
 A.ring(0,0,.21,36,3.49,.068,'pavers',120)
 A.ring(0,0,.23,25.5,1.7,.187,'stone',120)
 A.ring(0,0,5.75,25,.46,.36,'rim',120)
 def dish(r,a):return (r*cos(a),r*sin(a),.52+5.27*(r/25)**2)
 for i in range(1,17):
  r=i*25/16
  for j,a in enumerate(loop(96)):
   a2=a+tau/96
   p,q,u,v=dish(r,a),dish(r,a2),dish(r-25/16,a2),dish(r-25/16,a)
   A.rod(p,q,.043,'trim',5)
   if i>1 and j%2==0:A.rod(p,u,.023,'rim',5)
   if j%max(1,6-i//2)==0:A.rod(p,v,.032,'trim',5)
   # Open centre, perforated radial mesh, not a solid radio dish.
   if i>1 and (i+j)%4:
    A.quad([p,q,u,v],choice(('mirror','al','mirror','slat')))
 for a in loop(48):
  x,y,_=dish(25,a)
  A.cyl(x,y,.25,.086,5.7,'rim',8)
  A.rod((x,y,.35),dish(25,a+tau/48),.073,'al',6)
 for a in loop(6):
  x,y,_=dish(31.5,a+.21)
  A.box(x,y,.24,4.3,4.3,.58,'stone')
  def anchor(i,j):
   t=pi/2*i+a;r=1.77-1.37*j/12
   return (x+r*cos(t),y+r*sin(t),.82+j*2.23)
  for i in range(4):
   A.rod(anchor(i,0),anchor(i,12),.134,'ivory',8,.069)
   for j in range(12):
    A.rod(anchor(i,j),anchor(i+1,j),.069,'rim',6)
    A.rod(anchor(i,j+j%2),anchor(i+1,j+1-j%2),.047,'al',6)
  A.box(x,y,27.47,1.42,1.42,.63,'rust')
  A.rod((x,y,27.74),(1.19*cos(a+.21),1.19*sin(a+.21),15.48),.055,'blackmetal',7)
  A.rod((x,y,27.74),(x*1.173,y*1.173,.5),.029,'al',5)
 A.cyl(0,0,12.72,.64,1.42,'trim',12,1.65)
 A.cyl(0,0,14.14,1.69,1.15,'white',12,1.48)
 A.cyl(0,0,15.29,1.63,.45,'rust',12,.72)
 for a in loop(18):A.rod((1.73*cos(a),1.73*sin(a),14.03),(1.51*cos(a),1.51*sin(a),15.3),.039,'rim',6)
 for a in loop(80):
  A.cyl(38*cos(a),38*sin(a),.2,.048,1.18,'trim',6)
 for z in [.7,1.34]:A.ring(0,0,z,38,.065,.071,'rim',120)
 A.build()
 for a in loop(42):
  if .4<a<1.1 or 3.3<a<3.8:continue
  r=rand(43,48)
  tree(-323+r*cos(a),-233.5+r*sin(a),choice([1,2,6]),rand(.71,1.13),radio)
def sportspark():
 A=Mesh('湖东立面  ·  砖格栅与玻璃门厅',-607,-85,.05,group=sport)
 A.box(27.844,-1,.22,.095,48.91,17.72,'claret')
 for y in grid(-22,20,7):
  for z in [1.1,5.33,10.3]:A.box(27.95,y,z,.165,4.82,3.72,'g1')
  for h in grid(.61,17.3,32):A.box(28.08,y,h,.143,5.81,.103,'rust')
 for x in [-9,0,9,18,26]:
  for y in [-26,23]:
   A.box(x,y,15.79,.86,.86,7.49,'stone')
 for y in [-26,23]:A.box(6,y,22.64,42,.8,.64,'stone')
 for z in grid(8.7,17.6,13):
  A.box(12,23.68,z,30.49,.29,.15,'rust')
 for y in grid(-24,22,15):
  A.box(28.02,y,.26,.73,.254,17.98,'brickred')
  A.box(28.42,y,1,.14,.09,16.47,'copper')
 for z in [.34,4.65,9.64,14.63,17.89]:
  A.box(28,-1,z,.97,48,.23,'clay')
 for xx in [-28.1]:
  for k in range(4):
   for y in grid(-26,26,10):
    A.box(xx,y,1.37+5.37*k,.29,2.99,3.78,'g2')
    A.box(xx-.18,y,1.3+5.37*k,.18,.14,3.89,'al')
   A.box(xx,0,.8+5.37*k,1.02,60,.29,'stone')
 for x in grid(-25,25,14):
  for z in [1.4,6.6,11.8,17]:
   A.box(x,-30.55,z,2.96,.35,3.66,'g2')
   A.box(x,-30.77,z+1.7,3.22,.16,.093,'rim')
 A.box(28.78,1,.22,2.39,17,4.66,'g1')
 A.box(30.95,1,4.65,7.32,19,.37,'chalk')
 for y in [-7,-4,-1,2,5,8]:
  A.cyl(33.62,y,.23,.172,4.47,'white',14)
  A.box(30.02,y,.23,.157,.17,4.49,'rim')
 for k in range(5):A.box(32.52+k*.73,1,.089,2,20,.77-.14*k,'granite')
 for y in [-18,19]:
  hedge(A,32,y,4,12,.85);lamp(A,35,y)
 A.build()
 lettering('大学生活动中心',12.03,1.18,(-578.24,-84,16.31),pi/2,'ivory',sport,False)
 for cx,cy in [(-625,439),(-619,-392),(-646,44)]:
  A=Mesh('篮球场  ·  篮架、护网与分区标线',cx,cy,group=sport)
  A.box(0,0,.092,107,66,.102,'terracotta')
  for x in [-34,0,34]:
   for y in [-15,15]:
    A.box(x,y,.196,28,15,.041,'court')
    A.box(x,y,.239,.09,15,.013,'white')
    A.ring(x,y,.24,1.81,.084,.024,'white',40)
    for d in [-1,1]:
     A.box(x+d*14,y,.24,.09,15,.013,'white')
     A.box(x,y+7.5*d,.24,28,.09,.013,'white')
     A.box(x+d*11.1,y,.24,5.64,4.81,.013,'track')
     A.ring(x+d*8.33,y,.268,1.78,.078,.016,'chalk',40)
     A.ring(x+d*12.3,y,.27,6.6,.086,.012,'white',48,(pi/2 if d==1 else -pi/2),pi)
     A.cyl(x+d*15.15,y,.25,.1,3.66,'blue',8)
     A.box(x+d*14.04,y,3.31,2.32,.17,.21,'al')
     A.box(x+d*12.82,y,2.98,.073,1.85,1.2,'ivory')
     A.ring(x+d*12.43,y,3.1,.24,.04,.05,'red',16)
  for d in (-1,1):
   for x in grid(-51,51,20):A.cyl(x,d*31,.2,.058,3.3,'trim',6)
   for f in grid(.4,3.51,8):A.box(0,d*31,f,102,.051,.04,'rim')
   for x in [-49,-18,18,49]:lamp(A,x,28*d,11.3)
  A.build()
def waterside():
 A=Mesh('游泳场  ·  分道、水线与遮阳篷',-630,165,group=sport)
 A.box(0,0,.103,92,66,.17,'granite')
 for y in [-14,14]:
  A.box(0,y,.274,52,23,.18,'cyan')
  A.box(0,y,.461,50,20,.035,'tealpool')
  for j in range(9):
   yy=y+(j-4)*2.5
   A.box(0,yy,.498,50,.118,.067,'white')
   for x in mid(-25,25,54):A.box(x,yy,.503,.44,.16,.109,'blue' if abs(x)<19 else 'red')
  for s in [-1,1]:
   for k in range(8):
    yy=y+(k-3.5)*2.5
    A.box(25.4*s,yy,.39,.47,.41,.49,'white')
    A.box(25.4*s,yy,.89,.63,.68,.114,'blue')
   for x in [-18,0,18]:
    A.cyl(x,y+(12 if y>0 else -12),.27,.045,2.45,'ivory')
    A.cyl(x,y+(12 if y>0 else -12),2.62,1.72,.64,'fleck',12,.12)
  for i in range(96):
   A.box(rand(-24,24),rand(-9,9)+y,.499,rand(.24,1.54),.024,.01,'cyan',rand(-.19,.19))
 for s in [-1,1]:
  for j in range(7):A.box(s*(34+j*.88),0,.27,.91,46,.39+j*.44,'concrete' if j%2 else 'chalk')
  for y in [-27,0,27]:
   A.cyl(s*30,y,.27,.17,18.72,'ivory',12,.104)
   for k in range(6):A.box(s*30,y+(k-2.5)*.58,18.03,.45,.5,.92,'al')
 A.build()
 for x,y in [(-617,-255),(-626,317)]:
  A=Mesh('沿场灯塔与球门',x,y,group=sport)
  for m in [-1,1]:
   for n in [-1,1]:
    A.cyl(m*47,n*61,0,.28,21.81,'ivory',10,.15)
    A.box(m*47,n*61,21,.58,5.43,1.67,'trim')
    for i in range(8):
     for h in [21.42,22.18]:A.box(m*46.66,n*61+(i-3.5)*.66,h,.21,.59,.64,'chalk')
    A.cyl(m*3.66,n*51.8,.26,.076,2.45,'porcelain',10)
    A.rod((m*3.66,n*51.8,2.62),(m*3.66,n*54,.27),.059,'white')
   A.box(0,m*51.8,2.68,7.39,.13,.139,'white')
  A.build()
 # Four runs of violet-red garden columns and timber crossbars.
 A=Mesh('花廊  ·  湖畔长椅',-447,-161,group=sport)
 A.box(0,0,.11,38,7,.14,'granite')
 for x in grid(-16,16,8):
  for s in [-1,1]:
   A.box(x,2*s,.23,.31,.32,3.09,'rust')
   A.box(x,2*s,.2,.5,.51,.42,'stone')
  A.box(x,0,3.27,.24,5.92,.23,'wood')
 for s in [-1,1]:
  A.box(0,2*s,3.05,34,.3,.29,'rust')
  for x in [-11,-4,4,11]:A.box(x,s*1.9,.66,5.44,.57,.15,'wood')
 for x in grid(-17,17,55):
  A.box(x,0,3.51,.11,5.14,.098,'wood')
  for s in [-1,1]:A.cyl(x,s*2.22,3.32,.72,rand(.27,1.04),choice(('leaf1','leaf2','leaf0','leaf11')),5,.37)
 A.build()
for fn in [east,site_finish,twins,side_gates,demonstrator,waterside,sportspark]:
 print('Assembling',fn.__name__,flush=True);fn()
for f in list(b.data.fonts):
 if f.filepath and f.filepath!='<builtin>':b.data.fonts.remove(f,do_unlink=True)
assert not b.utils.blend_paths(absolute=True,packed=False)
print('Geometry',len(sc.objects),len(b.data.meshes),sum(len(k.polygons) for k in b.data.meshes if k.users),flush=True)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(dest/'build/setting.blend'),compress=True)
