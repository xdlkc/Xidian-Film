"""Measured changes to the self-contained East Gate edition. Hosted Colab only."""
from finish_gate import film,P,sys
from math import sin,cos,pi,tau,sqrt,radians,atan2
import random,os,json,hashlib
import bpy as b,bmesh
import numpy as np
from mathutils import Vector,Matrix
from PIL import Image
import cv2
root=P('/content')
src=root/'campus.blend'
assert film.digest(src)=='3affa3356c7d1174b7979db64c9227566ac1e4f8509b9b98282eb801b5a9f70e'
b.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=b.context.scene
assert not b.utils.blend_paths(absolute=True,packed=False) and not len(b.data.texts)
sc.frame_set(1)
rng=random.Random(1931)
U=rng.uniform
def loc(name,x,y,z=0):
    global collection,xy
    collection=b.data.collections.new('24 · '+name)
    sc.collection.children.link(collection);xy=(x,y,z)
def target(name):
    obs=[ob for ob in sc.objects if ob.name.startswith(name)]
    assert len(obs)==1,(name,len(obs))
    return obs[0]
def drop(name):
    b.data.objects.remove(target(name),do_unlink=True)
def remove(ob,match):
    me=ob.data
    bm=bmesh.new();bm.from_mesh(me)
    gone=set()
    for f in bm.faces:
        v=f.calc_center_median()
        if match(v.x,v.y,v.z,me.materials[f.material_index].name):
            gone.update(f.verts)
    assert gone,ob.name
    print('remove',ob.name,len(gone))
    bmesh.ops.delete(bm,geom=list(gone),context='VERTS')
    bm.to_mesh(me);bm.free();me.update()
def rgb(h):
    return tuple((int(h[i:i+2],16)/255.)**2.2 for i in (0,2,4))+(1.,)
M={m.name:m for m in b.data.materials}
def stone_mat(name,lo,hi,scale=7,grain=110,bump=.006,metal=0):
    mat=b.data.materials.new(name)
    mat.diffuse_color=rgb(hi);mat.use_nodes=True
    t=mat.node_tree
    add=t.nodes.new
    sh=t.nodes.get('Principled BSDF')
    sh.inputs['Roughness'].default_value=.71 if not metal else .39
    sh.inputs['Metallic'].default_value=metal
    def wire(a,z): t.links.new(a,z)
    geo=add('ShaderNodeNewGeometry');geo.location=(-1100,30)
    def tex(f,y):
        node=add('ShaderNodeTexNoise');node.location=(-850,y)
        node.inputs['Scale'].default_value=f;node.inputs['Detail'].default_value=4
        node.inputs['Roughness'].default_value=.68
        wire(geo.outputs['Position'],node.inputs['Vector'])
        return node.outputs['Fac']
    coarse=tex(scale,420);fine=tex(grain,-130)
    mix=add('ShaderNodeMixRGB');mix.location=(-610,340);mix.inputs[0].default_value=.54
    wire(coarse,mix.inputs[1]);wire(fine,mix.inputs[2])
    ramp=add('ShaderNodeValToRGB');ramp.location=(-380,490)
    for e,pos,tone in zip(ramp.color_ramp.elements,[.32,.68],[lo,hi]):
        e.position=pos;e.color=rgb(tone)
    wire(mix.outputs[0],ramp.inputs[0]);wire(ramp.outputs[0],sh.inputs['Base Color'])
    rough=add('ShaderNodeBump');rough.location=(-360,20)
    rough.inputs['Strength'].default_value=.33;rough.inputs['Distance'].default_value=bump
    wire(fine,rough.inputs['Height']);wire(rough.outputs[0],sh.inputs['Normal'])
    M[name]=mat
class Mesh:
    def __init__(self,name):
        self.name=name;self.v=[];self.faces=[];self.ids=[];self.mats={}
    def add(self,v,faces,mat):
        start=len(self.v)
        self.v.extend(v)
        for face in faces:
            self.faces.append(tuple(start+k for k in face))
            self.ids.append(self.mats.setdefault(mat,len(self.mats)))
    def box(self,x,y,z,w,d,h,mat):
        pts=[(x+a*w/2,y+c*d/2,k) for k in (z,z+h) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.add(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    def cyl(self,x,y,z,r,r2,h,mat,n=24):
        v=[(x+sin(tau*i/n)*a,y-cos(tau*i/n)*a,k) for k,a in ((z,r),(z+h,r2)) for i in range(n)]
        fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        self.add(v,fs,mat)
    def emit(self,rounding=0):
        m=b.data.meshes.new(self.name);m.from_pydata(self.v,[],self.faces)
        for key in self.mats:m.materials.append(M[key])
        m.polygons.foreach_set('material_index',np.array(self.ids,dtype=np.int32))
        m.update()
        ob=b.data.objects.new(self.name,m);collection.objects.link(ob)
        ob.location=xy
        if rounding:
            mod=ob.modifiers.new('磨边','BEVEL')
            mod.width=rounding;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.70
        return ob
    def rod(self,p,q,r,m,n=8,r2=None):
        p=Vector(p);q=Vector(q);d=(q-p).normalized()
        if (p-q).length<1e-5:return
        a=d.orthogonal().normalized();c=d.cross(a).normalized()
        pts=[tuple(pt+(a*cos(tau*i/n)+c*sin(tau*i/n))*rad) for pt,rad in ((p,r),(q,r if r2 is None else r2)) for i in range(n)]
        self.add(pts,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
    def ring(self,x,y,z,r,w,h,m,n=96):
        self.band([[(x+rad*cos(tau*i/n),y+rad*sin(tau*i/n),zz) for rad,zz in ((r-w/2,z),(r+w/2,z),(r+w/2,z+h),(r-w/2,z+h))] for i in range(n+1)],m)
    def band(self,rows,m):
        k=len(rows[0]);n=len(rows)
        fs=[tuple(reversed(range(k))),tuple(range(k*(n-1),k*n))]
        for i in range(n-1):
            for j in range(k):
                a,b0=i*k+j,i*k+(j+1)%k
                fs.append((a,b0,b0+k,a+k))
        self.add([p for row in rows for p in row],fs,m)
    def orb(self,x,y,z,r,m,h=1.0,lo=-pi/2,hi=pi/2,n=16):
        for a,q in zip(np.linspace(lo,hi,n//2+1),np.linspace(lo,hi,n//2+1)[1:]):
            self.cyl(x,y,z+h*r*sin(a),max(.0002,r*cos(a)),max(.0002,r*cos(q)),h*r*(sin(q)-sin(a)),m,n)
def text3(word,pt,w,h,m,angle=0,depth=.028):
    c=b.data.curves.new(word,'FONT')
    c.body=word;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=6;c.extrude=.013
    ob=b.data.objects.new(word,c);collection.objects.link(ob)
    b.context.view_layer.update()
    lo,hi=np.array(ob.bound_box).min(0),np.array(ob.bound_box).max(0)
    ob.scale=Vector(np.array([w,h,depth])/(hi-lo))
    ob.rotation_euler=(pi/2,0,angle);ob.location=Vector(xy)+Vector(pt);ob.data.materials.append(M[m])
    return ob
def lacquer(key,colour,metal,rough):
    mat=b.data.materials.new(key);mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF')
    mat.diffuse_color=p.inputs['Base Color'].default_value=rgb(colour)
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    M[key]=mat
for row in [('alum','c5c9ce',.73,.32),('nickel','8d98a2',.76,.29),('dusk','37414a',.55,.31),('etch','212634',.51,.48),('oxblood','970e27',.23,.3),('fin','d7b68b',.43,.44),('tile','913f34',.09,.61),('clay2','a64e3b',.13,.53),('clay3','843d34',.07,.64),('sill','e8e1d7',.08,.62),('flagstone','a49c90',.03,.67),('fern2','517533',0,.6),('boxwood','30512a',0,.57)]:
    lacquer(*row)
def radio():
    # Xidian archives describe six towers on a 50-metre circle.
    # The arches visible on the feed are based on the 2008 campus photograph.
    drop('50 米试验场')
    loc('FAST 试验场',-323,-233.5)
    a=Mesh('试验场 · 草地与试验基座')
    a.cyl(0,0,.096,39,39,.106,'grass',144)
    a.ring(0,0,.207,36,3.49,.07,'pavers',144)
    a.ring(0,0,.206,25,1.68,.10,'flagstone',144)
    a.ring(0,0,.21,24.18,.095,.115,'sill',144)
    a.cyl(0,0,.208,2.71,2.71,.108,'concrete',48)
    a.cyl(0,0,.315,1.62,1.62,.036,'stone',48)
    for i in range(80):
        t=i*tau/80
        a.cyl(38*cos(t),38*sin(t),.2,.045,.045,1.18,'trim',6)
    for z in [.7,1.34]:a.ring(0,0,z,38,.065,.071,'rim',144)
    a.emit()
    cables=Mesh('六根主索 · 馈源连接件')
    for j in range(6):
        t=tau*j/6+radians(4)
        x=25*cos(t);y=25*sin(t)
        a=Mesh('白色塔柱 · %s'%(j+1))
        a.box(x,y,.22,3.1,3.1,.34,'stone')
        a.box(x,y,.56,1.34,1.34,.38,'concrete')
        a.box(x,y,.94,1.03,1.03,14.24,'sill')
        for z in [1.04,7.83,14.7]:
            a.box(x,y,z,1.053,1.053,.05,'flagstone')
        # Front and rear inventory numerals allow identification while orbiting.
        for k in (0,2):
            az=k*pi/2
            text3(str((j+1)),(x+.531*sin(az),y-.531*cos(az),2.37),.64,.96,'etch',az,.018)
        a.box(x,y,15.13,2.77,2.77,.19,'nickel')
        a.box(x,y,15.31,2.65,2.65,.075,'flagstone')
        for side in (-1,1):
            for pos in [-1.27,0,1.27]:
                for h,v in [(side*1.29,pos),(pos,side*1.29)]:
                    a.cyl(x+h,y+v,15.36,.032,.032,.96,'dusk',6)
            for z in [15.76,16.26]:
                a.box(x,y+side*1.29,z,2.66,.049,.055,'nickel')
                a.box(x+side*1.29,y,z,.049,2.66,.055,'nickel')
            a.box(x+side*.23,y+.68,.68,.05,.054,14.56,'nickel')
        for z in np.arange(1.,15.25,.36):
            a.box(x,y+.69,z,.54,.043,.037,'nickel')
        for z in [4.5,11.5]:
            a.box(x,y-.55,z,.32,.17,.53,'dusk')
        a.box(x,y,15.38,.86,.65,.43,'dusk')
        a.cyl(x,y,15.81,.245,.245,.42,'alum',20)
        a.emit()
        end=(1.28*cos(t),1.28*sin(t),9.86)
        cables.rod((x,y,16.18),end,.036,'etch')
        cables.rod((x,y,16.18),(x*.962,y*.962,15.923),.09,'nickel')
        cables.rod((1.84*cos(t),1.84*sin(t),10.009),end,.072,'dusk')
        cables.rod(end,(1.14*cos(t),1.14*sin(t),9.70),.06,'nickel')
    cables.emit()
    a=Mesh('银色半球 · 馈源舱')
    a.orb(0,0,9.75,1.27,'alum',.82,0,pi/2,52)
    a.ring(0,0,9.68,1.237,.154,.16,'nickel',60)
    a.cyl(0,0,9.57,1.16,1.18,.14,'dusk',36)
    a.cyl(0,0,8.39,.55,.49,.17,'alum',36)
    a.cyl(0,0,8.05,.23,.31,.36,'dusk',28)
    a.cyl(0,0,7.96,.35,.35,.09,'nickel',28)
    for j in range(6):
        t=j*pi/3
        for k in (-1,1):
            p=(.81*cos(t),.81*sin(t),9.62)
            q=(.46*cos(t+k*.42),.46*sin(t+k*.42),8.51)
            a.rod(p,q,.049,'dusk');a.rod(p,Vector(p).lerp(Vector(q),.52),.066,'nickel')
        a.rod((.97*cos(t),.97*sin(t),9.7),(.97*cos(t),.97*sin(t),9.34),.075,'etch')
    a.emit()
radio()
def west():
    loc('西门',-720.5,85.3)
    ob=target('西门  ·  立石')
    # Keep the traced university name, remap the name strokes only.
    me=ob.data
    red=len(me.materials);me.materials.append(M['oxblood'])
    for f in me.polygons:
        if me.materials[f.material_index].name=='brass' and f.center.y<14.80 and abs(f.center.x+3.116)<.001:
            f.material_index=red
    print('West lettering strokes',sum(f.material_index==red for f in me.polygons))
    assert sum(f.material_index==red for f in me.polygons)>350
    remove(ob,lambda x,y,z,m:m=='brass' or (abs(x)<.22 and abs(y)<11.3 and .23<z<1.51))
    drop('西电')
    a=Mesh('立石 · 花岗岩分缝与徽座')
    for z in np.arange(1.34,10.79,1.22):
        a.box(-3.104,15.30,z,.009,5.54,.016,'flagstone')
    for y in (13.41,14.63,15.85,17.07):
        a.box(-3.104,y,.22,.009,.017,10.68,'flagstone')
    a.rod((-3.109,16.32,8.55),(-3.19,16.32,8.55),.91,'nickel',72)
    a.rod((-3.19,16.32,8.55),(-3.21,16.32,8.55),.868,'etch',72)
    a.emit()
    # Map the university's own monochrome crest alpha to shallow, silver relief.
    alpha=np.asarray(Image.open('emblem.png').convert('RGBA'))[:,:,:][...,3]
    cols=np.where(alpha.max(axis=0)>8)[0]
    gaps=np.where(np.diff(cols)>1)[0]
    first,last=cols[0],cols[gaps[0]] if len(gaps) else 66
    assert 46<last-first<76,(first,last)
    mask=alpha[:,first:last+1]
    mask=mask[mask.max(axis=1)>0,:]
    h,w=mask.shape
    print('Seal crop',first,last,h,w)
    a=Mesh('校徽 · 浅浮雕')
    for i,j in np.argwhere(mask>155):
        y=16.32+((w-1)/2-j)*1.72/w;z=8.55+((h-1)/2-i)*1.72/h
        a.box(-3.224,y,z-.86/h,.034,1.724/w,1.724/h,'sill')
    a.emit()
    a=Mesh('西门 · 不锈钢伸缩门与岗亭')
    for k in range(41):
        y=12.27-k*.54
        a.rod((-.1,y,.32),(-.1,y,1.99),.041,'alum')
        a.box(-.1,y,.35,.385,.078,.106,'nickel')
        a.rod((-.24,y,.32),(.04,y,.32),.107,'dusk')
        if k<40:
            for X,z,wz in ((-.164,.51,1.82),(-.053,1.82,.51)):
                a.rod((X,y,z),(X,y+.54,wz),.037,'nickel')
            a.rod((-.1,y,1.966),(-.1,y+.54,1.966),.038,'alum')
        if k%5==0:a.box(-.15,y,1.68,.07,.081,.127,'oxblood')
    a.box(-.08,-9.65,.23,.65,.71,1.93,'alum')
    a.box(-.419,-9.65,1.28,.041,.56,.72,'dusk')
    for y in [-10.41,12.01]:
        for z in [.27,.54,.81]:
            a.box(-2.9,y,z,1.6,.8,.245,'granite')
    for k in range(5):
        a.box(-3.,-15.74+k*1.05,.27,.55,.62,1.57,'stone')
    a.emit()
west()
def north():
    loc('北门 · 生活区入口',-3,470)
    drop('北 门')
    ob=target('北门  ·  学生生活区')
    remove(ob,lambda x,y,z,m:abs(x)<3.1 and abs(y)<3.2 and m in ('slate','stone'))
    # Do not invent a freestanding sign here. The route and entrance are mapped.
    a=Mesh('入口地坪 · 两侧门廊与林荫道')
    for s in [-1,1]:
        for x in (17.1,24.9):
            for y in np.arange(-2.63,2.70,.85):
                a.box(s*x,y,.33,.13,.086,3.11,'dusk')
        for y in [-2.88,2.92]:
            for z in (.55,1.12,3.23):
                a.box(21*s,y,z,8.2,.145,.107,'alum')
            a.box(21*s,y,.26,8.1,.153,.66,'sill')
        for x in np.arange(11.65,28.5,.87):
            a.box(s*x,4.83,4.63,.14,.24,.66,'sill')
        for i in range(3):
            x=s*(8.+i*1.2)
            a.cyl(x,2,.22,.135,.135,.84,'nickel')
            a.cyl(x,2,.97,.141,.141,.042,'sill')
        for k in range(10):
            y=12.4-k*2.68
            a.box(s*4.46,y,.227,.112,2.63,.009,'stripe')
            if k%2==0:a.box(s*.15,y,.226,.11,2.48,.011,'yellow')
        a.box(s*13.83,.21,.22,2.65,10.43,.21,'granite')
        for k in range(25):
            a.orb(s*(13.84+U(-.61,.61)),U(-4.35,4.4),.71,U(.47,.7),rng.choice(['fern2','boxwood','hedge']),1.,n=8)
    for k in range(16):a.box(-6.75+.90*k,8.88,.225,.51,3.06,.006,'stripe')
    a.emit()
north()
def activity():
    loc('大学生活动中心',-607,-85,.05)
    drop('湖东立面')
    drop('大学生活动中心  ·')
    # The existing font is a mesh. Break at the six gaps in the original outline.
    sign=target('大学生活动中心')
    me=sign.data
    pts=np.array([p.co[:] for p in me.vertices])
    centers=np.linspace(-5.24,5.24,7)
    # Partition connected components by centre, keeping all contiguous strokes intact.
    adj=[[] for v in pts]
    for e in me.edges:
        v,w=e.vertices;adj[v].append(w);adj[w].append(v)
    visited=set();groups=[[] for i in centers]
    for v in range(len(pts)):
        if v in visited:continue
        stack=[v];island=[]
        while stack:
            k=stack.pop()
            if k in visited:continue
            visited.add(k);island.append(k);stack.extend(adj[k])
        xx=pts[island,0]
        groups[np.argmin(abs(centers-(max(xx)+min(xx))/2))].extend(island)
    for j,g in enumerate(groups):
        print('Character',j,len(g),pts[g,0].min(),pts[g,0].max())
        pts[g,0]-=(pts[g,0].max()+pts[g,0].min())/2
        pts[g,0]*=1.20;pts[g,1]=pts[g,1]*1.55+6.91-2.285*j
    me.vertices.foreach_set('co',np.ascontiguousarray(pts,dtype=np.float32).ravel())
    me.materials[0]=M['etch'];me.update()
    sign.location=Vector(xy)+Vector((27.581,-27.3,12.48))
    a=Mesh('白色 L 形侧楼 · 竖排楼名')
    a.box(-19.,0,.04,18,60,23.4,'sill')
    a.box(0,-23,.04,55,14,23.4,'sill')
    for k in range(4):
        z=1.3+5.46*k
        for y in [-22.63,-20.79,-18.95]:
            a.box(27.56,y,z,.19,.89,3.54,'g2')
            a.box(27.68,y,z+2.28,.08,.91,.09,'alum')
        for x in np.linspace(-25,25,15):
            a.box(x,-30.085,z,2.05,.2,3.58,'g2')
            a.box(x,-30.20,z+2.4,2.08,.12,.081,'alum')
        for y in np.linspace(-27,27,12):a.box(-28.08,y,z,.21,2.97,3.62,'g1')
        for x in [-24,-19,-14]:a.box(x,30.048,z,1.47,.16,3.43,'g1')
    for xx in np.arange(-27,28,4.7):a.box(xx,-29.7,.12,.13,.68,23.18,'stone')
    for yy in (-29.6,29.6):a.box(-.2,yy,23.43,55.55,.81,.46,'sill')
    a.box(-19,0,23.45,17,59,.03,'terrace');a.box(8,-23,23.45,38,13,.03,'terrace')
    for k in range(8):a.box(11.2+2.1*k,-22.71,23.49,1.35,4.6,.42,'alum')
    a.emit()
    a=Mesh('湖边礼堂 · 陶板与挑空连廊')
    a.box(7.86,11,.12,37.21,36.8,4.92,'g2')
    a.box(8.1,11,5,37.65,37.06,13.2,'tile')
    a.box(8.1,11,18.16,37.65,37.06,5.21,'sill')
    a.box(8.1,11,23.42,36.95,36.51,.085,'terrace')
    for k in range(3):
        for j in range(31):
            y=-7.41+k*12.303
            a.box(26.981,y+6.14,5.06+j*.42,.15,12.292,.399,rng.choice(['tile','tile','clay2','tile','clay3']))
    for k in range(30):
        a.box(26.5,-7.32+k*1.25,.24,.18,.092,4.74,'alum')
    for z in [1.21,3.62,4.97,18.14,23.39]:
        a.box(26.9,11,z,.38,37.15,.138,'nickel' if z<5 else 'sill')
    for k in range(9):
        a.box(-9+k*4.36,29.61,.41,.62,.72,22.9,'sill')
    for k in range(7):
        a.box(-9.44+k*6.1,11,23.57,.48,37.84,.52,'sill')
    a.box(8.1,30,23.35,38.35,.68,.74,'sill')
    a.box(10,-11.84,.15,24,8.19,9.48,'g1')
    for k in range(7):
        a.box(22.15,-15.71+k*1.29,.2,.27,.087,9.32,'alum')
        a.box(25.+.62*k,-11.73,.074,4.,8.07,1.03-.145*k,'stone')
    for z in [5.09,9.52]:
        a.box(12,-11.96,z,27,8.44,.33,'tile')
    for k in range(6):
        a.box(-8+6.66*k,-11.71,23.28,.55,9.21,.66,'rim')
    a.box(27,-11.72,23.36,.8,9.37,.74,'sill')
    for y in [-6.91,29.04]:
        for x in np.arange(-8.2,26.8,3.51):
            a.box(x,y,18.29,.20,1.44,5.04,'sill')
    for y in [-6.,1.1,7.4,13.7,20,26.3]:
        a.box(27.79,y,.25,2.1,5.72,.74,'hedge')
    for y in np.arange(-5.46,28,.44):
        a.orb(27.8,y,.82,.52,rng.choice(['fern2','boxwood','hedge']),.7,n=8)
    a.emit()
activity()
def sculpture():
    # Look south. Increasing u travels to the viewer's right (campus west).
    loc('网安北庭',174.5,-213,.12)
    drop('网安北庭')
    remove(target('科研楼  ·  台阶'),lambda x,y,z,m:-214.55<y<-211.7 and z>.81 and m in ('rim','slat','champagne'))
    a=Mesh('深色梯形基座 · 花带')
    a.add([(x*w,y*d,z) for w,d,z in ((11.11,1.58,.02),(10.70,1.37,.92)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'dusk')
    for i in range(240):
        a.orb(U(-7.6,7.6),U(1.59,2.05),U(.19,.4),U(.055,.139),rng.choice(['yellow','leaf3','red','ivory']),n=8)
    a.emit()
    # Continuous ruled surfaces with a twist, based on the photographed silhouette.
    from scipy.interpolate import CubicSpline
    def ribbon(name,k,control):
        a=Mesh(name)
        par=np.array(control);lo,hi=par[0,0],par[-1,0]
        f=CubicSpline(par[:,0],par[:,1:],bc_type='natural')
        def xyz(u,v,w):
            z,y,lean,wide=f(u)
            lean=-lean
            if k==2:lean-=.32*sin(pi*(u-lo)/(hi-lo))**2
            du=f(u,1)[0]
            tangent=Vector((-1,0,du)).normalized()
            across=Vector((0,cos(lean),sin(lean)))
            normal=across.cross(tangent).normalized()
            return tuple(Vector((-u,y,z))+across*wide*v+normal*w)
        rows=[[xyz(u,v,w) for v,w in ((-1,-.158),(-1,.158),(1,.158),(1,-.158))] for u in np.linspace(lo,hi,161)]
        a.band(rows,'alum' if k==1 else 'nickel')
        for sign in [-1,1]:
            points=[xyz(u,sign,.104) for u in np.linspace(lo,hi,150)]
            for p,q in zip(points,points[1:]):a.rod(p,q,.027,'sill',6)
        # The etched marks are suggestive, not a transcription.
        if k==1:
            for idx,code in enumerate(['.-- .- -. --.  .- -.', '- .. .- -.   -..- .. .-']):
                x=-6.92
                for char in code:
                    dx={'.':.08,'-':.27,' ':.02}[char]
                    if char!=' ':a.rod(xyz(x,.53-idx*.41,.172),xyz(x+dx,.53-idx*.41,.172),.024,'etch')
                    x+=dx+.141
        else:
            for r in range(5):
                for c in range(7):
                    u=7.33+r*.151
                    a.rod(xyz(u,-.58+.176*c,.172),xyz(u+.088,-.58+.176*c,.172),.014 if (c+r)%3 else .028,'etch')
            for i in range(6):
                v=-.86+i*.34
                p=Vector(xyz(hi,v,0))
                for w1,w2 in ((0,.42),(.51,.74),(.83,1.55+.41*(i%3))):
                    d=Vector((-.52-.016*i,.05,1))
                    a.rod(p+w1*d+Vector((-.125*i,0,0)),p+w2*d+Vector((-.125*i,0,0)),.083,'alum',6)
        a.emit()
    ribbon('曲面 · 数据汇聚',1,[[-9.52,5.67,-.48,.88,.87],[-6.28,5.31,-.52,.70,1.07],[-4.19,4.27,-.56,.32,1.11],[-1.11,1.64,-.53,.19,1.13],[.28,1.26,-.46,.05,.95],[1.65,1.71,-.35,.08,.56],[2.11,2.08,-.21,.06,.21]])
    ribbon('曲面 · 智能延伸',2,[[-5.59,1.055,.45,0,.1],[-3.52,1.61,.48,.05,.26],[-1.71,3.16,.51,.62,.39],[.34,5.31,.47,.29,.59],[1.57,5.65,.24,.12,.83],[3.32,4.83,-.04,.52,.98],[5.5,1.69,.06,.28,.95],[6.38,1.46,.18,.07,.93],[7.19,1.94,.24,.35,1.04],[8.72,4.18,.4,1.2,1.03]])
    a=Mesh('离散方阵 · 三节点连线')
    p=Vector((-2.11,.06,2.08));q=Vector((-6.79,1.52,6.03))
    a.rod(p,q,.119,'alum',16)
    for t in [0,.39,1.]:a.orb(*p.lerp(q,t),.257,'alum',n=20)
    for x in range(7):
        base=10.-x*.89
        prev=None
        for j in range(5):
            if (j==0 and x not in [2,3,5]) or (j>=4 and x>4) or (j==1 and x==0) or (j==3 and x==5):continue
            r=U(.42,.69)
            xx=base+U(-.135,.135);yy=U(.42,1.07);zz=1.47+j*.76+.34*(1-x/6)+U(-.21,.21)
            a.box(xx,yy,zz-r/2,r,r,r,rng.choice(['nickel','alum','dusk']))
            if prev:a.rod(prev,(xx,yy,zz),.052,'nickel')
            elif x in (2,3,5):a.rod((xx,yy,.91),(xx,yy,zz),.067,'nickel')
            if x<6 and 1<j<4:a.rod((xx,yy,zz),(xx-.89,yy,zz),.049,'alum')
            prev=(xx,yy,zz)
    a.emit(.012)
sculpture()
def pool():
    # Training hall is at y=-430. Scale to its footprint using the overhead works photograph.
    loc('终南游泳馆',481,-512)
    remove_trees=[]
    for ob in list(sc.objects):
        if ob.type=='MESH' and ob.data.name.startswith('树冠') and 407<ob.location.x<551 and -550<ob.location.y<-476:
            remove_trees.append(ob)
    print('Inside new footprint, cleared trees:',len(remove_trees))
    b.data.batch_remove(ids=remove_trees)
    a=Mesh('玻璃首层 · 双层挑檐与步道')
    a.box(0,0,.12,140,67,.14,'granite')
    a.box(0,0,.26,122,55,.35,'flagstone')
    a.box(0,0,.61,116,50,18.1,'g2')
    for sign in [-1,1]:
        for x in np.arange(-57.75,58,2.31):
            a.box(x,25.13*sign,.58,.119,.24,6.56,'dusk')
        for y in np.arange(-24.91,25,2.21):
            a.box(58.16*sign,y,.58,.26,.119,6.56,'dusk')
        for z in [3.76,6.58]:
            a.box(0,25.16*sign,z,116.22,.22,.129,'nickel')
            a.box(58.2*sign,0,z,.22,50.44,.129,'nickel')
        a.box(sign*59.64,1.54,3.72,4.36,19,.16,'nickel')
        for y in np.arange(-6.,10.,3.):
            a.box(sign*61.49,y,.61,.21,.22,3.11,'nickel')
    a.box(0,0,6.27,118,51,.7,'sill')
    for k in range(4):
        a.box(-61.-.49*k,1,.25,.8,21,.36-.085*k,'granite')
    a.emit()
    a=Mesh('香槟色竖肋 · 终南游泳馆')
    for side in [-1,1]:
        for i in range(43):
            x=-58.+i*116/42
            h=6.21+.024*(x+58)
            a.box(x,side*25.89,h,1.65,1.56,19.57-h,'fin')
            a.box(x-.61,side*26.697,h,.36,.061,19.57-h,'sill')
            a.box(x,side*25.24,6.3,2.76,.31,max(.1,h-6.3),'sill')
            for z in [9.71,12.61,15.51,18.41]:
                a.box(x,side*26.686,z,1.62,.037,.04,'flagstone')
        for y in np.linspace(-24.25,24.25,18):
            a.box(58.79*side,y,6.29,1.48,1.68,13.26,'fin')
            a.box(59.55*side,y+.72,6.29,.098,.18,13.26,'sill')
            for z in [9.71,12.61,15.51,18.41]:
                a.box(59.55*side,y,z,.036,1.68,.042,'flagstone')
    a.box(0,0,18.69,116.53,50.7,.45,'rim')
    a.box(0,0,19.14,115.17,49.82,.04,'alum')
    for j in range(12):
        x=-49.5+j*9.
        a.box(x,0,19.21,1.97,34,.28,'nickel')
        a.box(x,0,19.51,1.63,33.42,.10,'g3')
        for y in range(-15,16,3):a.box(x,y,19.61,1.78,.14,.05,'sill')
    for sign in [-1,1]:
        a.box(0,sign*25.29,19.11,116.83,.31,.42,'sill')
        a.box(58.36*sign,0,19.11,.31,50.55,.42,'sill')
    a.emit()
    a=Mesh('游泳馆入口 · 灯具、连廊与矮植')
    for y in range(-22,24,9):
        a.cyl(-65.5,y,.26,.087,.064,4.19,'dusk',10)
        a.box(-65.79,y,4.36,.72,.27,.12,'nickel')
    for s in [-1,1]:
        a.box(-61.5,18.3*s,.26,3.75,11.62,.56,'stone')
        a.box(-61.5,18.3*s,.79,3.64,11.53,.55,'boxwood')
        for i in range(54):a.orb(-61.5+U(-1.45,1.45),18.3*s+U(-5.31,5.31),1.15,U(.36,.59),rng.choice(['fern2','hedge']),n=8)
    a.box(-26,33.5,.26,15.1,16.16,6.91,'g2')
    for z in np.arange(.5,7,.82):a.box(-33.62,33.47,z,.22,16.12,.093,'dusk')
    a.box(-26,33.2,7.17,15.71,16.19,.36,'sill')
    a.emit()
pool()
# Keep the rail and the lighting. Ease into the six corrections with continuous lens and pan offsets.
def curves(o):
    anim=o.animation_data
    return anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
cam=sc.camera
def adjust(o,prop,axis,beats):
    fc=next(fc for fc in curves(o) if fc.data_path==prop and fc.array_index==axis)
    for i,k in enumerate(fc.keyframe_points):
        t=i/24
        for first,peak,last,amount in beats:
            if first<t<last:
                u=(t-first)/(peak-first) if t<=peak else (last-t)/(last-peak)
                k.co.y+=amount*(u*u*u*(10+u*(-15+6*u)))
    fc.update()
adjust(cam,'rotation_euler',2,[(361,370.35,378,radians(-30.6)),(224,228.75,233.5,radians(4.1))])
adjust(cam,'rotation_euler',0,[(170.4,176,181,radians(-3.65)),(185.,188.75,193.4,radians(-3.35)),(223.8,228.7,233.5,radians(-4.25)),(341,347.9,354.1,radians(-6.38)),(363,370,375.8,radians(.95))])
adjust(cam.data,'lens',0,[(176,181.47,187,14.35),(223.1,228.2,233.1,-5.5),(341.8,347.66,353.9,15.35),(361,370.5,377.3,-5.5)])
sc['校园复核']='FAST、活动中心、西门、网安雕塑、游泳馆按公开资料重建。北门门廊、试验场地坪、新馆体量与雕塑背面均为近似。'
sc.frame_set(1)
assert not b.utils.blend_paths(absolute=True,packed=False)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath='/content/corrected.blend',compress=True)
print('Packed',film.digest('/content/corrected.blend'))
