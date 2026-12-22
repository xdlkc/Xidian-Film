from atelier import *
def walkers():
 for k,c in [('bag','39485a'),('denim','394155'),('jeans','456581'),('hood','b8c5cf'),('green','41706c'),('navy','223d55'),('face','c69472'),('hair','271c18'),('wine','85312c'),('gray','82888b'),('oat','cbac8a')]:mat(k,c)
 R=random.Random(1981)
 def model(phase,cloth,pant,back,style):
  M=Mesh('行人')
  dy=sin(phase)*.014;dz=.024*(1-cos(2*phase))
  def ring(z,rx,ry,m,n=9,x=0,y=0,tx=None,ty=None,h=.09):
   u=tx if tx is not None else rx;v=ty if ty is not None else ry
   M.add([(x+cos(t)*a,y+sin(t)*d,k+dz) for k,a,d in ((z,rx,ry),(z+h,u,v)) for t in loop(n)],caps(n),m)
  ring(.81,.121,.159,cloth,h=.32,tx=.126,ty=.17)
  ring(1.13,.126,.17,cloth,h=.24,tx=.125,ty=.202)
  ring(1.37,.125,.202,cloth,h=.076,tx=.082,ty=.095)
  ring(1.43,.071,.078,'face',x=.03,h=.08)
  ring(1.49,.065,.068,'face',x=.056,h=.1,tx=.109,ty=.079)
  ring(1.58,.11,.089,'hair',x=.043,h=.086,tx=.092,ty=.08)
  ring(1.665,.092,.08,'hair',x=.043,h=.044,tx=.05,ty=.044)
  ring(1.5,.053,.082,'hair',x=-.013,h=.123)
  if style: ring(1.34,.079,.094,'hair',x=-.061,h=.25)
  ring(.94,.077,.162,back,x=-.164,h=.32,tx=.075,ty=.133)
  ring(1.26,.075,.133,back,x=-.164,h=.091,tx=.046,ty=.085)
  for s in (-1,1):
   hip=Vector((-.02,s*.089,.875+dz))
   sw=phase+(s==1)*pi;stride=cos(sw)
   foot=Vector((stride*.31-.03,s*.095,.085+.146*max(0,sin(sw))))
   knee=(hip+foot)*.5+Vector((.057+.128*max(0,sin(sw)),0,.025))
   M.rod(hip,knee,.088,pant,7,.072);M.rod(knee,foot,.075,pant,7,.051)
   M.rod(foot+Vector((-.03,0,-.022)),foot+Vector((.14,0,-.048)),.065,'ivory' if not style else 'coal',7,.043)
   shoulder=Vector((0,s*.171,1.348+dz))
   elbow=shoulder+Vector((-.12*stride-.055,s*.044,-.279))
   hand=elbow+Vector((.116-.144*stride,-s*.032,-.22))
   M.rod(shoulder,elbow,.081,cloth,7,.059);M.rod(elbow,hand,.064,cloth,7,.045)
   M.rod(hand,hand+Vector((.004,0,-.086)),.043,'face',6,.033)
   M.rod((-.11,s*.145,1.31+dz),(.104,s*.112,1.37+dz),.027,back,7)
   M.rod((.104,s*.112,1.37+dz),(.11,s*.097,1.11+dz),.021,back,7)
  return M
 def linear(action):
  for fc in action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
 def person(x,y,z,angle,first,last,coat=None):
  params=(coat or R.choice(['white','red','green','navy','hood','oat','wine','gray','navy','ivory','coal']),R.choice(['denim','jeans','coal']),R.choice(['bag','coal','ink','rust']),R.randint(0,1))
  M=model(0,*params)
  M.group='10  行人  |  Scale';obj=M.build()
  s=R.uniform(.94,1.073);obj.scale=(s,)*3;obj.rotation_euler.z=angle
  phase=R.randint(0,23)
  obj.shape_key_add(name='步态')
  for i in range(8):
   key=obj.shape_key_add(name='迈步 %i'%i)
   key.data.foreach_set('co',np.asarray(model(-tau*i/8,*params).v,dtype=np.float32).reshape(-1))
   for frame in range(first+3*i-24+phase-24,last+48,24):
    for step,wt in ((-3,0),(0,1),(3,0)):
     key.value=wt;key.keyframe_insert('value',frame=frame+step)
  linear(obj.data.shape_keys.animation_data.action)
  for f in (first,last):
   d=(f-(first+last)/2)*s*1.245/24
   obj.location=(x+cos(angle)*d,y+sin(angle)*d,z)
   obj.keyframe_insert('location',frame=f)
  linear(obj.animation_data.action)
 for p in [(-14,104,.11,.04),(3,124,.112,-1.61),(4.03,124.16,.112,-1.61),(-11,58,.18,1.48),(-12,57.5,.18,1.48),(28,66,.14,-.01),(-38,69,.12,-.03),(62,76,.18,-1.56),(-21,49,.16,2.9),(-24,48,.18,2.9)]:
  person(*p,70,226)
 for p in [(-85,-130,.08,3.07),(-85.55,-129.11,.08,3.07),(-104,-118,.065,-pi/2),(-103.5,-137,.065,pi/2),(-112,-133,.064,-1.63),(-74,-120,.08,pi),(-79,-126,.09,.05),(-118,-137,.06,-1.48),(-105,-102,.07,-pi/2)]:
  person(*p,410,505)
 for p in [(396,-411,.176,.66),(396.5,-411.9,.176,.67),(415,-400,.17,.63),(386,-407,.17,1.35),(410,-410,.18,-1.31)]:
  person(*p,552,650)
