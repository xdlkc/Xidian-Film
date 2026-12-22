"""Geometry and light for an original campus film. Units are metres."""
from math import *
from pathlib import Path
from collections import defaultdict
import bpy
from mathutils import Vector, Matrix
import bpy as b, random, json, numpy as np
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
random.seed(1931)
rand=random.uniform
choice=random.choice
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.name='长安  ·  XIDIAN'
sc.unit_settings.system='METRIC'
sc.unit_settings.scale_length=1
sc.render.engine='CYCLES'
sc.render.resolution_percentage=100
sc.render.resolution_x=1920;sc.render.resolution_y=816;sc.render.fps=24
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
sc.render.film_transparent=False
sc.render.image_settings.color_mode='RGB'
sc.cycles.use_light_tree=False
sc.cycles.samples=8;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1
sc.cycles.glossy_bounces=2;sc.cycles.transparent_max_bounces=2
sc.cycles.transmission_bounces=0;sc.cycles.volume_bounces=0
sc.cycles.sample_clamp_indirect=3.5
sc.cycles.use_adaptive_sampling=False
sc.cycles.use_denoising=True
sc.cycles.denoising_use_gpu=True
sc.cycles.denoising_prefilter='FAST'
sc.cycles.denoising_quality='BALANCED'
sc.cycles.use_animated_seed=False
sc.cycles.filter_width=1.35
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - High Contrast'
sc.view_settings.exposure=0.0
sc.render.use_motion_blur=False
def color(s):
 if isinstance(s,tuple):return s
 return tuple(pow((int(s[i:i+2],16)/255+.055)/1.055,2.4) for i in (0,2,4))+(1,)
def node(tree,kind,xy=(0,0)):
 n=tree.nodes.new('ShaderNode'+kind);n.location=xy;return n
def plug(tree,x,to):
 if hasattr(x,'node'):tree.links.new(x,to)
 else:to.default_value=x
def calc(tree,op,x,y,loc=(0,0)):
 n=node(tree,'Math',loc);n.operation=op
 plug(tree,x,n.inputs[0]);plug(tree,y,n.inputs[1]);return n.outputs[0]
def blend(tree,v,a,z,loc=(0,0)):
 n=node(tree,'MixRGB',loc);plug(tree,v,n.inputs[0]);plug(tree,a,n.inputs[1]);plug(tree,z,n.inputs[2]);return n.outputs[0]
def ramp(tree,v,keys,loc=(0,0)):
 n=node(tree,'ValToRGB',loc);cr=n.color_ramp
 for i,(p,c) in enumerate(keys):
  q=cr.elements[i] if i<2 else cr.elements.new(p)
  q.position=p;q.color=color(c)
 plug(tree,v,n.inputs[0]);return n.outputs[0]
def noise(tree,v,scale,detail=3,rough=.57,loc=(0,0)):
 n=node(tree,'TexNoise',loc);plug(tree,v,n.inputs[0]);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough
 return n.outputs[0]
def vmath(tree,op,x,y,loc=(0,0)):
 n=node(tree,'VectorMath',loc);n.operation=op;plug(tree,x,n.inputs[0]);plug(tree,y,n.inputs[1]);return n.outputs[0]
def sky():
 w=b.data.worlds.new('晴空与高云');sc.world=w;w.use_nodes=True
 w.cycles.sampling_method='NONE'
 t=w.node_tree;t.nodes.clear()
 co=node(t,'TexCoord',(-1500,0)).outputs['Generated']
 spl=node(t,'SeparateXYZ',(-1300,0));plug(t,co,spl.inputs[0]);z=spl.outputs[2]
 skycol=ramp(t,z,[(0,(1.54,1.73,1.9,1)),(.09,(.75,1.11,1.74,1)),(.32,(.17,.54,1.35,1)),(.75,(.15,.38,.92,1))],(-700,250))
 proj=vmath(t,'DIVIDE',co,calc(t,'MAXIMUM',.04,z,(-1100,-340)),(-910,-220))
 v=vmath(t,'MULTIPLY',proj,(.64,.92,1),(-650,-200))
 cloud=noise(t,v,1.25,6,.6,(-460,-200))
 mask=ramp(t,cloud,[(.519,(0,0,0,1)),(.665,(.84,.84,.84,1))],(-280,-200))
 skycol=blend(t,mask,skycol,(2.12,2.03,1.96,1),(0,250))
 lp=node(t,'LightPath',(-260,-460))
 col=blend(t,lp.outputs['Is Diffuse Ray'],skycol,(.328,.452,.62,1),(230,140))
 global tint
 dawn=ramp(t,z,[(0,(3.4,1.18,.44,1)),(.17,(2.21,1.12,.73,1)),(.45,(.38,.53,1.06,1)),(1,(.08,.19,.55,1))],(-380,620))
 dawn=blend(t,mask,dawn,(3.35,1.61,.93,1),(20,620))
 dawn=blend(t,lp.outputs['Is Diffuse Ray'],dawn,(.24,.278,.407,1),(250,560))
 tint=node(t,'MixRGB',(456,326));plug(t,col,tint.inputs[1]);plug(t,dawn,tint.inputs[2])
 n=node(t,'Background',(680,100));plug(t,tint.outputs[0],n.inputs[0]);n.inputs[1].default_value=.88
 out=node(t,'OutputWorld',(670,100));plug(t,n.outputs[0],out.inputs[0])
 L=b.data.lights.new('初晴','SUN');L.energy=5.6;L.angle=radians(2.8);L.color=(1,.80,.60)
 sun=b.data.objects.new('初晴',L);sc.collection.objects.link(sun);sun.location=(180,100,140)
 sun.rotation_euler=Vector((.81,.52,.57)).to_track_quat('Z','Y').to_euler()
 return sun
sun=sky()
M={}
def mat(key,c,rough=.62,metal=0,texture=None,power=0,panel=None,glass=False):
 m=b.data.materials.new(key);M[key]=m;m.diffuse_color=color(c);m.use_nodes=True
 m.cycles.emission_sampling='NONE'
 t=m.node_tree;t.nodes.clear()
 geo=node(t,'NewGeometry',(-1250,0)).outputs['Position']
 base=color(c)
 if texture:
  scl,strength=texture
  ns=noise(t,geo,scl,3,.61,(-1000,300))
  c1=tuple(i*(1-strength) for i in base[:3])+(1,)
  c2=tuple(i*(1+strength) for i in base[:3])+(1,)
  base=blend(t,ns,c1,c2,(-670,300))
 if panel:
  a,h,side=panel
  co=vmath(t,'MULTIPLY',geo,(1/a,1/a,1/h),(-1050,-120))
  spl=node(t,'SeparateXYZ',(-900,-120));plug(t,co,spl.inputs[0])
  s1,s2=(0,1) if side=='z' else (1,2) if side=='x' else (0,2)
  edges=[]
  for j,k in enumerate((s1,s2)):
   uv=calc(t,'FRACT',spl.outputs[k],0,(-740,-j*240))
   edges.append(calc(t,'LESS_THAN',uv,.011,(-540,-j*240)))
  mask=calc(t,'MAXIMUM',*edges,(-340,-120))
  base=blend(t,mask,base,color('807768'),(-120,250))
 if power:
  n=node(t,'Emission',(100,200));plug(t,base,n.inputs[0]);n.inputs[1].default_value=power
 elif metal or glass:
  n=node(t,'BsdfPrincipled',(100,200));plug(t,base,n.inputs[0])
  n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
  if glass:
   n.inputs['Coat Weight'].default_value=.28;n.inputs['Coat Roughness'].default_value=.10
 else:
  n=node(t,'BsdfDiffuse',(100,200));plug(t,base,n.inputs[0]);n.inputs[1].default_value=.18
 # Ray distance fog, also evaluated in glass reflections.
 cd=node(t,'CameraData',(100,-680))
 h=calc(t,'MULTIPLY',cd.outputs['View Distance'],(.00030),(310,-660))
 h=calc(t,'DIVIDE',h,calc(t,'ADD',h,1,(490,-730)),(670,-550))
 air=node(t,'Emission',(550,-300));air.inputs[0].default_value=(.73,.89,1.05,1)
 mix=node(t,'MixShader',(930,150));plug(t,h,mix.inputs[0]);plug(t,n.outputs[0],mix.inputs[1]);plug(t,air.outputs[0],mix.inputs[2])
 out=node(t,'OutputMaterial',(1140,150));plug(t,mix.outputs[0],out.inputs[0])
 return m
for k,c in dict(white='f4f4ed',ivory='e6e4dc',cream='e3d6c1',porcelain='faf9f2',concrete='c0bcb2',ash='97928e',roof='bdb7ab',wall='debd97',brick='c39679',terracotta='b27b5c',putty='a98068',coal='303540',recess='1d2933',door='151e27',trim='4d555a',slat='8d938e',stripe='efe3b7',brickred='ac5041',red='ca1925',rust='793822',wood='945e39',bark='514034',bark2='706252',yellow='f4bd46',ink='392b25',blue='1d5067',chalk='e0e3da').items():
 mat(k,c,texture=(2.1,.22) if k in ('roof','wall','concrete','brick','bark','brickred') else None)
for k,c,scale in [('grass','67823e',.22),('turf','8d9c4b',.35),('grass2','556f32',.35),('hedge','416330',2.2),('hedge2','739343',2.1),('asphalt','515159',1.4),('track','b96048',1),('court','598b7c',1),('paving','c6bfb7',.74),('rough','878580',2),('water','448c9c',.36)]:
 mat(k,c,texture=(scale,.55))
mat('stone','d3cbbf',texture=(.56,.25),panel=(1.55,1.55,'z'))
mat('clad','d7c5ae',texture=(1.3,.21),panel=(1.26,.84,'x'))
mat('cladY','ded0bc',texture=(1.3,.21),panel=(1.26,.84,'y'))
mat('cladW','d9d7d1',texture=(.7,.16),panel=(1.42,.9,'x'))
mat('cladD','bdc0bb',texture=(1.2,.17),panel=(1.48,.96,'y'))
for i,c in enumerate(['37536b','2e465e','48647a','354e5f','536878','456274','203949','47657b','50677e']):
 mat('g'+str(i),c,.125,.68,glass=True)
for i,c in enumerate(['ca8d59','c78b57','be8552','ce9459','c58853','bf874e']):
 mat('au'+str(i),c,.39,.55,texture=(2.1,.17))
mat('al','bfc4c7',.34,.62)
mat('blackmetal','25343d',.31,.53)
mat('rim','dadbdd',.29,.44)
mat('copper','ad7041',.48,.53)
mat('brass','e2b165',.34,.45)
mat('light','fff2cf',power=3.8)
mat('letter','fff7e5',power=1.85)
mat('signal','ffe3a3',power=5.0)
for i,c in enumerate(['304826','47632f','688435','859443','a8ad52','c6ac4d','d29234','e1ab42','bf632e','5f7b57','405935','414f1c','597a3c','829f52','263e29','e5bd53','acbb50','803c19']):
 mat(f'leaf{i}',c)
def glass():
 return choice(('g1','g0','g2','g3','g5','g0','g1'))
def grid(a,z,n):
 return [a+(z-a)*i/n for i in range(n+1)]
def mid(a,z,n):
 return [a+(z-a)*(i+.5)/n for i in range(n)]
def collection(key):
 c=b.data.collections.get(key)
 if not c:c=b.data.collections.new(key);sc.collection.children.link(c)
 return c
class Mesh:
 def __init__(self,name,x=0,y=0,z=0,rot=0,group=None):
  self.name=name;self.pos=(x,y,z);self.rot=rot;self.v=[];self.f=[];self.mat=[];self.names={}
  self.group=group or name[:2]
 def add(self,verts,faces,m):
  n=len(self.v);self.v.extend(verts)
  self.f.extend(tuple(n+k for k in face) for face in faces)
  self.mat.extend([self.names.setdefault(m,len(self.names))]*len(faces))
 def quad(self,v,m):
  self.add(v,[(0,1,2,3)],m)
 def box(self,x,y,z,w,d,h,m,a=0):
  u,v=cos(a)*w*.5,sin(a)*w*.5
  q,r=-sin(a)*d*.5,cos(a)*d*.5
  pts=[(x-u-q,y-v-r),(x+u-q,y+v-r),(x+u+q,y+v+r),(x-u+q,y-v+r)]
  self.add([(p,t,k) for k in (z,z+h) for p,t in pts],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def cyl(self,x,y,z,r,h,m,n=24,r2=None):
  if r2 is None:r2=r
  self.add([(x+d*cos(t),y+d*sin(t),k) for k,d in ((z,r),(z+h,r2)) for t in loop(n)],caps(n),m)
 def rod(self,p,q,r,m,n=8,r2=None):
  v=Vector(q)-Vector(p)
  if v.length<1e-5:return
  if r2 is None:r2=r
  R=v.to_track_quat('Z','Y').to_matrix()
  self.add([tuple(Vector(pos)+R@Vector((cos(t)*d,sin(t)*d,0))) for pos,d in ((p,r),(q,r2)) for t in loop(n)],caps(n),m)
 def beam(self,p,q,w,d,m):
  v=Vector(q)-Vector(p);length=v.length
  if length<1e-6:return
  R=v.to_track_quat('Z','Y').to_matrix()
  pts=[tuple(Vector(o)+R@Vector((a*w*.5,c*d*.5,0))) for o in (p,q) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  self.add(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def line(self,x,y,u,v,z,w,h,m):
  self.box((x+u)/2,(y+v)/2,z,hypot(u-x,v-y),w,h,m,atan2(v-y,u-x))
 def ring(self,x,y,z,r,w,h,m,n=96,a=0,span=tau):
  ring=grid(a,a+span,n)
  vs=[(x+cos(t)*d,y+sin(t)*d,k) for t in ring for d,k in [(r-w/2,z),(r+w/2,z),(r+w/2,z+h),(r-w/2,z+h)]]
  self.add(vs,[(i+j,i+l,i+l+4,i+j+4) for i in range(0,n*4,4) for j,l in [(0,1),(1,2),(2,3),(3,0)]]+[(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)],m)
 def build(self,bevel=0,link=True):
  data=b.data.meshes.new(self.name);data.from_pydata(self.v,[],self.f)
  for m in self.names:data.materials.append(M[m])
  data.polygons.foreach_set('material_index',np.array(self.mat,dtype=np.int32))
  data.update();self.v=[];self.f=[];self.mat=[]
  if not link:return data
  obj=instance(data,self.name,self.group,self.pos,1,self.rot)
  if bevel:
   mod=obj.modifiers.new('边缘圆角','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.55
  return obj
@lru_cache(None)
def loop(n):return [tau*i/n for i in range(n)]
@lru_cache(None)
def caps(n):return [tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
def instance(data,name,group,pos,scale=1,rot=0):
 obj=b.data.objects.new(name,data);collection(group).objects.link(obj);obj.location=pos;obj.rotation_euler.z=rot
 obj.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale
 return obj
def lettering(txt,w,h,pos,angle,m,group,serif=False,extrude=.06,tracking=1.08):
 # Font outlines become ordinary self-contained meshes. The source typeface stays on this machine.
 fontpath='/System/Library/Fonts/'+('Supplemental/Songti.ttc' if serif else 'STHeiti Medium.ttc')
 if txt.isascii():fontpath='/System/Library/Fonts/Supplemental/'+('Times New Roman Bold.ttf' if serif else 'Arial Bold.ttf')
 font=b.data.fonts.get(fontpath)
 if not font:
  font=b.data.fonts.load(fontpath);font.name=fontpath
 c=b.data.curves.new(txt,'FONT');c.body=txt;c.align_x='CENTER';c.align_y='CENTER'
 c.space_character=tracking;c.font=font;c.resolution_u=5;c.extrude=.025;c.bevel_depth=.001;c.bevel_resolution=1
 obj=b.data.objects.new(txt,c);collection(group).objects.link(obj)
 dep=b.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dep)
 data=b.data.meshes.new_from_object(ev)
 b.data.objects.remove(obj,do_unlink=True);b.data.curves.remove(c)
 if len(data.vertices)==0:raise ValueError(txt)
 verts=np.array([v.co[:] for v in data.vertices]);lo=verts.min(axis=0);hi=verts.max(axis=0)
 coords=(verts-(lo+hi)/2)/(hi-lo)*[w,h,extrude]
 data.vertices.foreach_set('co',np.asarray(coords,dtype=np.float32).reshape(-1));data.materials.append(M[m]);data.update()
 obj=instance(data,txt,group,pos);obj.rotation_euler=(pi/2,0,angle)
 return obj
mat('range0','597582',power=.93)
mat('range1','81a0b2',power=1)
mat('range2','acc0c8',power=1)
