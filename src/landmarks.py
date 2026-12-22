from atelier import *
def library():
 group='02  图书馆  |  Library'
 X,Y=-132,-125
 def part(name):return Mesh(name,X,Y,group=group)
 def arc(r,t,z):return (r*cos(t),r*sin(t),z)
 A=part('A 区  ·  玻璃圆厅')
 A.cyl(0,0,0,17.15,25.4,'recess',128)
 for j in range(80):
  a=j*tau/80;d=tau/80
  for k in range(8):
   z=4.4+k*2.66
   A.quad([arc(17.54,a,z),arc(17.54,a+d,z),arc(17.54,a+d,z+2.69),arc(17.54,a,z+2.69)],glass())
   A.line(*arc(17.57,a,0)[:2],*arc(17.57,a+d,0)[:2],z+1.99,.12,.082,'al')
   A.line(*arc(17.57,a,0)[:2],*arc(17.57,a+d,0)[:2],z+.32,.13,.068,'blackmetal')
  A.box(17.56*cos(a),17.56*sin(a),4.3,.15,.085,21.5,'al',a)
  A.box(17.38*cos(a+d/2),17.38*sin(a+d/2),.08,.14,1.36,4.4,'g6',a+d/2)
  A.box(17.49*cos(a),17.49*sin(a),0,.21,.15,4.3,'al',a)
  if not j%5:
   A.box(17.8*cos(a),17.8*sin(a),4.1,.8,.82,21.8,'porcelain',a)
   for lo,hi in [(4.38,25.84)]:
    for f,g in zip(grid(0,1,7),grid(0,1,7)[1:]):
     A.beam(arc(17.85,a+.3927*f,lo+(hi-lo)*f),arc(17.85,a+.3927*g,lo+(hi-lo)*g),.33,.38,'white')
 A.ring(0,0,3.9,17.55,.98,.7,'white',128)
 for j in range(1,9):A.ring(0,0,4.17+2.665*j,17.74,.72,.485,'white',128)
 A.cyl(0,0,25.4,17.98,.58,'ivory',128)
 for j in range(24):
  t=j*tau/24
  A.line(0,0,15*cos(t),15*sin(t),25.98,.22,.12,'al')
 A.cyl(0,0,25.99,12,.16,'g5',80)
 for r in (3.5,7,10,12.15,16.9):A.ring(0,0,26.15,r,.2,.14,'rim',96)
 for t in loop(24):A.line(0,0,12*cos(t),12*sin(t),26.15,.16,.12,'rim')
 A.build()
 A=part('东翼  ·  水平石带与馆名')
 A.box(6,24.6,0,52,21.8,25.78,'clad')
 for i in range(5):
  z=1.35+4.68*i
  A.box(32.04,24.6,z,.14,22,1.7,'g1')
  A.box(6,35.58,z,52,.14,1.7,'g1')
  for y in mid(13.6,35.6,16):
   A.box(32.16,y,z,.12,1.335,1.68,glass());A.box(32.25,y-.66,z,.13,.056,1.7,'blackmetal')
  for x in mid(-20,32,38):
   A.box(x,35.68,z,1.34,.1,1.65,glass())
  for h in (0,.39,1.69):
   A.box(32.25,24.6,z+h,.12,22,.075,'al' if h==1.69 else 'blackmetal')
   A.box(6,35.74,z+h,52,.1,.075,'blackmetal')
  for h in (-.14,1.82):
   A.box(32.18,24.6,z+h,.5,22,.13,'cream')
   A.box(6,35.62,z+h,52,.44,.13,'cream')
 A.box(6,24.6,25.8,52.45,22.24,.2,'ivory')
 A.box(6,24.6,26.01,51,20,.06,'roof')
 for n in range(5):A.box(19-n*3.4,23.8,26.07,2.4,6,.83,'slat')
 A.build()
 lettering('图书馆',6.7,1.78,(X+32.32,Y+30.45,24.05),pi/2,'ink',group,True,.22,1.18)
 lettering('LIBRARY',6.42,.51,(X+32.29,Y+30.42,22.51),pi/2,'ink',group,True,.15,1.4)
 A=part('东入口  ·  雨篷与台阶')
 A.box(17.3,3.2,0,2.6,20,3.95,'g1')
 A.box(19.2,2.95,3.91,7.95,21.75,.28,'al')
 for y in grid(-7.5,13.4,17):
  A.box(19.45,y,3.68,7.6,.12,.23,'blackmetal')
  A.box(18.73,y,.2,.09,.09,3.53,'rim')
  A.box(18.8,y-.3,1.1,.1,.04,.65,'rim')
 for y in grid(-7.1,12.91,4):A.cyl(21.98,y,0,.33,3.74,'white',20)
 A.box(23.21,2.95,3.35,.2,21.45,.83,'blackmetal')
 A.box(22.05,1.2,0,8,23,.15,'paving')
 for j in range(29):
  A.box(32.3-j*.345,8.35,0,.35,9.7,(j+1)*.155,'clad')
  A.box(32.3-j*.345,8.35,(j+1)*.155,.36,9.75,.052,'ivory')
 A.box(20,8.4,0,4.8,9.75,4.55,'clad')
 for y in (3.55,8.35,13.15):
  for j in range(9):A.rod((32.35-j*1.2,y,.17+j*.54),(32.35-j*1.2,y,1.22+j*.54),.039,'al')
  A.rod((32.6,y,1.1),(22.3,y,5.76),.07,'al')
  A.rod((22.3,y,5.76),(17.9,y,5.76),.07,'al')
 A.box(24.55,2.92,.03,6.9,1.17,3.74,'clad');A.box(29.52,2.92,.03,3.04,1.12,1.92,'clad')
 A.box(24.55,2.92,3.78,7.02,1.28,.12,'cream');A.box(29.52,2.92,1.95,3.14,1.24,.12,'cream')
 A.build()
 # Reading rooms on the south and the central atrium.
 B=part('B 区  ·  阅览室与挑空走道')
 B.box(-77.5,10.2,0,146,50.4,24.85,'concrete')
 for side in (-1,1):
  y=10.2+side*25.24
  for k in range(4):
   z=1+k*5.98
   for xx in mid(-150,-7,76):
    B.box(xx,y,z,1.88,.16,4.82,glass())
    B.box(xx-.93,y+side*.14,z,.105,.19,4.96,'rim')
   B.box(-78.5,y+side*.14,z+3.52,143,.2,.135,'al')
   B.box(-78.5,y+side*.21,z+4.86,143,.6,1.13,'white')
  for a in grid(-150,-7,26):B.box(a,y+side*.29,.2,.49,.62,24.86,'white')
 B.box(-77.5,10.2,24.9,146.65,51.3,.72,'ivory')
 for a in grid(-148,-10,12):B.box(a,10.2,25.63,.19,51.3,.21,'ash')
 for y in grid(-14,35,5):B.box(-77.5,y,25.63,146,.18,.22,'ash')
 for x in [-123,-96,-69,-42]:
  B.box(x,7,25.67,12,5.5,1,'g2');B.box(x,7,26.67,12.4,5.84,.18,'rim')
 for x in [-38,-72,-106,-140]:
  B.box(x,-25.95,1,17.95,21.85,13.6,'cladD')
  for z in (4.4,9.72):
   B.box(x,-36.98,z,15.9,.3,4.35,'g3')
   for xx in grid(x-8,x+8,12):B.box(xx,-37.16,z,.102,.18,4.34,'al')
  B.box(x,-25.95,14.6,18.35,22.25,.28,'ivory')
  for i in (-1,1):B.box(x+8.88*i,-26.1,2,.57,21.8,12.5,'cladW')
 B.build()

def stadium():
 group='03  远望谷  |  Gymnasium'
 X,Y=487.5,-348
 rot=radians(-54.5)
 C,S=cos(rot),sin(rot)
 def pt(x,y,z):return X+C*x-S*y,Y+S*x+C*y,z
 def part(name):return Mesh(name,X,Y,rot=rot,group=group)
 A=part('主馆  ·  双曲金属幕墙')
 def R(f):return 43.2+11.75*(1.34*f-.34*f*f)
 def P(f,j,dr=0):
  a=(j/168)*tau+.286*f
  return R(f)*cos(a)+dr*cos(a),R(f)*sin(a)+dr*sin(a),7.05+16.23*f
 for j in range(168):
  for i in range(14):
   a=i/14;d=(i+1)/14
   A.quad([P(a,j,-.12),P(a,j+1,-.12),P(d,j+1,-.12),P(d,j,-.12)],'copper')
   gap=.047 if j%7==0 else .012
   A.quad([P(a,j+gap),P(a,j+.99),P(d-.0018,j+.99),P(d-.0018,j+gap)],'au'+str(choice((0,1,2,3,4,5,1,1))))
   if not j%7:
    A.rod(P(a,j,.02),P(d,j,.02),.076,'brass',6)
   if i in [3,7,10]:A.rod(P(d,j,.01),P(d,j+1,.01),.032,'brass',5)
 A.ring(0,0,23.28,54.8,.62,.32,'rim',224)
 A.cyl(0,0,23.08,54.75,.27,'ivory',224)
 for r in (14,23,32,40,45,51.9):A.ring(0,0,23.35,r,.126,.053,'al',192)
 for t in loop(156):A.line(7*cos(t),7*sin(t),54.6*cos(t),54.6*sin(t),23.35,.058,.043,'rim')
 for r in [11.8,24.1]:
  for a in loop(10):
   A.ring(0,0,23.37,r,3.6,1.02,'g1',20,a,.589)
   A.ring(0,0,24.4,r,3.7,.06,'g2',20,a,.589)
   for t in grid(a,a+.59,7):
    A.line((r-1.88)*cos(t),(r-1.88)*sin(t),(r+1.88)*cos(t),(r+1.88)*sin(t),24.44,.12,.11,'al')
 A.build()
 A=part('主馆  ·  双层环廊')
 A.cyl(0,0,.07,42.6,7.27,'g6',168)
 A.cyl(0,0,.12,49,4.57,'recess',168)
 A.cyl(0,0,4.6,54.95,.67,'cladW',192)
 A.ring(0,0,5.27,54.8,.34,.98,'ivory',192,-1.30,5.75)
 A.ring(0,0,6.24,54.8,.43,.11,'al',192,-1.30,5.75)
 A.ring(0,0,5.29,43.09,.36,.20,'rim',192)
 for j,t in enumerate(loop(168)):
  A.box(42.79*cos(t),42.79*sin(t),5.32,.28,1.59,1.77,glass(),t)
  A.box(49.03*cos(t),49.03*sin(t),.16,.24,1.83,4.35,glass(),t)
  A.box(49.24*cos(t),49.24*sin(t),.16,.18,.105,4.44,'al',t)
  if j%6==0:A.box(53.35*cos(t),53.35*sin(t),.03,.84,1.06,4.76,'cladW',t)
 A.ring(0,0,3.5,49.24,.22,.13,'rim',192)
 for i in range(34):
  y=-69.12+.456*i;z=.167+(i+1)*.1495
  A.box(0,y,0,24.48,.46,z,'paving')
  A.box(0,y-.19,z,.0+24.48,.102,.034,'white')
 for x in [-12.11,-5.9,0,5.9,12.11]:
  for j in range(12):A.rod((x,-69+1.32*j,.31+.435*j),(x,-69+1.32*j,1.38+.435*j),.044,'rim')
  A.rod((x,-69,1.38),(x,-53.7,6.42),.081,'al')
  A.rod((x,-53.7,6.42),(x,-52,6.42),.081,'al')
 A.box(0,-52.37,4.64,24.5,3.9,.63,'ivory')
 A.build()
 for text,ht,spacing,z,sz in [('远望谷体育馆',2.32,3.55,20.04,2.54),('INVENGO GYMNASIUM',.82,1.25,17.49,.89)]:
  rad=R((z-7.05)/16.23)+.85
  for i,ch in enumerate(text):
   if ch==' ':continue
   a=(i-(len(text)-1)/2)*spacing/rad
   lettering(ch,sz if ch!='I' else .32,ht,pt(rad*sin(a),-rad*cos(a),z),rot+a,'letter',group,False,.26 if ht>1 else .12)
 A=Mesh('训练馆  ·  采光脊与分片立柱',X,Y,group=group)
 for x,y,w,d,h,count in [(-13,-104.5,92,36,14.4,9),(1,-72,54,14,11.4,6)]:
  A.box(x,y,0,w,d,h,'g1')
  for s in (1,-1):
   for xx in mid(x-w/2+3,x+w/2-3,int(w*.315)):
    A.box(xx,y+s*d*.5,.1,2.45,1.5,h+.39,'au2')
    for z in grid(1.7,h-.5,7):A.box(xx,y+s*(d*.5+.771),z,2.47,.069,.047,'copper')
   for yy in mid(y-d/2+4,y+d/2-4,count):
    A.box(x+s*w*.5,yy,.1,1.1,2.67,h+.4,'au2')
    for z in grid(1.7,h-.5,6):
     A.box(x+s*(w*.5+.571),yy,z,.046,2.65,.054,'copper')
   for z in grid(.59,h-.3,12):
    A.box(x+s*(w*.5+.03),y,z,.12,d,.074,'al')
  A.box(x,y,h,w+.2,d+.2,.28,'white')
  for xx in mid(x-w/2,x+w/2,9):
   A.box(xx,y,h+.26,2.05,d*.78,.73,'g2')
   A.box(xx,y,h+1.0,2.2,d*.78,.1,'g5')
   for yy in grid(y-d*.39,y+d*.39,15):A.box(xx,yy,h+1.1,2.25,.081,.06,'rim')
 A.box(-5,-64,4.78,68,46,.51,'stone')
 for x in grid(-38,28,8):
  for y in [-85,-65,-46]:A.cyl(x,y,.02,.49,4.8,'white')
 A.build()
 A=part('场馆前广场  ·  放射铺装')
 A.cyl(0,-100,0,35.4,.101,'track',144)
 A.cyl(0,-100,.103,32.65,.05,'stone',144)
 for r in [2.6,3.2,5.41,10.5,17,23.5,30.2,32.3]:A.ring(0,-100,.154,r,.35,.012,'rough',144)
 for a in loop(16):A.line(0,-100,32.55*sin(a),-100+32.55*cos(a),.153,.24,.02,'ash')
 A.cyl(0,-100,.175,5.4,.02,'ash',80)
 for r in [1.2,2.2,3,4.95]:A.ring(0,-100,.195,r,.132,.013,'chalk')
 A.cyl(0,0,0,57,.13,'stone',160)
 A.box(0,-65,0,25,18,.13,'stone')
 A.box(0,-163,-.05,16,65,.16,'paving')
 for x in (-8,8):A.box(x,-163,.0,2,65,.135,'track')
 A.build()

def tower():
 group='01  巨构 D 楼  |  Clock tower'
 X,Y=-15,1.4
 T=Mesh('钟塔  ·  玻璃竖井及百叶',X,Y,group=group)
 for x,y,w,d,h in [(1.8,0,4.55,7.9,54.5),(-1.92,.1,3.14,7.75,50.52),(-.6,-1.1,2.0,3.55,56.2)]:
  T.box(x,y,0,w,d,h,'g6')
  for rx in [-1,1]:
   for k in range(14):
    z=k*h/14
    for t in mid(-d/2,d/2,5):T.box(x+rx*w*.5,y+t,z,.09,d/5-.05,h/14-.1,glass())
    T.box(x+rx*(w*.5+.12),y,z,.38,d+.4,.188,'blackmetal')
    for u in mid(-w/2,w/2,3):T.box(x+u,y+rx*d*.5,z,w/3-.06,.09,h/14-.1,glass())
    T.box(x,y+rx*(d*.5+.14),z,w+.4,.38,.188,'blackmetal')
   for xx in grid(x-w/2,x+w/2,3):T.box(xx,y+rx*(d/2+.13),0,.075,.16,h,'blackmetal')
   for yy in grid(y-d/2,y+d/2,5):T.box(x+rx*(w/2+.13),yy,0,.16,.075,h,'blackmetal')
  T.box(x,y,h,w+.42,d+.42,.3,'blackmetal')
 for x in (-3.62,4.26,.04):
  for y in (-4.09,4.09):T.box(x,y,0,.31,.31,54.75 if x>0 else 50.81,'trim')
 for h in grid(20,54.28,165):
  T.box(2.44,4.2,h,3.32,.27,.063,'slat')
  T.box(4.38,2,h,.28,3.86,.06,'slat')
 T.cyl(.27,0,53.54,.153,10.26,'rim',16,.064)
 T.cyl(.27,0,63.8,.077,1.8,'al',12,.027)
 T.box(-2.14,1.1,39.7,8.99,7.14,5.62,'blackmetal')
 for z in (39.44,45.22):
  T.box(-2.12,1.09,z,9.36,7.62,.26,'trim')
  T.box(-2.12,1.09,z+.24,9.5,7.75,.1,'al')
 T.build()
 def dial(x,y,z,a):
  D=Mesh('刻度与时针',x,y,z,a,group)
  D.box(0,0,-2.81,5.58,.23,5.62,'recess')
  D.box(0,-.13,-2.69,5.35,.125,5.38,'door')
  for k in (-1,1):
   D.box(0,-.25,k*2.64-.04,5.38,.26,.106,'slat')
   D.box(2.64*k,-.25,-2.65,.105,.26,5.32,'slat')
  for i,t in enumerate(loop(60)):
   r=2.04 if i%5==0 else 2.31
   D.rod((r*sin(t),-.285,r*cos(t)),(2.436*sin(t),-.285,2.436*cos(t)),.096 if i%5==0 else .032,'letter' if not i%5 else 'ivory',8)
   if not i%5:D.rod((1.86*sin(t),-.27,1.86*cos(t)),(1.86*sin(t),-.36,1.86*cos(t)),.064,'brass')
  for deg,length,width,y0 in ((-57,1.41,.119,-.39),(53,1.91,.079,-.52)):
   t=radians(deg)
   D.rod((-.24*sin(t),y0,-.24*cos(t)),(length*sin(t),y0,length*cos(t)),width,'letter',10,.049)
  D.rod((0,-.2,0),(0,-.66,0),.173,'brass',32)
  D.rod((0,-.64,0),(0,-.68,0),.078,'coal',24)
  D.build()
  N=Mesh('秒针',x,y,z,a,group)
  N.rod((0,-.6,-.46),(0,-.6,2.24),.035,'red',10,.018)
  obj=N.build()
  for frame in (1,721):
   obj.rotation_euler.y=2.474+(frame-1)/24*tau/60
   obj.keyframe_insert('rotation_euler',frame=frame)
  for fc in obj.animation_data.action.fcurves:
   for p in fc.keyframe_points:p.interpolation='LINEAR'
 dial(X-3.79,Y+4.76,42.55,pi)
 dial(X-6.68,Y+1.34,42.55,-pi/2)
 dial(X-3.79,Y-2.54,42.55,0)
 T=Mesh('连廊  ·  钢格栅与挑台',group=group)
 for z in (5.2,18.5,20.65):
  for y in [-6,0,6]:
   T.box(0,y,z,59,.63,.47,'rim')
 for x in grid(-28,28,16):
  T.box(x,0,20.82,.24,13,.38,'rim')
  T.box(x,0,18.5,.31,12.5,.29,'rim')
  for y in (-5.9,5.9):
   T.box(x,y,18.44,.22,.32,2.29,'rim')
   T.beam((x,y,18.69),(x+3.46,y,20.64),.14,.11,'rim')
 for x in [-26,-19.5,-12.5,-6.5,6.5,12.5,19.5,26]:
  for y in [-5.92,5.92]:T.box(x,y,0,.59,.59,20.71,'slat')
 for z in grid(10.4,17.9,13):T.box(0,5.93,z,52,.22,.133,'al')
 T.box(0,0,0,132,33,5.12,'cladD')
 T.box(0,0,5.12,139,34.3,.32,'paving')
 for s in (-1,1):
  for x in (30,57):
   T.box(s*x,10.4,5.46,25.1,24.5,12.79,'cladD')
   T.box(s*x,10.4,18.26,25.54,24.97,.32,'rim')
   for yy in grid(-1.77,22.6,9):T.box(s*x,yy,18.6,25.3,.13,.095,'al')
   T.box(s*x,22.68,5.5,24,.23,1.76,'g6')
   for z in grid(7.5,18.1,8):T.box(s*x,22.73,z,25.09,.14,.038,'ash')
   for ax in grid(-12,12,14):T.box(s*x+ax,22.73,7.37,.044,.17,10.89,'slat')
   for xx in grid(s*x-12,s*x+12,7):T.box(xx,22.89,5.48,.29,.39,1.86,'al')
  for k in range(33):
   T.box(33*s,35-.397*k,0,17,.402,5.43*(k+1)/33,'concrete')
 T.build()
