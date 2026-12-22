"""Exterior model for the two-minute flight. All geometry is local, in metres."""
import atelier as art
from atelier import *
from survey import bounds,localways
import time
base=ROOT/'tour'
base.mkdir(exist_ok=True)
(base/'build').mkdir(exist_ok=True)
b.ops.wm.open_mainfile(filepath=str(ROOT/'output'/'长安光影-可编辑.blend'),load_ui=False,use_scripts=False)
sc=art.sc=b.context.scene
M.clear()
M.update({m.name:m for m in b.data.materials})
# The single old proxy contained dormitories, the new district and skyline.
b.data.objects.remove(b.data.objects['宿舍、办公楼及远景建筑'],do_unlink=True)
rnd=random.Random(193102)
pick=rnd.choice
u=rnd.uniform
def glass():return pick(('g1','g2','g5','g3','g1','g0','g0','g6','g3','g2'))
for k,col in dict(sand='cc9a76',clay='ad6450',claret='934335',latte='c5aa91',frost='e4e8e6',teak='bb824f',shale='5d6365',loam='69664e',whitewash='eeeadf',bush='5b783f',paint='e1c445',slate='6f7a80',cyan='19627a',courtBlue='467e95',cobalt='345573').items():
 mat(k,col,texture=(2.05,.21))
mat('bronze','b79065',.36,.38,texture=(2,.12))
mat('bronze2','90603c',.42,.49)
mat('champagne','dec39b',.28,.41)
mat('slateglass','2a5165',.09,.70,glass=True)
mat('glassgreen','407d7b',.16,.67,glass=True)
mat('glasswarm','a29377',.23,.42,glass=True)
mat('glow','ffe5bb',power=1.73)
mat('pool','306354',.115,.55,texture=(.3,.74),glass=True)
mat('brickstone','bd987c',texture=(2,.31),panel=(1.28,.68,'y'))
mat('pavers','b9b3a7',texture=(.8,.34),panel=(1.34,1.34,'z'))
mat('sandtile','dcc19c',texture=(2,.32),panel=(1.02,.7,'x'))
mat('terrace','b5b2ab',texture=(1.7,.39),panel=(1.21,1.21,'z'))
mat('enameled','8b3031',.28,.23)
# Ripples only affect lighting. Reflection direction changes with the passing camera.
tree=M['pool'].node_tree
shader=next(a for a in tree.nodes if a.type=='BSDF_PRINCIPLED')
pos=node(tree,'NewGeometry',(-1160,-460)).outputs['Position']
tex=vmath(tree,'MULTIPLY',pos,(.33,3.9,1),(-980,-460))
corrugation=noise(tree,tex,1.8,4,.65,(-760,-460))
bump=node(tree,'Bump',(-385,-420));plug(tree,corrugation,bump.inputs['Height'])
bump.inputs['Strength'].default_value=.29;bump.inputs['Distance'].default_value=.054
plug(tree,bump.outputs[0],shader.inputs['Normal'])
north='11  生活区  |  Residential courts'
school='12  院系与教学  |  Faculties'
west='13  湖区  |  Waterside'
centre='14  空间细节  |  Detail'
admin='15  行政区  |  Administration'
net='16  网安大楼  |  Research courts'
roads='17  路网与花园  |  Streets'
city='18  城市背景  |  City'
def roof(A,x,y,z,w,d,tech=1):
 A.box(x,y,z,w+.35,d+.35,.34,'ivory')
 A.box(x,y,z+.35,w-.6,d-.6,.1,'terrace')
 for s in [-1,1]:
  A.box(x+s*(w/2-.08),y,z+.38,.26,d,.59,'concrete')
  A.box(x,y+s*(d/2-.08),z+.38,w,.26,.59,'concrete')
 if tech:
  for i in range(tech):
   xx=x+w*(i/tech+.5/tech-.5)
   A.box(xx,y,z+.45,5.4,5.4,2.1,'concrete')
   A.box(xx,y,z+2.55,5.8,5.8,.28,'rim')
   for k in (-1,1):
    A.box(xx+4.05*k,y,z+.46,1.48,3.9,1.04,'slat')
    for j in (-1,1):
     A.cyl(xx+4.05*k,y+j*.94,z+1.5,.63,.05,'trim',12)
     A.ring(xx+4.05*k,y+j*.94,z+1.56,.43,.051,.038,'al',12)
def bar(label,x,y,width,depth,floors,height,stone,zone,angle=0,style=0,proto=False):
 # Recessed punched windows, spandrels, ventilated end bays and stair cores.
 A=Mesh(label,x,y,0,angle,zone);w,d=width,depth
 top=floors*height
 A.box(0,0,0,w,d,top,stone)
 A.box(0,0,0,w+.38,d+.38,.78,'ash')
 count=max(3,round(w/(4.09 if style==1 else 4.44)))
 step=w/count
 for s in (-1,1):
  front=s*d/2
  for i,xx in enumerate(mid(-w/2,w/2,count)):
   if i%9==4:
    A.box(xx,front+s*.38,.18,step-.12,1.23,top+.32,'g6')
    for h in grid(.46,top,2*floors):A.box(xx,front+s*1.06,h,step-.1,.15,.126,'al')
    for dx in (-.41,0,.41):A.box(xx+dx*step,front+1.11*s,.26,.14,.16,top+.28,'al')
    continue
   for j in range(floors):
    h=j*height+.84;ww=step*.78
    A.box(xx,front+s*.031,h,ww,.125,height-.92,'recess')
    A.box(xx,front+s*.108,h+.074,ww*.89,.07,height-1.32,glass())
    A.box(xx,front+s*.19,h+.11,.068,.11,height-1.26,'rim')
    A.box(xx,front+s*.19,h+height-1.89,ww-.11,.108,.062,'rim')
    if style==1:
     A.box(xx,front+s*.41,h-.65,ww+.45,.97,.19,'cream')
     A.box(xx,front+s*.89,h-.5,ww+.42,.136,.64,'ivory')
     A.box(xx,front+s*.89,h+.34,ww+.42,.113,.075,'slat')
     A.box(xx+.46*step,front+s*.46,h-.55,.23,.94,height,stone)
     if (j+i)%3!=0:A.box(xx-1,front+s*.4,h+.09,.77,.34,.52,'rim')
    elif style==2:
     A.box(xx,front+s*.35,h-.17,ww+.38,.77,.2,'cream')
     A.box(xx+step*.43,front+s*.37,h-.2,.3,.88,height,stone)
  for h in grid(0,top,floors):A.box(0,front+s*.16,h,w+.16,.4,.14,'ivory' if style==1 else 'latte')
  A.box(s*(w*.5+.07),0,.19,.21,min(5.4,d*.46),top-.32,'g6')
  for z in grid(.35,top,2*floors):A.box(s*(w*.5+.23),0,z,.32,min(5.65,d*.48),.095,'slat')
  for yy in [-2.05,0,2.05]:A.box(s*(w*.5+.21),yy,.12,.24,.083,top,'slat')
  A.box(0,front+1.32*s,3.17,6.1,2.87,.25,'rim')
  A.box(0,front+s*.51,0,4.85,.8,3.14,'g6')
  for dx in [-2.12,2.12]:A.box(dx,front+s*2.35,.11,.32,.32,3.08,'concrete')
 roof(A,0,0,top,w,d,max(1,int(w//42)))
 return A.build(link=not proto)
def homes():
 # One staircase and balcony mesh serves a wing. Instancing keeps moving shots affordable.
 variants=[bar('公寓  ·  生活阳台',0,0,64,15,6,3.63,m,north,style=1,proto=True) for m in ('sand','brick','clay','terracotta')]
 A=Mesh('院落  ·  庭院花坛和入口',group=north)
 def home(label,x,y,w,d,idx):
  long=d>85;length=3 if long else 2
  for j in range(length):
   ty=y+(d*.5-8.9)*(j*2/(length-1)-1)
   instance(variants[idx%4],label+'  ·  横翼',north,(x,ty,.02),((w-2.7)/64,1,1))
  sign=1 if idx%2 else -1
  instance(variants[idx%4],label+'  ·  侧翼',north,(x+sign*(w/2-9.5),y,.03),((d-29)/64,.86,1),pi/2)
  for xx in [-1,1]:
   A.box(x+w*.35*xx,y,-.05,3.6,d,.105,'stone')
  for j in range(length-1):
   ty=y+(d*.5-8.9)*((j+.5)*2/(length-1)-1)
   A.box(x,ty,-.04,w,4,.1,'stone')
   for ss in [-1,1]:
    A.box(x-7*sign,ty+ss*6.7,-.01,w*.42,6.5,.17,'turf')
    A.box(x-7*sign,ty+ss*6.7,.16,w*.41,1.58,.78,'hedge')
  # The number is set on a glazed stair core.
  if idx<16:
   lettering(str(idx)+'号楼',4.06,1.17,(x,y-d/2+.17,19.68),0,'ivory',north,False,.11)
 for i,k in enumerate([290855033,290855032,290855031,290855030,290855029,290855028,290855027,290855026,1434536793,291096993,290883463,290900532,290900534,290900535,290900537]):
  x1,x2,y1,y2=bounds(localways[k][1]);idx=i+1
  if idx==9:x1,x2,y1,y2=-532,-456,200,318
  home(('竹园' if idx<5 else '海棠' if idx<=10 else '丁香')+str(idx)+'号楼',(x1+x2)/2,(y1+y2)/2,x2-x1,y2-y1,idx)
 for i,(x,y,w,d) in enumerate([(-495,140,67,65),(-230,285,67,73)]):home('续建公寓',x,y,w,d,18+i)
 for x,y in [(-152,267),(-144,310),(-413,165)]:instance(variants[3],'学生公寓  ·  南翼',north,(x,y,.035))
 A.build()
 # Canteens follow three distinct facades in the campus gallery.
 for idx,(name,x,y,w,d,a,mat) in enumerate([('竹园餐厅',158,291,100,45,0,'cladW'),('海棠餐厅',-315,414,92,53,pi/2,'clay'),('丁香餐厅',-395,-378,68,63,0,'slat')]):
  A=Mesh(name,x,y,.08,a,north)
  A.box(0,0,0,w-1,d-1,15.4,mat);roof(A,0,0,15.4,w,d,2)
  for s in (-1,1):
   for j in range(3):
    z=.8+4.86*j
    for xx in mid(-w/2+6,w/2-6,19):
     A.box(xx,s*(d*.5-.36),z,(w-12)/19-.18,.64,3.21,glass())
     A.box(xx,s*(d*.5+.12),z,.12,.2,3.21,'al')
   for xx in grid(-w/2+6,w/2-6,8):
    A.box(xx,s*(d*.5+.83),.09,.81,3.06,16.71,'whitewash')
   A.box(0,s*(d*.5+.85),15.7,w-10,3.34,1.13,'whitewash')
   A.box(0,s*(d*.5+1.6),4.63,25,5,.43,'slat')
   for j in [-1,1]:
    for i in range(8):A.box(0,s*(d*.5+7-.47*i),0,22,.5,.145*(i+1),'concrete')
  for dx in grid(-w/2+10,w/2-10,12):A.box(dx,0,15.92,2,d*.55,.91,'slat')
  A.build()
  for side in [-1,1]:
   dist=side*(d/2+2.59)
   lettering(name,10.6,2.32,(x-dist*sin(a),y+dist*cos(a),6.97),a+(pi if side>0 else 0),'ink',north,True,.15,1.38)
 # North shopping street. Entrances, glazed shop fronts and projecting eaves.
 for side,x,yy in [(-1,-64,277),(1,54,272)]:
  for y,length in [(303,50),(388,82)]:
   bar('综合楼  ·  商业街',x,y,length,30,5,3.94,'cladW' if side<0 else 'sand',north,pi/2,2)
   F=Mesh('街面  ·  檐篷与玻璃店面',group=north)
   for j,fy in enumerate(mid(y-length*.5,y+length*.5,int(length//6))):
    m=pick(('claret','blue','teak','cyan','bronze2','shale'))
    F.box(x-16*side,fy,.1,2.25,5.94,3.5,glass())
    F.box(x-17.6*side,fy,3.25,1.3,5.98,.86,m)
    for dy in [-2.83,-1.21,0,1.21,2.83]:F.box(x-17.16*side,fy+dy,.1,.11,.07,3.23,'rim')
    F.box(x-18*side,fy,3.04,3.08,5.87,.11,'ivory')
    for k in range(4): F.box(x-18.29*side,fy-1.5+k,3.54,.16,.6,.19,'ivory')
   F.box(x-19*side,y,-.056,10,length,.15,'pavers')
   F.build()
 bar('校医院  ·  门诊楼',525,401,62,29,4,4.1,'ivory',north,style=2)
 bar('校医院  ·  东翼',514,448,39,34,4,4.1,'cream',north)
def teaching():
 # A, G and the staggered white studio bays of B.
 bar('巨构 A 楼',-454,6,141,28,5,4.15,'wall',school,style=2)
 bar('巨构 G 楼  ·  东连厅',388,1,218,28,5,4.14,'wall',school,style=2)
 bar('巨构 G 楼  ·  南北翼',415,-33,43,19,5,4.17,'brick',school,pi/2,2)
 bar('巨构 B 楼  ·  长廊',-316,-28.5,298,19,4,4.39,'wall',school,style=2)
 A=Mesh('巨构 B 楼  ·  架空工作室',group=school)
 for x in mid(-466,-168,10):
  A.box(x,-47,4.43,19,20.9,10.2,'cladW')
  for h in [5.1,9.65]:
   A.box(x,-57.54,h,17,.21,3.87,'g3')
   for z in [h+.9,h+2.7]:A.box(x,-57.71,z,17,.22,.124,'al')
   for xx in grid(x-8.5,x+8.5,9):A.box(xx,-57.7,h,.14,.19,3.87,'rim')
  for s in (-1,1):
   A.box(x+7.72*s,-55,.05,1.08,1.14,4.43,'ivory')
   A.box(x+9.35*s,-47,4.32,.68,21.91,10.62,'white')
  A.box(x,-47,14.6,19.4,21.73,.51,'rim')
  A.box(x,-47,15.11,18.6,21.03,.11,'terrace')
 A.build()
 # Glazed stair spines with projecting louvre stacks, and sun screens framing each opening.
 A=Mesh('巨构 A C F G  ·  格栅楼梯间',group=school)
 for xc,w,y,d in [(-454,141,6,28),(-154,135,0,20),(154,135,0,20),(388,218,1,28)]:
  for xx in mid(xc-w*.5,xc+w*.5,round(w/48)):
   for ss in [-1,1]:
    yf=y+ss*(d*.5+1.21)
    A.box(xx,yf,0,6.67,3.87,20.61,'g6')
    for z in grid(.65,20.3,23):A.box(xx,yf,z,7.66,4.58,.18,'rim')
    for x in [xx-2.9,xx+2.9]:A.box(x,yf+ss*2,.2,.21,.21,20.5,'al')
  for x in grid(xc-w*.5+1,xc+w*.5-1,round(w/7.44)):
   for j in range(5):
    z=j*4.02+1.11
    for h in range(6):A.box(x,y+d*.5+.51,z+h*.34,1.48,.46,.092,'slat')
  for xx in mid(xc-w/2,xc+w/2,4):A.box(xx,y,20.94,6.2,7.5,1.91,'concrete')
 for xx in grid(-102,358,62):
  for n in range(5):
   for r in (-1,1):
    y=-53+9.94*r
    if n>0:
     for h in range(6):A.box(xx,y,1.49+n*4.286+h*.358,1.23,.29,.087,'latte')
    A.box(xx+1.6,y,1.06+n*4.286,4.64,.44,.141,'sand')
 for x in [-98,-47,46,101,174,251,326]:
  for r in (-1,1):
   for z in grid(2,23,22):A.box(x,-53+10.65*r,z,9.26,.36,.14,'al')
 for x in grid(-109,357,50):
  A.box(x,-64.5,3.23,7.9,5,.21,'rim')
  for q in [-1,1]:A.cyl(x+3*q,-66.35,.02,.19,3.28,'al')
 A.build()
 for name,x,y,z in [('A',-515,20.55,18),('C',-214,10.54,17),('F',217,10.54,17),('G',488,15.6,17)]:
  lettering(name,1.87,2.37,(x,y,z),pi,'cream',school,False,.16)
 # 工程训练中心. Three-sided court with a shallow barrel vault and roof lights.
 bar('工程训练中心  ·  教学翼',177,143,144,22,3,5.5,'brick',school,style=2)
 for x in [114,240]:bar('工程训练中心  ·  侧廊',x,184,59,18,3,5.15,'cladW',school,pi/2)
 A=Mesh('工程训练中心  ·  拱形厂房',group=school)
 A.box(177,195,.1,108,38,14.36,'wall')
 for t in grid(0,1,12)[:-1]:
  a=t*38+176;b0=a+38/12
  z=lambda y:18-3.6*((y-195)/19)**2
  for xx in mid(122,232,11):
   A.quad([(xx-5,a,z(a)),(xx+5,a,z(a)),(xx+5,b0,z(b0)),(xx-5,b0,z(b0))],'ivory')
   A.quad([(xx+3.68,a,z(a)+.04),(xx+4.94,a,z(a)+.04),(xx+4.94,b0,z(b0)+.04),(xx+3.68,b0,z(b0)+.04)],'g5')
   A.beam((xx-5,a,z(a)),(xx-5,b0,z(b0)),.24,.19,'rim')
  for x in [122,232]:A.quad([(x,a,14.31),(x,b0,14.31),(x,b0,z(b0)),(x,a,z(a))],'cladW')
 for r in [-1,1]:
  for x in mid(124,230,22):
   A.box(x,195+19.21*r,3.4,4.08,.47,9.84,'g3')
   for z in [6,8.65,11.3]:A.box(x,195+19.46*r,z,4.12,.17,.16,'al')
 A.build()
 for x,y,w,d,a in [(360,203,121,18,0),(416,158,83,16,pi/2),(346,118,92,18,0),(314,148,41,27,pi/2),(385,161,46,13,0)]:
  bar('信远楼  ·  内院',x,y,w,d,5,4.25,'brickstone',school,a,2)
 A=Mesh('信远楼  ·  门廊',group=school)
 for x in grid(349,393,6):A.box(x,105,.05,1.52,6,22,'ash')
 A.box(371,105,21.81,46,8,2.24,'cladD')
 A.box(338,110,0,12,10,21.5,'g3')
 for h in grid(.3,21,11):A.box(338,110,h,12.45,10.47,.15,'al')
 A.build()
def offices():
 # Administration tower, offset opaque bays over a low horizontal annex.
 A=Mesh('行政楼  ·  交错窗扇与挑檐',group=admin)
 A.box(425,-162,.15,148,25.8,31.85,'sandtile')
 for s in [-1,1]:
  fy=-162+s*13.04
  for j in range(7):
   z=j*4.5+.28
   for i,x in enumerate(mid(353,497,36)):
    A.box(x,fy,z,3.98,.41,4.4,glass())
    A.box(x+(-1 if (i+j)%2 else 1)*.96,fy+.38*s,z+.08,1.13,.47,4.13,'clad' if (i+j)%3 else 'bronze')
    A.box(x+1.92,fy+.46*s,z,.125,.27,4.29,'blackmetal')
    A.box(x,fy+.54*s,z+3.01,3.96,.16,.109,'trim')
   A.box(425,fy+.29*s,z+4.29,145,1.46,.31,'slate')
  A.box(425+s*72.4,-162,0,3.26,27.1,32.47,'clad')
 roof(A,425,-162,32,148,26,3)
 A.box(422,-145,0,60,13,16.98,'clad')
 A.box(413,-121,0,18,59,13.4,'g1')
 for z in grid(.37,13,15):A.box(413,-121,z,19.14,59.8,.24,'rim')
 for z in grid(1,15.25,18):A.box(422,-138.15,z,61,.72,.26,'rim')
 A.box(425,-178,4.91,34,8,.37,'al')
 for x in grid(411,439,5):A.cyl(x,-181,.05,.41,5.08,'rim')
 A.box(425,-179,-.05,91,9,.14,'pavers')
 A.build()
 for x,y,w,d,a in [(293,-237,52,15,pi/2),(313,-220,30,15,0),(313,-255,30,15,0)]:
  bar('行政辅楼',x,y,w,d,3,4.83,'wall',admin,a,2)
 A=Mesh('行政辅楼  ·  外廊',group=admin)
 for x in grid(286,328,14):A.box(x,-263,.23,.5,1.87,14.6,'sand')
 A.box(307,-263,14.6,44,2.5,.67,'sand')
 A.build()
def research():
 # Aerial block locations are estimates inside the mapped envelope.
 # Warm perforated screens and dark window strips follow the university photo.
 def wing(label,x,y,w,d,f,a=0):
  A=Mesh(label,x,y,0,a,net)
  h=4.04*f
  A.box(0,0,.1,w,d,h,'recess')
  n=round(w/3.48);step=w/n
  for r in (-1,1):
   y0=r*(d/2)
   for j in range(f):
    z=.11+4.04*j
    A.box(0,y0+.4*r,z+3.63,w+1.58,1.15,.42,'bronze')
    A.box(0,y0+.61*r,z+4.07,w+1.7,1.1,.066,'champagne')
    for i,t in enumerate(mid(-w/2,w/2,n)):
     gl=pick(('g2','g3','g0','g1','g6','slateglass','glassgreen','g0'))
     A.box(t-.58,y0+r*.1,z+.11,step*.57,.29,3.48,gl)
     A.box(t-.58,y0+r*.33,z+1.28,step*.59,.12,.104,'blackmetal')
     A.box(t+step*.377,y0+r*.217,z+.054,.36,.54,3.55,'bronze2')
     A.box(t+step*.214,y0+r*.4,z+.016,.8,.42,3.59,'bronze')
     for h1 in range(11):A.box(t+step*.214,y0+r*.79,z+.113+.312*h1,.83,.49,.062,'champagne')
   for xx in grid(-w*.5,w*.5,n):
    A.box(xx,y0+.41*r,.16,.17,.86,h-.18,'bronze')
   A.box(w/2*r,0,.04,.5,d+.78,h,'g6')
   for h1 in grid(.5,h,5*f): A.box((w*.5+.56)*r,0,h1,.76,d+1.31,.19,'champagne')
   for yy in grid(-d/2,d/2,5):A.box((w*.5+.32)*r,yy,.11,.23,.21,h,'bronze2')
   for xx in (w*.21,-w*.21):
    A.box(xx,y0+r*.84,0,6,.79,h,'slateglass')
    for z in grid(0,h,f*2):A.box(xx,y0+r*1.28,z,6.26,.21,.114,'blackmetal')
    for t in grid(-3,3,4):A.box(xx+t,y0+r*1.31,.1,.106,.16,h,'blackmetal')
  roof(A,0,0,h,w+1.51,d+1.28,max(1,int(w/22)))
  A.build()
 wing('网安  ·  西翼',118,-290,132,29,10,pi/2)
 wing('网安  ·  东翼',231,-290,132,29,10,pi/2)
 wing('网安  ·  南主楼',174.5,-356,80,26,12)
 wing('网安  ·  中庭',174.5,-299,81,22,8)
 A=Mesh('网安  ·  连桥、庭院、报告厅',group=net)
 for y in [-243,-329]:
  for x in [142,207]:
   for z in (5.1,17.26):
    A.box(x,y,z,19,6.2,4.3,'g1')
    for h in [z,z+4.16]:A.box(x,y,h,20,6.39,.32,'bronze')
    for xx in grid(x-9,x+9,10):A.box(xx,y,z,.14,6.41,4.3,'bronze')
 A.box(174.5,-244,0,85,36,6.85,'g6')
 A.box(174.5,-244,6.8,85,38,.55,'rim')
 for xx in grid(133,216,39):A.box(xx,-225.89,0,.13,.32,6.8,'al')
 A.cyl(174.5,-251.2,7.3,22.26,12.4,'g1',96)
 for j in range(5):A.ring(174.5,-251.2,11.54+1.61*j,22.71,1.66,1.589,'bronze',112)
 A.cyl(174.5,-251.2,19.55,23.54,.41,'rim',112)
 A.cyl(174.5,-251.2,19.98,10.24,1.03,'slateglass',72)
 for r in [5,10.15,12,17,22]:A.ring(174.5,-251.2,21.02 if r<11 else 20,r,.135,.105,'rim')
 for t in loop(32):
  A.rod((174.5+22.8*cos(t),-251.2+22.8*sin(t),7.25),(174.5+21.58*cos(t+.18),-251.2+21.58*sin(t+.18),11.78),.16,'al')
 A.box(174.5,-226,6.69,58,14,.38,'trim')
 for y in [-206,-278,-326,-380]:
  A.box(174.5,y,-.08,81,21,.178,'pavers')
  for x in [146,203]:
   A.box(x,y,.104,16,14,.42,'cream');A.box(x,y,.53,15,13,.81,'hedge')
 for x in [110,238]:A.box(x,-366,.1,13,9,4.11,'slat')
 A.build()
 # Sinuous campus landmark with a second rising ribbon and circular nodes.
 A=Mesh('网安北庭  ·  双曲线景观',174.5,-213,.12,pi,net)
 A.box(0,0,0,22,3,.63,'trim')
 def wave(t,k):return (9.2*t,k*.56*cos(t*pi),3.22+k*(2.23*cos((t-.15)*pi))+.77*t*t)
 for k in [-1,1]:
  for j in range(64):
   t=j/32-1;p=wave(t,k);q=wave(t+1/32,k)
   A.beam(p,q,.19,1.11,'rim' if k>0 else 'champagne')
 A.rod((-1,-.91,.75),(7,-.91,6.18),.085,'al')
 for j in range(3):
  x=1+j*2;z=.75+(x+1)*5.43/8
  for a,c in zip(grid(0,pi,8),grid(0,pi,8)[1:]):A.cyl(x,-.91,z-.22*cos(a),.22*sin(a),.22*(cos(a)-cos(c)),'rim',12,.22*sin(c))
 A.build()
def lakeside():
 A=Mesh('人工湖  ·  曲岸与木栈道',group=west)
 # Follow the water polygon, then add the landscaped island and the western basin.
 from mathutils.geometry import tessellate_polygon
 def lake(pts):
  pts=[Vector((x,y,.077)) for x,y in pts]
  tris=tessellate_polygon([pts]);A.add(pts,tris,'pool')
  for p,q in zip(pts,pts[1:]+pts[:1]):
   A.line(*p.xy,*q.xy,.07,1.44,.195,'concrete')
   A.line(*p.xy,*q.xy,.26,.42,.21,'cream')
 lake(localways[290863299][1][:-1])
 lake([(-493,-122),(-489,-141),(-460,-147),(-429,-150),(-404,-146),(-361,-151),(-355,-136),(-371,-116),(-385,-93),(-426,-96),(-441,-106),(-471,-101)])
 lake([(-576,-107),(-549,-99),(-518,-115),(-529,-143),(-544,-161),(-593,-143),(-600,-127)])
 for x,y in [(-420,-123),(-454,-129),(-543,-123)]:
  A.cyl(x,y,.08,7,.37,'grass',21)
  for t in loop(12):A.cyl(x+5*cos(t),y+5*sin(t),.32,u(.6,1.5),u(.46,1.72),'hedge',9,.6)
 for i in range(50):A.box(-401,-91-i*1.34,.3,3.52,1.3,.23,'teak')
 for s in [-1,1]:
  for y in grid(-156,-92,30):A.box(-401+s*1.51,y,.14,.13,.13,1.41,'trim')
  A.box(-401+s*1.51,-124,1.55,.16,66,.114,'wood')
 A.build()
 A=Mesh('大学生活动中心  ·  水岸红墙与外廊',-607,-85,.05,group=west)
 A.box(-19,0,0,18,60,23.4,'cladW')
 A.box(0,-20,0,55,21,21,'cladW')
 A.box(12,-5,0,31,42,17.88,'claret')
 A.box(15,12,.32,19,24,7.58,'g1')
 A.box(12,19,8,31,9,10.2,'clay')
 for y in [-16,-6,4,14]:
  for z in [5,10]:A.box(27.68,y,z,.21,6.3,3.2,'g1')
 for xx in [-24,-19,-14]:
  for z in grid(3,18,4):A.box(xx,30.14,z,.97,.32,3.4,'g1')
 for z in [0,20.5,23.3]:
  for y in [-28,26]:A.box(0,y,z,55,1.17,.72,'white')
 for x in grid(-23,27,7):A.box(x,-.12,23.21,.65,55,.71,'rim')
 for j in range(52):A.box(27.59,-1,.51+j*.34,.104,49,.043,'rust')
 A.build()
 # Paired running tracks and sports grounds to the west of the dormitories.
 for xx,yy in [(-626,317),(-617,-255)]:
  A=Mesh('运动场  ·  弯道、看台与足球场',xx,yy,group=west)
  for s in [-1,1]:
   A.cyl(0,s*42,.017,45,.063,'track',80)
   A.cyl(0,s*42,.082,35.7,.064,'court',80)
  A.box(0,0,.081,90,84,.039,'track');A.box(0,0,.146,71.5,84,.017,'court')
  for j in range(9):
   r=35.9+1.1*j
   for s in (-1,1):
    A.box(s*r,0,.17,.067,84,.032,'white')
    A.ring(0,s*42,.17,r,.087,.021,'white',60,0 if s>0 else pi,pi)
  for j in range(14):A.box(0,(j-6.5)*7.39,.2,65,7.39,.052,'grass' if j%2 else 'turf')
  A.ring(0,0,.252,9.15,.17,.021,'white',60)
  for s in (-1,1):
   A.box(s*32.4,0,.26,.18,103.6,.014,'white')
   for y in [-51.8,0,51.8]:A.box(0,y,.26,65,.185,.018,'white')
   A.box(0,s*35.5,.26,40,.175,.02,'white')
   for m in [-1,1]:A.box(m*20,s*43.8,.26,.165,16.51,.019,'white')
   for j in range(12):A.box(s*(50+.66*j),0,0,.7,77,.33+j*.31,'concrete' if j%4 else 'blue')
  A.build()
def details():
 A=Mesh('图书馆  ·  双层幕墙、檐下灯带与窗扇',-132,-125,group=centre)
 for t in loop(80):
  for z in [4.5,9.79,15.11,20.43]:
   A.box(17.73*cos(t),17.73*sin(t),z,.13,1.42,.105,'rim',t)
   if cos(t)>.1 or sin(t)<0:
    A.box(17.69*cos(t),17.69*sin(t),z+2.63,.076,1.39,.087,'slat',t)
    A.box(17.65*cos(t),17.65*sin(t),z,.1,.046,5.21,'rim',t)
  if not round(t*80/tau)%5:A.cyl(17.91*cos(t),17.91*sin(t),.11,.39,4.31,'white',16)
 for y in grid(-7.12,1.9,9):
  A.box(18.92,y,.2,.14,.95,2.91,glass())
  A.box(19.02,y,.22,.086,.072,2.95,'rim')
  for z in [.4,1.35,2.94]:A.box(19.012,y,z,.09,.98,.064,'rim')
  A.box(19.14,y+.14,.85,.094,.051,1.11,'al')
  A.box(20.72,y,3.61,1.68,.134,.069,'glow')
 # A dark strip under the eave and pale lobby braces.
 A.box(23.36,-1.72,3.38,.128,11.7,.59,'enameled')
 for y in [-6.1,.93]:
  for s in [-1,1]:A.rod((21.9,y,.08),(22,y+s*1.32,3.76),.145,'white',12)
 for y in grid(14.1,35.13,15):
  for z in [1.35+i*4.68 for i in range(5)]:A.box(32.371,y,z,.067,.067,1.77,'al')
 for z in grid(0,25.69,28):A.box(23.68,13.55,z,16.42,.139,.021,'latte')
 for j in range(4):
  for xx in mid(-149,-8,76):
   if rnd.random()<.25:A.box(xx,-15.35,2.5+j*5.98,1.64,.051,1.24,'glasswarm')
 for x in [-123,-96,-69,-42]:
  A.box(x,7,26.87,11.78,5.2,.078,'slateglass')
  for m in grid(x-5.9,x+5.9,9):A.box(m,7,26.95,.089,5.36,.068,'rim')
  A.box(x,7,26.95,12,.09,.051,'al')
 for x in [-38,-72,-106,-140]:
  for s in [-1,1]:
   for k in range(5):A.box(x+s*(7.92-k*.58),-37.37,4.3,.072,.24,10.11,'slat')
 for x in grid(-150,-22,8):
  for y in [27,-5]:
   A.box(x,y,25.82,2.4,4.27,.76,'slat')
   for yy in [-1,1]:A.cyl(x,y+yy,26.58,.76,.083,'trim',16)
 A.build()
 lettering('西安电子科技大学图书馆',9.77,.36,(-108.54,-126.7,3.69),pi/2,'letter',centre,False,.041,1.52)
 A=Mesh('图书馆  ·  前坪、地砖和阅览座椅',group=centre)
 for x in grid(-99,-67,17):
  A.box(x,-125,.073,.025,48,.011,'ash')
 for y in grid(-149,-101,24):A.box(-83,y,.073,32,.038,.014,'ash')
 for x in [-91,-78,-65]:
  for y in [-146.4,-103.3]:
   A.box(x,y,.09,5.6,1.85,.39,'cladW');A.box(x,y,.48,5.35,1.63,.36,'hedge')
   for j in range(32):
    A.cyl(x+u(-2.55,2.55),y+u(-.7,.7),.79,.14,u(.13,.24),pick(('brickred','white','yellow')),5)
 for x,y in [(-92,-140.4),(-92,-112.8)]:
  A.box(x,y,.1,.58,2.2,.58,'concrete');A.box(x,y,.48,.31,2,2.06,'blackmetal')
  A.box(x+.17,y,.88,.079,1.89,1.45,'blue')
  for k in range(6):A.box(x+.218,y,.98+k*.139,.019,1.63,.028,'rim')
 A.build()
 A=Mesh('钟楼广场  ·  红铜栏杆和踏步',group=centre)
 for s in [-1,1]:
  for k in [1,8.15,17.92,24.3,33.2,41.72]:
   x=s*k
   for j in range(11):
    y=36.2-1.24*j;z=.46+j*.481
    A.rod((x,y,z),(x,y,z+1.08),.042,'al')
   A.rod((x,36.2,1.54),(x,23.8,6.35),.066,'al')
  for i in range(5):
   for x in [30,57]:
    A.box(s*x,22.92,7.46+2.11*i,25.1,.076,.072,'slate')
  for y in range(75,235,20):
   x=-4+s*57.88
   for k in range(5):A.box(x+k*.146,y,.44,.126,3.7,.088,'wood')
   for k in [-1,1]:A.box(x+.32,y+k*1.52,.11,.7,.21,.38,'ash')
   A.cyl(x,y-3,.14,.36,1.04,'trim',12);A.cyl(x,y-3,1.18,.401,.081,'rim',12)
 for y in range(81,244,2):A.box(-4,y,.099,31,.029,.019,'ash')
 for x in grid(-19.6,11.6,13):A.box(x,161,.099,.034,164,.019,'ash')
 for x in [-14.45,6.45]:
  for j in range(6):A.box(x+j*.085,158,.111,.045,174,.021,'latte')
 A.build()
 # Bowl plaza, glass doors, external walkway and the joints between copper panels.
 A=Mesh('远望谷  ·  环形灯槽与分格檐板',487.5,-348,0,radians(-54.5),centre)
 for t in loop(168):
  A.box(54.92*cos(t),54.92*sin(t),23.32,.43,1.97,.102,'rim',t)
  if abs(t-1.5*pi)<.61:
   for z in [5.55,6.65]:A.box(43.02*cos(t),43.02*sin(t),z,.151,1.65,.065,'rim',t)
   A.box(43.22*cos(t),43.22*sin(t),5.27,.14,.143,1.81,'al',t)
   A.box(51.42*cos(t),51.42*sin(t),4.51,4.15,.155,.15,'glow',t)
  for r in (16,27.4,42,52):
   A.box(r*cos(t),r*sin(t),23.373,.094,.096,.093,'ash',t)
 for r in (12,24):A.ring(0,0,24.48,r+.81,.087,.049,'rim',164)
 for r in [2,4,6,8,12,14,16,19,21,24,26,28,31]:A.ring(0,-100,.156,r,.067,.012,'ash',96)
 for j in range(64):
  t=j*tau/64
  A.line(11*sin(t),-100+11*cos(t),32.4*sin(t),-100+32.4*cos(t),.168,.055,.021,'rough')
  if j%4==1:
   x=32*sin(t);y=-100+32*cos(t)
   A.cyl(x,y,.185,.139,.91,'trim',10);A.cyl(x,y,1.087,.14,.072,'ivory',10)
 for s in [-1,1]:
  for n in [0,1,2]:
   x=s*(20+6*n)
   A.box(x,-72,.16,5.56,1.71,.51,'ivory')
   A.box(x,-72,.67,5.21,1.52,.61,'hedge')
  for j in range(8):A.box(s*13.81,-60+j*.92,0,1.64,.84,2.57+j*.32,'white')
  for t in grid(-1.25,1.25,20):
   a=t+(0 if s==1 else pi)
   A.box(54.85*cos(a),54.85*sin(a),5.44,.18,.172,1.08,'al',a)
 A.ring(0,0,23.61,54.55,.21,.05,'champagne',180)
 A.build()
def streets():
 # Park the trees outside buildings, lawn paths and two critical camera approaches.
 for name in ['07  银杏与行道树','09  林带']:
  for obj in list(b.data.collections[name].objects):
   x,y,_=obj.location
   if (-692<x<-550 and -363<y<460) or (-539<x<-487 and -160<y<-86) or (-72<x<-19 and -202<y<-135) or (-122<x<-79 and -160<y<-110) or (114<x<229 and -217<y<-121) or (355<x<400 and -439<y<-395) or (100<x<265 and 129<y<222) or (-650<x<612 and abs(y)>553 and abs(y)<801) or (522<x<591 and 395<y<472) or (268<x<339 and -275<y<-226 and y<-230 and x>275) or (98<x<450 and 449<y<465):
    b.data.objects.remove(obj,do_unlink=True)
 A=Mesh('路缘  ·  路口、交通线与树池',group=roads)
 def plant(x,y,s=1.1,kind=None):
  k=pick([0,1,2,6,7]) if kind is None else kind
  r=s*u(.78,1.16)
  instance(b.data.meshes['树冠 %02d'%k],'新植  ·  街道和院落',roads,(x,y,.015),(r,r,r*u(.91,1.2)),u(0,tau))
 for y in [239,331,467,-78,-176]:
  for j in range(-500,475,10):
   if -96<j<85 and y>100 or y==-176 and -293<j<276 or y==-78 and -116<j<345:continue
   plant(j,y+u(5.8,7.1),.86)
 for i in range(185):
  x=u(-490,443);y=u(80,478)
  if -362<x<-100 and y<211 or 263<x<437 and 227<y<323 or -281<x<-104 and 177<y<240:plant(x,y,1.33)
 for x,y in [(-341,250),(-91,246),(87,242),(-417,-79),(-94,-77),(87,-78),(264,-177),(340,-79),(270,240),(-98,330),(85,331)]:
  for s in [-1,1]:
   for n in range(10):
    A.box(x+12*s,y-3.8+n*.84,.066,5.2,.42,.013,'chalk')
    A.box(x-3.8+n*.84,y+11*s,.063,.42,5.2,.018,'chalk')
 for x in [-539,-279,-97,86,264,447]:
  for j in range(68):
   y=-402+12.4*j
   if -274<y<-64 and x<0:continue
   if -25<y<25:continue
   if x==264 and y<-358:continue
   plant(x+7,y,.96)
 for x in [-480,-411,-350,-257,-217,-165,-115,-69,-18,31,62]:
  for y in [-191,-220,-251,-282]:
   if x<-300 and y<-213:continue
   if x<-140 and y<-180:continue
   plant(x+u(-7,7),y+u(-9,9),1.18)
 for i in range(78):
  x=u(98,242);y=u(-172,-90)
  if abs(x-170)>31 and y<-126 or y>-116:plant(x,y,.9)
 for yy in [360,297,274]:
  for s in (-1,1):
   for i in range(3):
    x=-4+s*(26+3*i)
    A.box(x,yy,.055,1.21,13.6,.54,'hedge')
 for y in grid(268,449,17):
  for x in [-13,6]:
   A.cyl(x,y,.075,1.51,.2,'stone')
   A.cyl(x,y,.271,1.24,.27,'hedge')
   plant(x,y,.72,3)
 for x in [-17,9]:A.box(x,352,.015,.34,211,.28,'cream')
 for x in [-11,-7,-3,1]:
  for y in range(279,459,20):
   A.box(x,y,.091,2.96,16.3,.079,'grass')
 A.box(-4,349,.022,7.1,201,.1,'pavers')
 for y in [-417,-407]:
  A.line(88,y,252,y,.01,1.59,.051,'paving')
 for x in [97,110,126,143,158,174,191,205,220,238]:
  plant(x,-393,.7,1)
 for y in [-116,-142,-185,-199]:
  for s in [-1,1]:
   A.box(173.5+s*23,y,.02,8.52,6.1,.18,'pavers')
   A.box(173.5+s*23,y,.18,8.17,5.47,.86,'hedge2')
 A.box(174,-200,.061,59,46,.05,'stone')
 A.box(174,-152,.04,18,37,.1,'pavers')
 for j in [-1,1]:
  for x in range(296,337,11):A.box(x,-137+j*15,-.04,3,33,.17,'stone')
  for y in [-226,-256,-284,-311]:
   A.box(265+j*5.7,y,.051,2.21,27,.13,'terrace')
 # Double-height paths on the axis and a layered plaza to the east of the library.
 for r in [11,22,33,44,55]:
  A.ring(-7,-146,.088,r,1.11,.043,'pavers',72,pi,pi)
 for j in range(10):
  t=j*pi/9
  A.line(-7-9*cos(t),-146-9*sin(t),-7-55*cos(t),-146-55*sin(t),.066,.82,.042,'paving')
 for y in range(70,280,20):
  for x in [106,257]:A.box(x,y,-.038,2.8,18.54,.096,'paving')
 # Discreet campus benches, glazed bus shelters and paving.
 for x,y in [(-117,-79),(42,-82),(219,-82),(341,33),(-219,25),(311,235),(-121,252),(361,-183),(-232,-176)]:
  A.box(x,y,.063,15,3.92,.17,'pavers')
  A.box(x,y,3.52,14,4,.21,'slateglass')
  for xx in grid(x-6.7,x+6.7,4):A.box(xx,y-1,.21,.14,.14,3.47,'al')
  for xx in [x-5.1,x+5.1]:
   A.box(xx,y-1.06,.63,2.8,.12,2.22,'cobalt')
   A.box(xx,y,.46,3,.5,.26,'slat')
  A.box(x,y+1.97,3.18,14,.22,.55,'blue')
 A.build()
 # Small, modelled vehicles along secondary streets.
 cars=[]
 for m in ['ivory','white','blue','slate','denim','wine']:
  D=Mesh('小型车',group=roads)
  D.box(0,0,.32,4.45,1.83,.57,m);D.box(-.15,0,.88,2.54,1.64,.63,'g6')
  D.box(-.15,0,1.49,2.53,1.72,.087,m)
  for s in [-1,1]:
   D.box(-.24,s*.83,.86,.12,.12,.62,m)
   for r in [-1,1]:
    D.rod((r*1.44,s*.71,.35),(r*1.44,s*.98,.35),.34,'coal',12)
    D.rod((r*1.44,s*.97,.35),(r*1.44,s*.997,.35),.193,'al',10)
    D.box(s*2.237,r*.64,.59,.077,.43,.17,'rim' if s>0 else 'red')
  cars.append(D.build(link=False))
 for x,y,count,ang in [(-231,-82,16,0),(-398,-81,8,0),(194,-71,13,0),(279,-90,8,0),(390,-183,11,0),(115,264,12,0),(-421,332,9,0),(277,-234,6,pi/2),(98,-267,10,pi/2),(-307,-126,7,pi/2),(-374,-241,7,pi/2)]:
  for j in range(count):
   if u(0,1)<.23:continue
   instance(pick(cars),'路旁停车',roads,(x+cos(ang)*j*4.5,y+sin(ang)*j*4.5,.091),1,ang+pi*.36)
def skyline():
 # Low-rise context, set well behind the site. Repeated geometry is instanced.
 towers=[]
 for i in range(12):
  D=Mesh('远景楼栋',group=city)
  w,d=pick([23,37,52,61]),pick([22,17,28])
  f=pick([5,7,9,11,14,16,18,20]);h=f*3.2
  col=pick(['sand','brick','slat','cream','concrete','cladW','wall'])
  D.box(0,0,0,w,d,h,col)
  for j in range(f):
   D.box(0,0,.93+3.2*j,w+1.11,d+1.11,1.99,pick(['g6','g2','g5','g1']))
   D.box(0,0,2.57+3.2*j,w+.4,d+.4,.28,'concrete')
  for xx in grid(-w/2,w/2,round(w/3.67)):D.box(xx,0,.3,1.08,d+1.54,h,col)
  for yy in grid(-d/2,d/2,round(d/4.06)):D.box(0,yy,.3,w+1.54,1.08,h,col)
  D.box(0,0,h,w+1,d+1,.76,'concrete');D.box(0,0,h+.76,w*.29,d*.33,3.38,'ash')
  towers.append(D.build(link=False))
 for i in range(134):
  t=i*tau/134;r=u(975,1740)
  x,y=r*cos(t),r*sin(t)
  for j in range(rnd.randint(2,5)):
   k=pick(towers)
   instance(k,'远景组团',city,(x+63*(j%3),y+69*(j//3),0),(1,1,u(.68,1.39)))
 for y in [-614,-690,-768,617,707]:
  for x in range(-686,677,80):
   if abs(x)<125 or u(0,1)<.22:continue
   instance(pick(towers),'外围楼群',city,(x+u(-8,8),y+u(-9,9),0),(1,1,u(.45,1.04)))
 for i in range(3):
  A=Mesh('环城薄雾',group=city)
  r=2400+i*590
  def point(t):
   return (r*cos(t),r*sin(t),max(45,69+43*i+24*sin(13*t+i)+23*sin(29*t)+11*sin(67*t)+9*cos(99*t)+u(-6,6)))
  pts=[point(t) for t in loop(1152)]
  for a,c in zip(pts,pts[1:]+pts[:1]):A.quad([(*a[:2],-4),a,c,(*c[:2],-4)],['range0','range1','range2'][i])
  A.build()
def infill():
 # Restrict the tree rows to the public realm, then layer the edge of the water.
 types=['07  银杏与行道树','09  林带',roads]
 for group in types:
  for ob in list(b.data.collections[group].objects):
   if not ob.data.name.startswith('树冠'):continue
   x,y,z=ob.location
   if hypot(x-487.5,y+348)<63 or (424<x<526 and -477<y<-399) or (375<x<433 and -438<y<-386) or (350<x<506 and -184<y<-135) or (98<x<250 and -382<y<-218) or (168<x<204 and -224<y<-113):
    b.data.objects.remove(ob,do_unlink=True)
 def tree(x,y,sz=1):
  r=sz*u(.83,1.11)
  instance(b.data.meshes['树冠 %02d'%pick([0,1,1,2,2,3,5,6,7])],'林缘',roads,(x,y,.013),(r*1.19,r*1.19,r),u(0,tau))
 for j in range(84):
  for y in [-178,-87]:
   x=u(-532,-311)
   tree(x,y+u(-3,3),u(.62,1.04))
  tree(u(-541,-320),u(-304,-190),1.24)
  tree(u(-587,-518),u(-49,22),.89)
  tree(u(-559,-390),u(29,98),1.07)
 for i in range(135):
  x,y=u(-796,-673),u(-517,513)
  for j in range(7):tree(x+u(-23,23),y+u(-23,23),1.7)
 for i in range(380):
  tree(u(-1020,-751),u(-800,723),1.85)
  tree(u(-520,548),u(535,935),1.57)
 for j in range(46):
  x=u(-650,-569)
  tree(x,u(-174,-155),.87)
  tree(x,u(-40,61),1.07)
 for x,y in [(-420,-123),(-453,-129),(-543,-123)]:
  for t in loop(7):tree(x+3.8*cos(t),y+3.8*sin(t),u(.52,1))
 for i in range(11):
  x=-479+10*i
  tree(x,-154+1.2*sin(i),.56)
 for x in [108,125,142,159,178,198,206,217,236]:
  for y in [-193,-211]:
   if 152<x<196:continue
   tree(x,y,.71)
 for x in range(352,504,9):tree(x,-134,.9)
 for j in range(35):
  tree(360+u(0,44),u(-306,-190),.93)
  tree(u(278,332),u(-346,-278),1.22)
 for y in range(-156,-52,10):
  tree(-319,y,.86)
  tree(-552,y,1.01)
 for x in range(-521,-106,12):
  for y in [337,469]:tree(x,y,1.04)
 for x in range(90,452,11):
  for y in [335,469]:tree(x,y,1.03)
 A=Mesh('湖岸  ·  绿篱和堤石',group=west)
 for x,y in localways[290863299][1]:
  for i in range(5):
   t=u(0,tau)
   A.cyl(x+1.8*cos(t),y+1.8*sin(t),.17,u(.58,1.65),u(.41,1.03),pick(['loam','hedge','bush','hedge2']),7,.64)
 for x in grid(-519,-311,18):
  for y in [-178,-83]:A.box(x,y,.026,7,1.3,.63,'hedge')
 for x in mid(-466,-168,10):
  # Pattern the return walls of the studio cantilevers.
  for k in [-1,1]:
   for z in [5.3,9.9]:
    for y in [-42,-46,-50,-54]:
     A.box(x+9.63*k,y,z,.17,3.08,3.36,'g1')
     for zz in [z+.96,z+2.72]:A.box(x+9.78*k,y,zz,.11,3.23,.11,'slat')
   for zz in grid(4.7,14,11):A.box(x+9.77*k,-47,zz,.086,19.7,.029,'concrete')
 A.build()
 A=Mesh('科研楼  ·  台阶、花坛和门厅',group=net)
 # Animated reflection in recessed glass. Full-height doors with metal profiles.
 for i in range(28):
  x=174.5+(i-13.5)*2.76
  A.box(x,-225.62,.11,2.64,.31,5.93,pick(['g1','g3','g6','slateglass','g2']))
  A.box(x+1.3,-225.38,.21,.12,.21,5.94,'al')
  for z in [1.36,3.96,5.94]:A.box(x,-225.38,z,2.76,.19,.118,'al')
  if 8<i<19:
   A.box(x,-225.25,.46,.1,.13,3.47,'rim')
   for s in [-1,1]:A.box(x+s*.26,-225.09,1.08,.052,.09,1.28,'rim')
 for z in [1.74,1.83]:A.box(174.5,-225.21,z,72,.071,.063,'enameled')
 for x in grid(147,202,14):
  A.box(x,-222,6.57,.19,6.38,.18,'rim')
  A.box(x,-220,6.45,.22,1.72,.061,'glow')
 for h in range(4):A.box(174.5,-219.5-h*.65,.11,46-h*.27,.66,.09*(h+1),'terrace')
 for k in [-1,1]:
  x=174.5+k*18.4
  A.box(x,-221.4,.3,1.65,1.93,6.35,'cladD')
  A.box(x,-220.3,3.12,1.62,.16,2.78,'g2')
  for j in range(14):A.box(x,-220.16,3.36+.14*j,1.29,.11,.029,'rim')
 for k in [-1,1]:
  A.box(174.5+k*7.27,-211.07,.15,7.64,1.52,.41,'hedge')
  for j in range(112):
   A.cyl(174.5+k*(3.5+7.3*rnd.random()),-211.1+u(-.62,.62),.47,.157,u(.13,.39),pick(['red','yellow','ivory','brickred']),6,.21)
 for yy in [-257,-270]:
  for dx in [-1,1]:A.box(174+dx*32,yy,.08,6.55,14.3,.73,'hedge')
 for j in range(10):
  for i in range(6):
   if u(0,1)<.36:continue
   x=166.8-j*.37;z=1.19+.57*i
   A.box(x,-212.6+.09*(i%2),z,.32,u(.49,1.45),.5,'rim' if (j+i)%3 else 'slat')
 for k in range(4):
  A.beam((181.4+.36*k,-212.86,5.06-k*.42),(183.92+.39*k,-212.86,8.7-k*.42),.13,.3,'champagne')
 for z in grid(12,19.16,10):A.ring(174.5,-251.2,z,23.54,.038,.032,'bronze2',98)
 for a in loop(64):
  A.rod((174.5+23.55*cos(a),-251.2+23.55*sin(a),11.62),(174.5+23.55*cos(a),-251.2+23.55*sin(a),19.32),.024,'bronze2',5)
 A.build()
 A=Mesh('行政立面  ·  端厅和草坪',group=admin)
 for x in [350.85,499.75]:
  A.box(x,-162,.2,.92,13.3,31.96,'slateglass')
  for y in grid(-168.56,-155.44,5):A.box(x,-1+y,.19,1.28,.16,31.6,'al')
  for h in grid(.6,31.7,14):A.box(x,-162,h,1.31,14,.13,'al')
  for h in grid(.6,31.8,31):
   for y in [-172,-152]:A.box(x,y,h,1.31,6.12,.042,'bronze')
 for x in grid(355,495,14):
  for y in [-165,-157]:
   A.box(x,y,32.54,6.72,1.86,.19,'slat')
   for j in [-1,0,1]:A.box(x+j*2.29,y,32.76,2.22,1.67,.1,'slateglass')
 for x in [-1,1]:
  A.box(414+x*41,-124,.04,48,22,.09,'grass')
  for y in [-117,-130]:A.box(414+x*41,y,.114,45,1.47,.66,'hedge')
 A.build()
 # Art-directed housing in the far view, outside the university.
 apt=bar('远景住宅',0,0,61,16,9,3.03,'concrete',city,0,1,True)
 for y in range(-492,555,76):
  for x in [-813,-918,-1015]:instance(apt,'西侧背景住宅',city,(x,y,0),(1,1,u(1.12,2.37)))
 for x in range(-412,419,87):
  for y in [-617,-702]:instance(apt,'南侧背景住宅',city,(x,y+22,0),(1,1,u(1.26,2.72)))

for fn in [homes,teaching,offices,research,lakeside,details,streets,skyline,infill]:
 print('Building',fn.__name__,flush=True);fn()
for f in list(b.data.fonts):
 if f.filepath and f.filepath!='<builtin>':b.data.fonts.remove(f,do_unlink=True)
assert not b.utils.blend_paths(absolute=True,packed=False)
print('Geometry',len(sc.objects),len(b.data.meshes),sum(len(k.polygons) for k in b.data.meshes if k.users),flush=True)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(base/'build'/'setting.blend'),compress=True)
