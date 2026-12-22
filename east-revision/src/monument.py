"""Patch the packed 396 s scene. Execute inside its hosted Colab runtime only."""
from pathlib import Path
from math import sin,cos,tau,sqrt,radians,pi,atan2
import random,sys,os,json,hashlib
import numpy as np
sys.path.insert(0,str(next(Path('/content').glob('film-*/scripts'))))
import film
film.require_colab()
import bpy as b,bmesh
from mathutils import Vector
import cv2
root=Path('/content')
src=root/'east.blend'
assert film.digest(src)=='5d5ec33a6d8fde2950aee964ad68f285778f545d1cb5d0fcba779cb6094b4365'
b.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=b.context.scene
assert not b.utils.blend_paths(absolute=True,packed=False) and not len(b.data.texts)
sc.frame_set(1)
rng=random.Random(19491127)
U=rng.uniform
xy=(492.,-78.)
# Local axes. +X is the East Gate. +Y is right in the front elevation.
collection=b.data.collections.new('19B  东门广场 · 题词碑')
sc.collection.children.link(collection)
def remove_old():
    old=b.data.objects['全心全意为人民服务']
    assert abs(old.location.x-493.31)<.05
    b.data.objects.remove(old,do_unlink=True)
    ground=next(ob for ob in sc.objects if ob.name.startswith('东门  ·  外街'))
    mesh=ground.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    gone=set()
    summary={}
    for f in bm.faces:
        mat=mesh.materials[f.material_index].name
        if mat not in ('rock','vein','grass','stone'): continue
        loc=f.calc_center_median()
        if mat in ('rock','vein') and abs(loc.x-492)<1.7 and abs(loc.y)<6.6 or mat in ('grass','stone') and abs(loc.x-492)<9.2 and abs(loc.y)<9.2:
            gone.update(f.verts)
            summary[mat]=summary.get(mat,0)+1
    print('Retired faces',summary)
    assert summary.get('rock',0)>50 and summary.get('grass')==82 and summary.get('stone')==82
    bmesh.ops.delete(bm,geom=list(gone),context='VERTS')
    bm.to_mesh(mesh);bm.free();mesh.update()
remove_old()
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
for args in [('taishan','987568','f3d8c3',2.6,110,.009),('split','785d54','ddc5b6',4,46,.028),
    ('quartz','997f70','f2dccd',5,62,.024),('charcoal','272e38','63656a',4,130,.003),
    ('slate','464b53','858789',5,80,.003),('nosings','7d8183','c2c0b7',6,70,.003),
    ('paint','69071b','bc1321',8,105,.001,.16),('pier','b0a192','ebdfcd',6,79,.005),
    ('band','563829','ab7761',6,35,.005,.27),('ridge','794636','bd9271',4,44,.011,.38),
    ('palm','1d4024','456e34',5,44,.002),('fern','45612d','8fa342',9,55,.003)]:
    stone_mat(*args)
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
        ob.location=(*xy,0)
        if rounding:
            mod=ob.modifiers.new('磨边','BEVEL')
            mod.width=rounding;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.70
        return ob
# A platform two metres above the plaza. Its front flight is 15 risers.
Z=.257
deck=Z+2.
X=1.06
H=6.35
def platform():
    a=Mesh('基台 · 正面与侧翼')
    a.box(0,0,Z,9.4,15.6,1.87,'charcoal')
    a.box(0,0,deck-.145,9.49,15.76,.145,'slate')
    for s in [-1,1]:
        for k in range(3):
            x=5.48+k*1.52;h=2.-k*2/3
            a.box(x,s*5.90,Z,1.55,3.80,h-.07,'charcoal')
            a.box(x,s*5.90,Z+h-.07,1.58,3.86,.07,'slate')
            for j in (-1,0,1):
                for u in range(3-k):
                    a.box(x+.78,s*(5.9+1.258*j),Z+u*(2/3)+.007,.027,1.247,.645,'slate')
        for k in range(9):
            a.box(-4.16+k*1.041,7.812*s,Z+.02,1.025,.025,1.84,'slate')
    for i in range(15):
        xt=9.29-(i+.5)*.306
        top=Z+2*(i+1)/15
        a.box(xt,0,Z,.309,8.,top-Z-.026,'charcoal')
        a.box(xt+.012,0,top-.028,.336,8.04,.028,'slate')
        a.box(xt+.18,0,top-.015,.009,8.03,.015,'nosings')
    a.emit(.009)
platform()
# Metre-scale elevation based on the frontal reference. The back is inferred.
def face(u,v):return (u-539.5)*H/574,deck+(1114-v)*H/574
def block():
    outline=[(344,1116),(338,1002),(341,987),(354,966),(356,899),(364,881),(369,831),
        (364,779),(374,759),(404,740),(416,721),(423,687),(427,610),(472,587),
        (494,575),(525,570),(560,556),(593,540),(628,543),(648,557),(682,569),
        (695,610),(690,651),(694,713),(706,741),(700,838),(704,878),(730,944),
        (733,980),(726,1021),(735,1116)]
    border=[]
    for i,(u,v) in enumerate(outline):
        q,r=outline[(i+1)%len(outline)]
        k=max(1,round(np.hypot(q-u,r-v)/12))
        for j in range(k):
            y,z=face(u+(q-u)*j/k,v+(r-v)*j/k)
            border.append((y+U(-.014,.014),max(deck-.012,z+U(-.014,.014))))
    a=Mesh('泰山石 · 竖碑')
    n=len(border);vs=[]
    for i in range(5):
        for y,z in border:
            dz=z-deck
            if i==0:v=(X,y*.918,max(deck-.012,z-.09*dz/H))
            if i==1:v=(X-U(.085,.19),y+U(-.045,.036),max(deck-.012,z+U(-.026,.04)))
            if i==2:v=(U(-.12,.53),y*1.015+U(-.065,.075),max(deck-.012,z+U(-.045,.08)))
            if i==3:v=(-U(1.1,1.27),y*.94+U(-.095,.08),max(deck-.012,z-.16*dz/H+U(-.06,.07)))
            if i==4:v=(-1.38,y*.835,max(deck-.012,z-.3*dz/H))
            vs.append(v)
    a.add(vs,[tuple(reversed(range(n))),tuple(range(4*n,5*n))],'taishan')
    for k in range(4):
        for i in range(n):
            q=k*n+i;r=k*n+(i+1)%n
            mat=rng.choice(['split','split','quartz','taishan'])
            a.add([vs[j] for j in (q,r,r+n,q+n)],[(0,1,2),(2,3,0)],mat)
    ob=a.emit();ob['依据']='东向正立面按正面近照拟合。高宽、厚度和背面是估算。'
block()
def carved_words():
    # Isolate the ink of the facsimile, then make editable closed Bezier-like
    # outlines, matching the geometry of the actual carved east elevation.
    from mathutils import Matrix
    art=root/'scripture.jpg'
    assert film.digest(art)=='2c9324c11e0c15345f422c27022a0abdc44811a402930e9f0267b6a6d155d482'
    plane=cv2.imread(str(art),cv2.IMREAD_GRAYSCALE)
    assert plane.shape==(1344,1080)
    mask=(plane<143).astype(np.uint8)
    mask[:121]=0;mask[1202:]=0;mask[:,:220]=0;mask[:,838:]=0
    paths,parents=cv2.findContours(mask,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    curves=[]
    for label in ['右列 · 全心全意为人','中列 · 民服务','左列 · 落款']:
        data=b.data.curves.new(label,'CURVE');data.dimensions='2D';data.fill_mode='BOTH'
        data.resolution_u=1;data.extrude=.0018;data.bevel_resolution=1;data.bevel_depth=.00065
        data.materials.append(M['paint']);curves.append(data)
    for i,poly in enumerate(paths):
        if abs(cv2.contourArea(poly))<9:continue
        parent=parents[0,i,3]
        q=paths[i if parent==-1 else parent].reshape(-1,2)
        x0,y0=q.min(axis=0);x1,y1=q.max(axis=0)
        slot=0 if (x0+x1)/2>594 else 1 if (y0+y1)/2<785 and x0>380 else 2
        poly=cv2.approxPolyDP(poly,.91,True).reshape(-1,2)
        if len(poly)<3:continue
        curve=curves[slot]
        spl=curve.splines.new('POLY');spl.use_cyclic_u=True;spl.points.add(len(poly)-1)
        for pt,(x,y) in zip(spl.points,poly):
            u=439+(float(x)-273)*211/531
            v=586+(float(y)-144)*464/1030
            v1,z=face(u,v)
            pt.co=(v1,z,0,1)
    for c in curves:
        ob=b.data.objects.new(c.name,c);collection.objects.link(ob)
        ob.matrix_world=Matrix(((0,0,1,xy[0]+X+.003),(1,0,0,xy[1]),(0,1,0,0),(0,0,0,1)))
        print(c.name,len(c.splines))
        assert len(c.splines)>=3
carved_words()
def plant(a,x,y,z,R):
    a.cyl(x,y,z,.32*R,.47*R,.57*R,'band')
    a.cyl(x,y,z+.54*R,.50*R,.50*R,.068*R,'ridge')
    a.cyl(x,y,z+.609*R,.43*R,.43*R,.02*R,'bark')
    a.cyl(x,y,z+.59*R,.132*R,.17*R,.44*R,'bark')
    for j in range(24):
        phi=j*2.40;cx=cos(phi);cy=sin(phi)
        d=(j/24)**.7
        length=(.24+.86*d)*U(.84,1.12)
        rise=(1.25-.97*d)*U(.88,1.07)
        c='palm' if j%4 else 'fern'
        def leaf(t,q,drop=0):
            return (x+R*(cx*length*t-cy*q),y+R*(cy*length*t+cx*q),z+R*(.96+rise*t+.31*sin(pi*t)-drop))
        for k in range(9):
            t=k/9.
            a.add([leaf(t,-.014),leaf(t,.014),leaf(t+1/9,.009),leaf(t+1/9,-.009)],[(0,1,2,3)],c)
            if k==0:continue
            for side in [-1,1]:
                w=.138*side*sin(t*pi)
                a.add([leaf(t,0),leaf(t+.11,0),leaf(t+.22,w,.056)],[(0,1,2)],c)
def gardens():
    a=Mesh('石阶两侧 · 苏铁与花带')
    for side in [-1,1]:
        for k in range(3):
            x=5.48+1.52*k;y=5.9*side;z=deck-2*k/3
            a.box(x,y,z,.93,3.52,.09,'bark')
            for j in range(90):
                v=U(-1.64,1.64)
                p=x+U(-.38,.38);q=y+v
                r=U(.067,.125)
                a.cyl(p,q,z+.055,r,.05,U(.09,.165),'palm',6)
                a.cyl(p,q,z+.186,r*.6,r*.39,U(.055,.13),rng.choice(['yellow','red','terracotta']),7)
        for x,y,z,r in [(4.05,6.82,deck,1.23),(7.37,5.24,deck-2/3,.80),(.7,5.4,deck,1.)]:
            plant(a,x,side*y,z,r)
        for j in range(3):
            x=-1.64+j*1.7;y=side*6.53
            a.cyl(x,y,deck,.36,.50,.63,'band')
            for _ in range(72):
                u=U(-1,1);t=U(0,tau);r=sqrt(1-u*u)
                a.cyl(x+.60*cos(t)*r,y+.60*sin(t)*r,deck+1.03+.54*u,.15,.10,.20,rng.choice(['fern','palm','palm']),6)
        # The lawn stays low to let the staircase read from the gate.
        a.box(0,side*9.6,Z,18.52,3.51,.078,'slate')
        a.box(0,side*9.6,Z+.065,18.33,3.36,.065,'turf')
    a.emit()
gardens()
def piers():
    for s in [-1,1]:
        a=Mesh('文化柱 · '+('北翼' if s>0 else '南翼'))
        for idx,(x,y) in enumerate([(-18.5,3.55),(-17.2,9.05),(-14.6,14.7),(-10.9,19.4),(-5.5,23.1)]):
            y*=s;z=.265
            a.box(x,y,z,1.48,1.48,.18,'slate')
            a.box(x,y,z+.18,1.30,1.30,.16,'pier')
            a.box(x,y,z+.34,1.19,1.19,.67,'pier')
            a.box(x,y,z+1.01,1.22,1.22,2.04,'band')
            for k in range(4):
                # Raised bands indicate the area of the shallow reliefs.
                a.box(x+.619,y,z+1.02+k*.5,.028,1.17,.016,'ridge')
            for h in range(7):
                a.box(x,y,z+3.05+h*.571,1.175,1.175,.563,'pier')
            a.box(x,y,z+7.048,1.19,1.19,.058,'pier')
        a.emit(.009)
piers()
sc['东门主雕塑']='南校区东门 · 题词碑。原片横向校名石保留。基台高2米，碑身和十根文化柱依照片推估。'
sc.frame_set(1)
assert not b.utils.blend_paths(absolute=True,packed=False)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(root/'corrected.blend'),compress=True)
print('Scene packed SHA-256',film.digest(root/'corrected.blend'))
