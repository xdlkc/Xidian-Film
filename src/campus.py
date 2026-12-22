from atelier import *
from survey import localways,bounds
def faculty():
 group='04  教学区  |  Academic buildings'
 E=Mesh('巨构  ·  连桥与玻璃端厅',group=group)
 for s in [-1,1]:
  x=s*154
  for i in range(19):
   xx=x+(i-9)*7.46
   E.box(xx,0,0,7.46,19.6,20.26,'wall')
   E.box(xx,0,20.25,7.46,19.6,.65,'cream')
   for f in range(5):
    z=f*4.02+.98
    for y in (-9.82,9.82):
     E.box(xx,y,z,5.81,.23,2.54,'putty')
     E.box(xx-1.36,y*1.018,z+.11,2.33,.2,2.3,glass())
     E.box(xx+1.36,y*1.018,z+.11,2.33,.2,2.3,glass())
     E.box(xx,y*1.018,z-.1,5.92,.35,.18,'cream')
     E.box(xx,y*1.026,z+1.91,5.17,.09,.079,'al')
     for t in [-1.35,1.35]:E.box(xx+t,y*1.031,z,.082,.11,2.5,'al')
   if i in (2,8,16):
    E.box(xx,11.1,0,7.23,6.35,21.03,'g3')
    for z in grid(2.4,21,15):E.box(xx,11.1,z,8.61,7.42,.38,'slat')
  for u in [-1,1]:
   E.box(x+69.1*u,0,0,4.92,20.46,21.38,'g6')
   for z in grid(0,21.38,11):E.box(x+69.1*u,0,z,5.07,20.61,.15,'slat')
   for j in grid(-2.2,2.2,5):E.box(x+69.1*u+j,0,0,.11,20.62,21.3,'al')
  for x0 in grid(28,223,40):
   E.box(s*x0,-12,20.49,.23,7.2,.31,'white')
  for y in (-14.9,-9.65):E.box(s*125,y,20.52,199,.33,.31,'white')
  E.box(s*55,-9.6,0,54,17.3,19.3,'wall')
  for h in range(4):
   for xx in mid(28,82,7):
    E.box(s*xx,-18.31,h*4.5+1.18,6.28,.22,2.82,'putty')
    for t in [-1.54,1.54]:E.box(s*xx+t,-18.48,h*4.5+1.26,2.64,.16,2.56,glass())
  E.box(s*55,-9.6,19.32,54,17.3,.64,'white')
 E.build()
 E=Mesh('E 楼  ·  长窗、楼梯间与屋面',group=group)
 E.box(125,-53,0,474,18.6,19.78,'brick')
 for side in (-1,1):
  for j in range(5):
   y=-53+side*9.34;z=j*3.91
   E.box(125,y,z+.81,473,.12,2.43,'putty')
   for x in mid(-111,361,64):
    for t in (-1.47,1.47):
     E.box(x+t,y+side*.13,z+.86,2.42,.14,2.31,glass())
     E.box(x+t,y+side*.25,z+2.68,2.4,.13,.094,'al')
     E.box(x+t,y+side*.22,z+.83,.09,.13,2.4,'al')
    E.box(x+3.63,y+side*.24,z,.9,.86,3.98,'wall')
    E.box(x,y+side*.26,z+.62,6.49,.71,.23,'cream')
 for x in [206,280,352]:
  E.box(x,-67.2,0,14,16,20.19,'wall')
  E.box(x,-75.24,0,8,.15,20.2,'g1')
  for z in grid(.15,20,12):E.box(x,-75.47,z,9,.44,.17,'al')
 for x in [-98,-47,46,101,174,251,326]:
  E.box(x,-53,0,8.8,20.36,21.42,'g3')
  for z in grid(.1,21.42,11):E.box(x,-53,z,9.45,20.93,.21,'rim')
  for xx in grid(x-4.4,x+4.4,5):E.box(xx,-53,0,.18,21.05,21.51,'white')
 E.box(125,-53,19.8,474,18.5,.41,'ivory')
 E.box(125,-53,20.22,472,16.5,.06,'roof')
 for x in grid(-107,344,28):
  E.box(x,-53,20.36,3.6,6.8,1.36,'slat')
  E.box(x,-53,21.73,3.9,7,.12,'concrete')
 obj=E.build();obj.scale.z=24/21.89
 D=Mesh('广场南阶与半圆看台',group=group)
 D.cyl(0,30,.011,39,.15,'paving',110)
 for k in range(1,10):D.ring(0,30,.162,3.8*k,.49,.034,'ash',88,0,pi)
 for a in grid(0,pi,13):
  D.line(21*cos(a),30+21*sin(a),40*cos(a),30+40*sin(a),.17,.51,.17,'rough')
 D.box(0,20,0,36,7.82,5.38,'stone')
 for i in range(34):
  D.box(0,37.69-.414*i,.19,33,.42,.152*(i+1),'paving')
  D.box(0,37.84-.414*i,.19+.152*(i+1),33,.075,.031,'ivory')
 for x in (-16.8,16.8):D.beam((x,37.85,.45),(x,23.94,5.74),.66,.65,'trim')
 D.build()

def surroundings():
 group='05  校园周边  |  Context'
 D=Mesh('宿舍、办公楼及远景建筑',group=group)
 def block(x,y,w,d,f,m):
  h=f*3.75
  D.box(x,y,0,w,d,h,m)
  D.box(x,y,h,w+.28,d+.28,.43,'ivory')
  D.box(x,y,h+.45,w*.94,d*.92,.1,'roof')
  D.box(x+.09*w,y+.09*d,h+.6,w*.19,d*.17,1.94,'concrete')
  for j in range(f):
   z=j*3.75+.92
   D.box(x,y,z,w+.4,d+.4,2.13,'g3' if j%3 else 'g1')
   D.box(x,y,z-.14,w+.85,d+.85,.19,'cream')
  for a in grid(x-w/2+.8,x+w/2-.8,max(1,round(w/4.5))):D.box(a,y,0,1.52,d+.79,h,m)
  for a in grid(y-d/2+.8,y+d/2-.8,max(1,round(d/4.5))):D.box(x,a,0,w+.79,1.52,h,m)
 for i,(t,pts) in localways.items():
  x1,x2,y1,y2=bounds(pts)
  x=(x1+x2)/2;y=(y1+y2)/2
  if 'building' not in t or not (-700<x<640 and -570<y<510):continue
  if i in {158043094,158043082,159349032,159349091,159349111,1434552854,1434552862,290903205,1434525996}:continue
  w=x2-x1;d=y2-y1
  if min(w,d)<6:continue
  m=choice(['wall','brick','putty','cream','terracotta'])
  f=6 if t['building']=='dormitory' else choice([4,5,6])
  if i in [159349005,159349049]:
   block(x,y,w*.67,d-5,6,'wall')
  elif i in [158043076,158043092]:
   block(x,y,w,20,5,'wall')
   for xx in mid(x1,x2,int(w//49)):block(xx,y-13,18,28,4,'cream')
  elif i==158043098:
   block(x,y1+16,w,28,6,'wall');block(x, y1+51,21,42,6,'brick')
  elif w>48 and d>43:
   for xx in (x1+10,x2-10):block(xx,y,16,d,f,m)
   block(x,y+(.4*d if x<0 else -.4*d),w-41,14,f,m)
  else:block(x,y,w*.94,d*.92,f,m)
 for x in [122,178,226]:
  block(x,-284,28,122,11 if x!=178 else 7,'g1')
 block(174,-232,145,21,7,'slat')
 for i in range(90):
  x=rand(-1320,1370);y=choice([rand(-1500,-1090),rand(900,1320)])
  block(x,y,rand(20,53),rand(20,52),random.randint(6,24),'cream' if i%3 else 'concrete')
 for i in range(36):
  x=choice([rand(-1220,-868),rand(878,1300)]);y=rand(-610,610)
  block(x,y,rand(23,45),rand(18,35),random.randint(4,20),'cream')
 D.build()
 # Layered mountain silhouettes behind the south campus.
 for k in range(3):
  H=Mesh('秦岭远山 %02d'%k,group=group)
  heights=[rand(30,130)+70*k for j in range(36)]
  for step in range(6):
   heights=[v for a,c in zip(heights,heights[1:]) for v in (a,.5*(a+c)+rand(-1,1)*47*(.58**step))]+[heights[-1]]
  for j,(h,h2) in enumerate(zip(heights,heights[1:])):
   x=j*5-5700;y=-1400-580*k+.23*x
   H.quad([(x,y,-7),(x,y,h*.96),(x+5,y+1.15,h2*.96),(x+5,y+1.15,-7)],['range0','range1','range2'][k])
  H.build()

def lights(A,x,y,ang=0,h=7):
 dx,dy=cos(ang),sin(ang)
 A.cyl(x,y,.04,.18,.78,'trim',10,.122)
 A.cyl(x,y,.77,.101,h-.75,'slat',9,.076)
 A.rod((x,y,h-.66),(x+dx*1.84,y+dy*1.84,h-.33),.066,'slat')
 A.box(x+dx*1.82,y+dy*1.82,h-.41,1.16,.52,.19,'trim',ang)
 A.box(x+dx*1.82,y+dy*1.82,h-.47,1.06,.43,.068,'letter',ang)
def grounds():
 group='06  场地  |  Landscape'
 G=Mesh('校园路网与铺装',group=group)
 G.box(0,0,-2,6900,5400,1.91,'grass2')
 for i,(tags,pts) in localways.items():
  if 'highway' not in tags:continue
  if tags['highway'] in ['steps','construction','proposed']:continue
  small=tags['highway'] in ('footway','cycleway','path')
  w=2.4 if small else 8.3
  for (x,y),(p,q) in zip(pts,pts[1:]):
   if abs(x)>800 or abs(y)>660:continue
   d=hypot(p-x,q-y)
   if d<.12:continue
   a=atan2(q-y,p-x)
   if small:
    G.line(x,y,p,q,-.086,w,.076,'paving')
    continue
   G.line(x,y,p,q,-.09,w+.76,.095,'concrete')
   G.line(x,y,p,q,.007,w,.024,'asphalt')
   G.cyl(x,y,.009,w/2,.026,'asphalt',20)
   for s in [-1,1]:
    dx=-sin(a)*s;dy=cos(a)*s
    G.line(x+dx*3.9,y+dy*3.9,p+dx*3.9,q+dy*3.9,.031,.11,.012,'chalk')
    G.line(x+dx*5.46,y+dy*5.46,p+dx*5.46,q+dy*5.46,-.08,2.45,.136,'track' if x>300 and y< -200 else 'paving')
   for a0 in range(1,int(d)-2,7):G.box(x+cos(a)*a0,y+sin(a)*a0,.044,2.8,.115,.019,'stripe',a)
 G.box(-187,-125,-.085,181,84,.117,'stone')
 G.box(-93,-126,-.06,22,70,.076,'paving')
 G.box(-77,-124,-.069,26,56,.13,'stone')
 G.box(-40,-125,-.041,62,12,.101,'stone')
 for h in [-154.1,-94.6]:
  for xx in [-84,-70.5]:
   G.box(xx,h,-.10,11,5.1,.55,'cream')
   G.box(xx,h,.45,10.2,4.15,.58,'hedge')
 for y in [-161,-138,-115,-92]:lights(G,-87,y,pi,6.4)
 for j in range(11):
  G.box(-94.9,-129.6+j*.91,.04,9,.48,.021,'chalk')
 for j in (27,245,-79,-175):
  for x in range(-469,527,29):lights(G,x,j,pi/2,7.1)
 for j in (1,-1):
  for y in range(47,240,28):lights(G,80*j-4,y,pi if j>0 else 0)
 for i in range(2):
  for j in range(3):
   x=348+j*18;y=-462-32*i
   G.box(x,y,-.06,17.6,31.8,.152,'track')
   G.box(x,y,.093,15,28,.024,'court')
   G.box(x,y,.12,15,.11,.012,'ivory')
   G.ring(x,y,.12,1.82,.092,.012,'ivory',36)
   for s in (-1,1):
    G.box(x+s*7.46,y,.119,.105,28,.012,'white')
    G.box(x,y+s*13.95,.119,15,.1,.012,'white')
    G.box(x,y+s*11.3,.12,4.85,5.43,.019,'brickred')
    G.ring(x,y+s*8.6,.14,1.82,.095,.014,'white',36)
    G.ring(x,y+s*12.5,.143,6.73,.083,.011,'white',42,(pi if s>0 else 0),pi)
    G.box(x,y+s*14.3,0,.19,.18,3.35,'court')
    G.box(x,y+s*13.41,2.9,1.84,.16,1.16,'white')
    G.ring(x,y+s*13.02,3.06,.24,.05,.044,'red',12)
 G.build()
def square():
 group='06  场地  |  Landscape'
 G=Mesh('礼仪广场  ·  草坪与升旗台',group=group)
 G.box(-4,145,-.083,169,197,.171,'stone')
 G.box(-4,48,-.078,173,47,.164,'paving')
 for x in (-1,1):
  for j in range(6):
   y=89+24.8*j
   G.box(-4+37.5*x,y,.086,39,20.5,.136,'turf')
   G.box(-4+37.5*x,y,.221,38.4,19.9,.032,'grass')
   for q in range(4):
    G.box(-4+66.5*x,y+q*5.4-7.9,.092,18.2,1.22,.087,'hedge2')
   for q in [-1,1]:G.box(-4+37.5*x,y+q*10.34,.092,39.52,.27,.15,'cream')
  for q in range(8):G.box(-4+60*x,39+q*4.5,.089,44,.88,.077,'grass')
  for yy in [75,124,174,224]:
   for xx in [24,53]:
    X=-4+xx*x
    G.cyl(X,yy,.063,.56,.24,'concrete')
    G.cyl(X,yy,.289,.185,9.42,'al',12,.084)
    for rx in (-1,1):
     for ry in (-1,1):
      G.rod((X,yy,8.95),(X+.76*rx,yy+.76*ry,9.69),.062,'al')
      G.box(X+.82*rx,yy+.82*ry,9.7,.84,.47,.25,'ivory',atan2(ry,rx))
      G.box(X+.82*rx,yy+.82*ry,9.65,.75,.42,.064,'letter',atan2(ry,rx))
  for xx in [15.6,16,76]:
   G.box(-4+x*xx,148,.089,.17,179,.018,'ash')
 for y in range(72,229,8):G.box(-4,y,.09,31,.16,.014,'concrete')
 for i in range(5):
  G.box(-4,79,.091+i*.152,10.86-i*.63,8.4-i*.63,.158,'cream')
 G.cyl(-4,79,.83,.29,1.09,'al')
 G.cyl(-4,79,1.82,.123,19.8,'al',20,.078)
 G.cyl(-4,79,21.62,.179,.25,'brass',16,.072)
 G.build()
 # A sewn cloth surface with its free end disturbed by a travelling wave.
 cloth=Mesh('风中旗帜',-4,79,21.36,group=group)
 for i in range(44):
  for j in range(28):
   cloth.quad([(a,0,-k) for a,k in [(i/10,j/10),((i+1)/10,j/10),((i+1)/10,(j+1)/10),(i/10,(j+1)/10)]],'red')
 for x,y,r,a in [(.74,.68,.38,0),(1.49,.23,.13,.5),(1.76,.56,.13,.1),(1.76,.95,.13,.9),(1.49,1.28,.13,.6)]:
  for side in (-.014,.014):
   pts=[(x+sin(a+t)*r*(.43 if j%2 else 1),side,-y+cos(a+t)*r*(.43 if j%2 else 1)) for j,t in enumerate(loop(10))]
   cloth.add(pts,[tuple(range(10))],'yellow')
 ob=cloth.build()
 basis=ob.shape_key_add(name='平铺');base=[v.co[:] for v in basis.data]
 for i in range(8):
  key=ob.shape_key_add(name='西风 %i'%i)
  t=tau*i/8
  for k,(x,y,z) in enumerate(base):
   q=x/4.4
   key.data[k].co=(x*.934+.12*q*cos(3*x-t+.5*z),y+q**.53*(.42*sin(2.28*x-t+.44*z)+.121*sin(5.83*x+z-2*t))+.19*x,z-.26*q+.11*q*sin(2.28*x+.28*z-t))
  for f in range(1+(i-8)*4,770,32):
   for frame,wt in [(f-4,0),(f,1),(f+4,0)]:
    key.value=wt;key.keyframe_insert('value',frame=frame)
 for c in ob.data.shape_keys.animation_data.action.fcurves:
  for k in c.keyframe_points:k.interpolation='LINEAR'
def grove():
 # Different branch structures and dense, irregular pentagonal leaf sprays.
 rng=random.Random(108)
 u=rng.uniform;pick=rng.choice
 def species(i):
  slender=i in (2,5)
  colors=[[0,1,2,3,4],[10,1,12,13,16],[14,0,10,12,9],[11,5,6,7,15],[17,8,6,7,5],[0,1,2,3,4],[11,1,2,4,5],[14,0,1,10,12]][i]
  T=Mesh('树冠 %02d'%i)
  T.rod((0,0,-.15),(.08,.07,3.28),.19,'bark',9,.125)
  T.rod((0,0,.05),(.03,.021,.87),.204,'ash',8,.165)
  ht=11.7 if slender else u(7.1,9.85)
  T.rod((.08,.07,3.28),(.0,.2,ht-.79),.129,'bark',7,.036)
  for j in range(19):
   a=j*2.4+u(-.44,.44)
   lvl=j/19
   reach=(1-lvl**2.65)*u(1.56,3.29)*(0.57 if slender else 1)
   z=2.42+lvl*(ht-3.93)
   a0=(.06,.09,z)
   a1=(.63*reach*cos(a),.63*reach*sin(a),z+u(.49,1.2))
   T.rod(a0,a1,.087*(1-lvl*.5),'bark',6,.047)
   for n in range(4):
    v=a+u(-.47,.47)
    d=reach+u(-.4,.71)
    zz=z+u(1.28,2.73)
    c=(d*cos(v),d*sin(v),zz)
    T.rod(a1,c,.047,'bark2',5,.01)
    radius=u(.62,1.25)*(.77 if slender else 1)
    for p in range(76):
     phi=u(0,tau);Z=u(-1,1);r=radius*u(.39,1.06)**.46
     plane=r*sqrt(1-Z*Z)
     x,y,h=c[0]+plane*cos(phi),c[1]+plane*sin(phi),c[2]+.87*r*Z
     angle=u(0,tau)
     l=u(.088,.252)
     ax=l*cos(angle);ay=l*sin(angle)
     w=u(.47,1.04);b1=u(-.15,.19);b2=u(-.16,.14)
     tint=int(min(4,max(0,1.1+1.45*Z+1.32*lvl+u(-1.14,1.46))))
     T.quad([(x-ax,y-ay,h-b1),(x-ay*w,y+ax*w,h-b2),(x+ax,y+ay,h+b1),(x+ay*w,y-ax*w,h+b2)],f'leaf{colors[tint]}')
  return T.build(link=False)
 trees=[species(i) for i in range(8)]
 def plant(x,y,k=None,r=1.0):
  if k is None:k=pick([0,0,1,2,3,5,6,7,7])
  s=r*u(.82,1.21)
  instance(trees[k],'秋色  ·  %02d'%k,'07  银杏与行道树',(x,y,-.04),(s,s,s*u(.9,1.2)),u(0,tau))
 for x in (-1,1):
  for y in range(39,240,10):
   for t in (61,73.5):plant(-4+t*x,y,3 if t==61 else pick((1,6)),.85)
  for y in range(55,245,11):plant(-4+x*89,y,2,1.22)
  for y in range(250,453,11):
   plant(-4+x*15,y,3,.96);plant(-4+x*30,y,2,.98)
  for xx in range(100,525,9):
   plant(xx*x,34,2,1.12)
   if xx<245:plant(xx*x,25,3,.91)
  for y in (56,73,105,123,138,160,188,212,234):
   for dx in range(113,256,13):
    if x>0 and y>113:continue
    plant(x*dx+u(-6,6),y+u(-9,9),None,1.23)
 for yy in (-87,-169):
  for xx in range(-301,248,9):
   if -97<xx<-63 and yy==-87:continue
   plant(xx,yy,5 if yy==-169 else pick([1,2,3,6]),1.08)
 for y in [-157,-151,-100,-94]:
  plant(-85,y,pick([1,3,6]),1.0)
 for i in range(145):
  x=u(-77,86);y=u(-258,-86)
  if y<-171 and x< -15 or y>-161 and y<-145 or y>-101:plant(x,y,None,u(.76,1.26))
 for i in range(150):
  x=u(270,563);y=u(-403,-181)
  if hypot(x-487,y+348)<74 or hypot(x-406,y+405)<45 or (285<x<339 and -267<y<-204):continue
  if (x-325)*.57+(y+460)*-.81> -14 and y< -333:continue
  plant(x,y,None,u(.68,1.18))
 for y in range(-475,-113,8):plant(562,y,pick([2,5,7]),1.2)
 for x in range(268,592,8):plant(x,-487,pick([1,5]),.87)
 for x in [323,330,338,348,358,369]:
  plant(x,-437+(x-348)*.66,1,.86)
 for i in range(1350):
  x=u(-742,796);y=u(-642,591)
  if abs(x)>579 or y>496 or y<-505 or (-410<y< -189 and -275<x<92) or (255<x<442 and 32<y<108):
   plant(x,y,None,u(1,1.63))
 for yy in [272,332,-185]:
  for x in range(-532,529,12):
   if abs(x)>100:plant(x,yy,2 if x%3 else 0)

def life():
 group='08  校园生活  |  Street furniture'
 A=Mesh('自行车停放区',group=group)
 for row in [-1,1]:
  for j in range(11):
   x=-87.7+rand(-.22,.21);y=(-143 if row<0 else -115)+.72*j
   for s in [-1,1]:
    cx=x+.56*s
    for a,d in zip(grid(0,tau,18),grid(0,tau,18)[1:]):
     A.rod((cx+.328*cos(a),y,.394+.328*sin(a)),(cx+.328*cos(d),y,.394+.328*sin(d)),.029,'coal',6)
     if j%2==0:A.rod((cx,y,.394),(cx+.311*cos(a),y,.394+.311*sin(a)),.007,'rim',4)
   col=choice(('blue','blue','yellow','yellow','blackmetal','red'))
   for p,q in [((-.56,.39),(-.17,.94)),((-.56,.39),(.01,.355)),((-.17,.94),(.01,.355)),((.01,.355),(.43,.87)),((.43,.87),(-.17,.94)),((.56,.39),(.38,1.19))]:
    A.rod((x+p[0],y,p[1]),(x+q[0],y,q[1]),.032,col)
   A.box(x+.38,y,1.18,.043,.55,.05,'blackmetal')
   A.box(x-.18,y,.94,.26,.179,.085,'coal')
   A.box(x+.65,y,.81,.33,.33,.16,'trim')
 for yy in [-144,-106]:
  A.cyl(-88,yy,.01,.052,2.5,'al')
  A.box(-88,yy,1.79,.075,.68,.79,'blue')
  lettering('P',.31,.45,(-87.93,yy,2.21),pi/2,'letter',group,False,.02)
 for j in [-1,1]:
  for k in range(6):
   y=-125+j*(11+3.33*k)
   A.cyl(-101.7,y,.01,.145,.91,'rough',12,.117)
   A.cyl(-101.7,y,.79,.13,.076,'yellow',12)
 for row in [ -153,-98]:
  for x in [-78,-70]:
   for y in [row-1.8,row+1.8]:A.box(x,y,.09,.65,.21,.34,'ash')
   for i in range(4):A.box(x+.15*i-.22,row,.43,.119,4.15,.11,'wood')
   for h in (.61,.81,.98):A.box(x+.31,row,h+.16,.09,4.12,.14,'wood')
   for y in [row-1.9,row+1.9]:A.box(x+.36,y,.37,.14,.091,.76,'trim')
 for x in range(311,390,10):lights(A,x,-408,pi/2,7.6)
 for y in range(-470,-267,17):lights(A,556,y,pi,7.4)
 for i in range(19):
  t=i/18*pi+.13
  lights(A,487+67*cos(t),-348+67*sin(t),t+pi,7.83)
 for j in [-1,1]:
  for x in range(2,18):
   for k in [1]:
    if x==2 and k==1:continue
    h=rand(.37,.64)
    A.cyl(-107,-123+j*(8+x),.03,.36,h,'clad',9,.42)
    A.cyl(-107,-123+j*(8+x),.03+h,.45,.19,'hedge',10,.37)
 A.build()

def woods():
 R=random.Random(1266)
 plants=[b.data.meshes['树冠 %02d'%k] for k in (0,1,2,5,6,7)]
 for obj in list(b.data.collections['07  银杏与行道树'].objects):
  x,y,z=obj.location
  if -75<x<-21 and -164<y<-131:obj.location.y=-180+R.uniform(-3,3)
  if -88<x<-82 and -154<y<-143:obj.location.y-=4.6
 def group(x,y,r,count,sz):
  for i in range(count):
   t=R.random()*tau;rad=sqrt(R.random())*r
   pos=(x+rad*cos(t),y+rad*sin(t),-.06)
   s=sz*R.uniform(.78,1.47)
   instance(R.choice(plants),'林带','09  林带',pos,(s*1.35,s*1.35,s),R.uniform(0,tau))
 for i in range(86):group(R.uniform(624,1040),R.uniform(-864,71),R.uniform(24,65),18,1.19)
 for i in range(78):group(R.uniform(-903,646),R.uniform(-945,-674),R.uniform(21,64),18,1.36)
 for x,y,r,n in [(375,-342,28,47),(395,-303,19,28),(342,-392,10,19),(463,-272,10,14),(422,-460,4,6),(541,-435,6,5),(-225,-227,38,42),(-215,-307,40,42),(-80,-300,32,38),(-313,-162,18,13),(-83,-199,13,16),(-33,-238,19,24),(-61,-277,27,32),(56,-299,31,52),(-34,-361,22,32),(25,-360,24,24),(188,-159,22,19),(-403,-198,22,22),(-307,-289,34,44)]:
  group(x,y,r,n,.86)
 for x in range(-544,560,17):
  group(x,-552+R.uniform(-7,7),8,4,1.1)
  group(x,461+R.uniform(-7,7),8,3,1.4)
 for y in range(-446,-181,14):
  for x in (-155,-110,84,275):
   group(x+R.uniform(-2,2),y,4,2,.98)
