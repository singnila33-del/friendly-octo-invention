"""Metro v1. Run blender -b -P metro.py. Coordinates in metres, t is zero-based."""
import bpy as b, json,sys
from math import sin,cos,pi,sqrt
from mathutils import Vector as V,Matrix
from pathlib import Path
root=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.frame_end=616
r=s.render
r.engine='BLENDER_EEVEE'
r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps=640,360,100,24
r.filepath='//frames/v1_'
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Ambient')
s.world.color=(.82,)*3
if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=8
mats={}
for name,c in dict(brown=(.29,.11,.032),amber=(.94,.29,.056),white=(.99,.99,.99),R=(.81,.027,.016),B=(.012,.16,.82),stone=.55,silver=.32,ink=.068,chalk=.86,lamp=1.).items():
 m=mats[name]=b.data.materials.new(name)
 m.diffuse_color=(*(c if isinstance(c,tuple) else (c,)*3),1)
 nd=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
 if nd:nd.inputs['Base Color'].default_value=m.diffuse_color
 if name in ('lamp','white'):
  if not m.node_tree:m.use_nodes=True
  nd=m.node_tree.nodes.get('Principled BSDF')
  nd.inputs['Emission Color'].default_value=(1,1,1,1)
  nd.inputs['Emission Strength'].default_value=2 if name=='lamp' else .46
def group(n):
 global col
 col=b.data.collections.new(n);s.collection.children.link(col)
def add(n,data):
 o=b.data.objects.new(n,data);col.objects.link(o);return o
b.ops.mesh.primitive_cube_add(size=1)
cube=b.context.object.data
b.data.objects.remove(b.context.object,do_unlink=True)
def box(n,p,d,m='stone',edge=0):
 if n.startswith('head'):
  b.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=.5)
  o=b.context.object;o.name=n;edge=0
  for f in o.data.polygons:f.use_smooth=True
 else:o=add(n,cube.copy())
 o.location=p
 if n=='Vault' and d[1]>1 and m=='silver':m='brown'
 if n in ['Column','Edge','Exit','Grip'] or (n=='Vault' and d[1]<1):m='brown'
 if n in ['Seat','Back']:m='amber'
 o.data.transform(Matrix.Diagonal(V((*d,1))))
 o.data.materials.append(mats[m])
 if edge:
  mod=o.modifiers.new('Soft corners','BEVEL');mod.width=edge;mod.segments=3
 return o
actors={}
for c in 'RB':
 group(c+' | actor')
 actors[c]={}
 for name,d in [('body',(.398,.218,.575)),('head',(.264,.256,.308)),('hips',(.31,.219,.16))]:
  actors[c][name]=box(name+c,(0,)*3,d,c,.005)
 chest=box('Chest '+c,(0,.111,.244),(.222,.009,.079),'white')
 chest.parent=actors[c]['body']
 if c=='R':
  verts=[]
  for k in range(81):
   a=(k-40)*.0197
   for dz in (-.0285,.0285):verts.append((.134*sin(a),.131*cos(a),-.014+.017*((k-40)/40)**2+dz))
  mesh=b.data.meshes.new('Continuous visor')
  mesh.from_pydata(verts,[],[(j,j+1,j+3,j+2) for j in range(0,160,2)])
  stripe=add('Visor R',mesh);mesh.materials.append(mats['white']);stripe.parent=actors[c]['head']
 else:
  for k in range(-9,10):
   a=k*.083
   stripe=box('Visor '+c,(.133*sin(a),.129*cos(a),-.014+(.017*(k/9)**2 if c=='R' else 0)),(.013,.005,.057),'white')
   stripe.rotation_euler.z=-a;stripe.parent=actors[c]['head']
 for j in (3,6,9,12):
  leg=j in (6,12)
  for i in range(2):
   w=(.112 if leg else .091)-.012*i
   actors[c][j+i]=box(c+str(j+i),(0,)*3,(w,w,.445 if leg else [.32,.324][i]),c,.004)
  actors[c][j+2]=box(c+str(j+2),(0,)*3,(.15,.255,.12) if leg else (.094,.091,.15),c,.004)
group('Platform')
box('Deck',(1,15,-.13),(4,44,.26))
box('Edge',(-.795,15,.001),(.38,44,.002),'chalk')
for i in range(5):box('Grip',(-.94+i*.06,15,.004),(.021,44,.006),'silver')
for x in [-.56,-.48]:
 o=box('Stud',(x,-3,.005),(.039,.04,.01),'silver')
 a=o.modifiers.new('Repeat','ARRAY');a.count=330;a.relative_offset_displace=(0,3,0)
box('Bed',(-3,15,-.43),(4,44,.14),'ink')
for x in [-1.87,-3.31]:box('Rail',(x,15,-.2),(.09,44,.17),'silver')
box('Sky',(0,15,3.46),(10,44,.16),'silver')
for x in (-.72,1.16):
 strip=box('Shot01 Tube',(x,14,3.21),(.094,34,.05),'lamp')
 for frame,hidden in [(1,False),(56,True)]:
  strip.hide_render=hidden;strip.keyframe_insert('hide_render',frame=frame)
for yy in range(-4,36,3):
 for x in (-.22,1.65):box('Fluorescent',(x,yy,3.25),(.085,.105,.065),'lamp')
for y in range(-4,36,2):
 box('Joint',(1,y,0),(4,.012,.003),'silver')
 box('Tile',(2.68,y,1.68),(.16,1.99,3.4),'chalk')
 box('Frame',(2.574,y,1.62),(.05,1.62,1.86),'ink')
 box('Poster',(2.54,y,1.62),(.024,1.54,1.77),'stone')
 box('Column',(2.49,y+.94,1.67),(.36,.17,3.4),'silver')
 for i in range(4):box('Sleeper',(-2.6,y+i*.5,-.32),(2.26,.18,.12))
 for i in range(16):
  a=(i+.5)*pi/32
  for radius,w,mat in [(3,1.996,'stone' if y%6 else 'silver'),(2.92,.093,'chalk')]:
   box('Vault',(-1.42-radius*cos(a),y,.35+radius*sin(a)),(.09,w,.30),mat).rotation_euler.y=a
box('Tunnel',(-2,35,1.47),(6,.2,4),'ink')
box('End',(1.6,34.75,1.47),(3,.24,4))
for z in [.3,1.08,1.86,2.64]:box('End trim',(1.6,34.61,z),(3,.04,.045),'silver')
box('End pier',(.18,34.55,1.56),(.16,.24,3.3),'silver')
for x in [-3,-1,-.46]:box('Beacon',(x,34.86,2),(.14,.1,.18),'lamp')
for y in [7,15,23,31]:
 box('Exit',(1.37,y,2.83),(1.3,.12,.36),'ink')
 for side in (-1,1):
  box('Border',(1.37,y-.07,2.83+side*.17),(1.3,.02,.022),'white')
  box('Border',(1.37+side*.64,y-.07,2.83),(.022,.02,.36),'white')
 for i in range(5):box('Seat',(1.56+i*.158,y,.46),(.15,3.12,.073),'chalk',.015)
 box('Back',(2.27,y,.78),(.082,3.12,.71),'stone',.025)
 for k in [-1,1]:
  box('Support',(2,y+k,.22),(.4,.09,.44),'ink')
  box('Arm',(1.91,y+1.34*k,.71),(.78,.07,.06),'ink')
  box('Post',(1.54,y+1.34*k,.57),(.06,.07,.26),'ink')
for x in (-1.16,):box('Return strip',(x,-4,2.29),(.095,.105,.085),'lamp')
group('Light')
for y in range(-2,36,5):
 l=b.data.lights.new('Panel','AREA');l.energy=86;l.size=3.2
 add('Panel',l).location=(-.65,y,3.12)
group('Shots')
cuts=[0,55,152,276,368,480,616]
cams=[]
for i,t in enumerate(cuts[:-1]):
 cam=add('Shot %02d'%(i+1),b.data.cameras.new(str(i+1)))
 cams.append(cam);s.timeline_markers.new(cam.name,frame=t+1).camera=cam
s.camera=cams[0]
variant=json.loads((root/'choice.json').read_text())
rise_id,run_id=variant['rise'],variant['run']
scale=[1,.87,.775][run_id]
motion=json.loads((root/"motion.json").read_text())
cfg=json.loads((root/'settings.json').read_text())
rise=json.loads((root/'rise.json').read_text())
X,Y,Z=map(V,[(1,0,0),(0,1,0),(0,0,1)])
def pose(o,p,q):
 o.location=p;o.rotation_mode='QUATERNION'
 if q.dot(o.rotation_quaternion)<0:q.negate()
 o.rotation_quaternion=q
 for k in ('location','rotation_quaternion'):o.keyframe_insert(k,frame=t+1)
def interp(*pairs):
 for (a,x),(d,y) in zip(pairs,pairs[1:]):
  if t<=d:return x+(y-x)*(t-a)/(d-a)
 return pairs[-1][1]
def bend(a,b,h,L):
 v=b-a
 return (a+b)/2+(h-v.normalized()*h.dot(v.normalized())).normalized()*sqrt(max(0,L*L-v.length_squared/4))
def draw(c,p,tilt):
 parts=actors[c]
 h,shoulder,head=p[:3]
 z=(shoulder-h).normalized();y=z.cross(p[9]-p[3]).normalized()
 q=Matrix([y.cross(z),y,z]).transposed().to_quaternion()
 if c=='B':q=q@Matrix.Rotation(pi,3,'Z').to_quaternion()
 head=shoulder+(head-shoulder).normalized()*.187
 pose(parts['body'],(h+shoulder)/2,q);pose(parts['hips'],h,q)
 pose(parts['head'],head,q@Matrix.Rotation(tilt,3,'X').to_quaternion())
 for j in [3,6,9,12]:
  for i in [j,j+1]:
   v=p[i+1]-p[i]
   pose(parts[i],(p[i]+p[i+1])/2,v.to_track_quat('Z','Y'))
  foot=j in (6,12)
  pose(parts[j+2],p[j+2]+(V((0,.05 if c=='R' else -.05,-.018)) if foot else V()),Matrix.Rotation(.81*lift if c=='B' and j==3 and 55<=t<=151 else 0,3,'Y').to_quaternion())
  if c=='B' and foot and t>=480:
   angle=min(1.04,max(0,p[j+2].z-.078)*3.7)
   pose(parts[j+2],p[j+2]+V((0,-.05,-.018)),Matrix.Rotation(angle,3,'X').to_quaternion())
import numpy as np
offset=json.loads((root/'offset.json').read_text())
params=json.loads((root/'params.json').read_text())
priors={}
for start in [0,480]:
 data=np.load(root/f'prior{start}.npz')
 for n,(row,vis) in enumerate(zip(data['xyz'],data['observed'])):
  priors[start+n]=(data['xyz'][max(0,n-2):n+3].mean(0),vis)
def drive(P,t):
 row,vis=priors[t]
 weight=params['rise' if t<55 else 'run']
 for j,ids in [(3,(14,15,16)),(9,(11,12,13)),(6,(1,2,3)),(12,(4,5,6))]:
  upper,mid,end=P[j:j+3]
  a,b1,c=ids
  if not (vis[a] and vis[b1]):continue
  def axis(i,k):
   x,y,z=row[k]-row[i]
   return V((x,z,-y)).normalized()
  proposal=axis(a,b1)
  old=mid-upper
  # Confidence and direction gate. Keep support endpoints fixed.
  gain=weight*max(0,proposal.dot(old.normalized()))
  if j in (3,9) and t>=480 and vis[c]:
   v=axis(b1,c)
   hand=upper+old.length*proposal+(end-mid).length*v
   end=end.lerp(hand,gain*.5)
   P[j+2]=end
  pole=old.lerp(proposal*old.length,gain)
  if gain>0 and pole.cross(end-upper).length>.001:
   candidate=bend(upper,end,pole,.442 if j in (6,12) else (.318 if t<55 else .319))
   if candidate.z>.08 and (candidate-mid).length<.115:
    P[j+1]=candidate
upper=json.loads((root/'zero.json').read_text())
for t in range(1):
 alpha=(1+cos(pi*min(1,max(0,(t-10)/10))))/2
 rot=Matrix.Rotation(-.31,3,'Z')
 i=next(k for k in range(6) if t<cuts[k+1])
 u=(t-cuts[i])/(cuts[i+1]-cuts[i]-1)
 cam=cams[i]
 p=list(map(V,rise[min(t,47)]))
 if t<55:
  # Hip, spine, left shoulder axis, wrists, ankles, elbow and knee poles.
  keys=[
   (0,[(.018,.04,.185),(-.407,.116,.42),(-.52,-.58,-.69),(-.68,-.13,.075),(.02,.28,.075),(.477,-.13,.078),(.61,.29,.078),(.45,-1,-.34+cfg["arm"]),(.6,0,.75),(.32,.9,.27),(.36,-.24,1)]),
   (9,[(.07,.03,.19),(-.32,.12,.49),(-.45,-.57,-.67),(-.561,-.104,.075),(.36,.22,.69),(.477,-.13,.078),(.49,.43,.078),(-.18,-1,.15),(.85,-.46,.015),(.02,.08,1),(-1,.56,.12)]),
   (16,[(.091,.053,.435),(-.155,.458,.418),(-.85,-.48,.15),(-.519,.077,.075),(-.01,.92,.081),(.325,.045,.09),(.751,-.145,.078),(-.35,-1,0),(-.4,1,-.5),(-1,.68,-.055),(.65,.2,-.09)]),
   (20,[(.2,.11,.69),(.064,.427,1.02),(-.94,-.15,-.2),(-.442,.16,.54),(.45,.64,.63),(.068,.09,.078),(.56,-.17,.078),(-1,-1,0),(.7,.3,0),(-.4,1,0),(.6,1,0)]),
   (25,[(.26,.15,.907),(.24,.23,1.38),(-1,0,.035),(-.16,.15,.82),(.612,.12,.797),(.11,.14,.078),(.4,.15,.078),(-1,-.3,0),(1,-.4,0),(-.32,1,0),(.32,1,0)]),
   (54,[(.26,.15,.904),(.25,.22,1.38),(-1,0,.01),(-.095,.12,.794),(.621,.15,.808),(.11,.14,.078),(.4,.15,.078),(-1,-.2,0),(1,-.3,0),(-.32,1,0),(.32,1,0)])]
  for (ta,aa),(tb,bb) in zip(keys,keys[1:]):
   if t<=tb:
    m=(t-ta)/(tb-ta);m=m*m*(3-2*m)
    h,sh,left,wl,wr,fl,fr,el,er,kl,kr=[V(a).lerp(V(b),m) for a,b in zip(aa,bb)];break
  # Single-sided occlusion hypotheses, blended back to measured contact timing.
  fade=(1+cos(pi*min(1,t/14)))*.5*sin(pi*min(1,t/6)/2)**2
  fr.x-=params["foot"]*(1+cos(pi*min(1,t/9)))/2
  fr+=V((0,-.10,.0))*fade*rise_id
  kr+=V((.16,-.30,.05))*fade*rise_id
  kl+=V((.015,-.16,.035))*fade*rise_id
  el+=V((-.065,.025,-.04))*fade*rise_id
  z=(sh-h).normalized();sh=h+.484*z
  left=(left-z*left.dot(z)).normalized()
  # Fixed support during the weight transfer. Release smoothly before the turn.
  lock=max(0,min(1,(15-t)/6))
  wl=wl.lerp(V((-.68,-.13,.075)),lock)
  if t<=9:
   fr.z=fl.z=.078
   wl.z=.075
  if t<=10:
   side=-left
   front=z.cross(side).normalized()
   floor=.199*abs(side.z)+.109*abs(front.z)+.2875*abs(z.z)
   dz=max(0,floor-((h+sh)/2).z)
   h.z+=dz;sh.z+=dz
  p=[h,sh,sh+.19*z]
  for sign,wrist,foot,ep,kp in [(1,wl,fl,el,kl),(-1,wr,fr,er,kr)]:
   arm=sh+sign*.209*left;hip=h+sign*.10*left
   elbow=bend(arm,wrist,ep,.318);knee=bend(hip,foot,kp,.442)
   elbow.z=max(.063,elbow.z);knee.z=max(.075,knee.z)
   p.extend([arm,elbow,wrist,hip,knee,foot])
 if t>=55:
  a=interp((48,.18),(54,.26),(152,.51),(275,.38),(368,.18),(479,.09))
  h=p[0];p[1]=h+.48*V((0,sin(a),cos(a)))
  p[2]=p[1]+.205*V((0,sin(a+.13),cos(a+.13)))
  for j,k in [(3,-1),(9,1)]:
   p[j]=p[1]+X*k*.21
   p[j+1]=p[j]+V((k*.096,-.068,-.276));p[j+2]=p[j+1]+V((k*.072,.05,-.32))
 if t<55:drive(p,t)
 if t<20:
  up=[rot@V(x) for x in upper[min(t,16)]]
  p=[x.lerp(y,alpha) for x,y in zip(p,up)]
  if t<=10:
   p[5]=rot@V((-.635,.09,.047))
   p[8].z=p[14].z=.078
  if t==0:p[11].z=.0455
  z=(p[1]-p[0]).normalized()
  y=z.cross(p[9]-p[3]).normalized();x=y.cross(z)
  base=.199*abs(x.z)+.109*abs(y.z)+.2875*abs(z.z)
  dz=base-(p[0].z+p[1].z)/2
  if t>9:dz=max(0,dz)
  for k in [0,1,2,3,6,9,12]:p[k].z+=dz
  for k in (3,6,9,12):
   pole=p[k+1]-p[k]
   p[k+1]=bend(p[k],p[k+2],pole,.318 if k in (3,9) else .442)
   p[k+1].z=max(.082,p[k+1].z)
 if t==0:
  p[2]=p[1]+rot@V((-.147,-.083,.174))
  p[4]=rot@V((-.512,-.098,.062))
  p[5]=rot@V((-.683,.112,.071))
  p[10]=rot@V((.145,-.126,.317))
  p[11]=rot@V((.287,-.105,.026))
 draw('R',p,interp((0,0),(54,0),(152,-.075),(200,.22),(220,.32),(250,.39),(275,.373),(368,.16),(450,.355),(479,.32)) + (min(.26,max(0,(cfg["lens"]-1)*19))*(1+cos(pi*(t-368)/40))/2 if 368<=t<408 else 0))
 if t==0:
  # Flex and flatten the load-bearing side of the torso at the platform.
  for name in ('body','hips'):
   obj=actors['R'][name]
   if name=='body':
    import bmesh
    bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>.5],cuts=9,use_grid_fill=True)
    bm.to_mesh(obj.data);bm.free()
   basis=obj.shape_key_add(name='Basis')
   key=obj.shape_key_add(name='Side support')
   R=obj.rotation_quaternion
   for vi,v in enumerate(key.data):
    w=obj.location+R@v.co
    if w.z<.23 and abs(v.co.z)>.28:
     w.z=max(0,w.z*.20-.0001)
     v.co=R.inverted()@(w-obj.location)
   if name=='body':
    for vi,v in enumerate(key.data):
     co=basis.data[vi].co
     if abs(co.z)<.28:
      ends=sorted((a for a in obj.data.vertices if abs(a.co.z)>.28 and abs(a.co.x-co.x)<.001 and abs(a.co.y-co.y)<.001),key=lambda a:a.co.z)
      v.co=key.data[ends[0].index].co.lerp(key.data[ends[-1].index].co,(co.z+.2875)/.575)
   key.value=1;key.keyframe_insert('value',frame=1)
  for j in [11]:pose(actors['R'][j],p[j],Matrix.Rotation(pi/2,3,'Y' if j==5 else 'X').to_quaternion())
  palm=actors['R'][11]
  palm.scale=(1.28,.571,1.04)
  palm.keyframe_insert('scale',frame=1)
  palm.scale=(1,1,1)
  palm.keyframe_insert('scale',frame=5)
  palm.rotation_quaternion=Matrix.Rotation(-.27,3,'Z').to_quaternion()@palm.rotation_quaternion
  palm.keyframe_insert('rotation_quaternion',frame=1)
  hand=actors['R'][5]
  hand.scale=(.94,.51,1.06)
  hand.keyframe_insert('scale',frame=1)
  hand.keyframe_insert('scale',frame=21)
  hand.scale=(1,1,1);hand.keyframe_insert('scale',frame=26)
  direction=V((0,1,0))
  pose(hand,V((-.638,p[5].y+.025,.04)),direction.to_track_quat('Z','Y'))
 run=t>=480
 dt=max(0,t-480) if run else max(0,min(96,t-55))+max(0,min(91,t-276))
 period=27 if run else 26
 speed=params["travel"]*.059*cfg["travel"]*motion["move"] if run else .041
 if run:
  time=t+(motion['phase'][t-480]-(t-480))*[1,.52,.24][run_id]
  knots=[(480,0),(496,.57),(500,.75),(550,2.5),(592,4),(615,5)]
  dt=period*next(x+(y-x)*(time-a)/(d-a) for (a,x),(d,y) in zip(knots,knots[1:]) if time<=d)
 by=16.8 if i==0 else 30-187*.041-dt*speed if run else 30-dt*speed
 phase=(dt/period+(.11 if run else 0))%1
 wave=sin(2*pi*phase)
 h=V((.46+(.008*scale**3 if run else .026)*wave,by,.884+(.012*scale if run else (.042 if i==3 else .013))*wave**2))
 sh=h+V((0,-.106 if run else -.045,.484 if run else .492))
 q=[h,sh,sh+V((0,-.043,.213))]
 for k in (-1,1):
  d=(phase+(.5 if k==1 else 0))%1
  v=sin(2*pi*d);w=cos(2*pi*d)
  A=sh+X*k*.227+Y*w*.049
  if i==0:
   A=sh+X*k*.201
   E=A+V((-k*.005,-.032,-.309));H=E+V((0,-.035,-.31))
  elif run:
   a=-.017-.032*run_id+.943*scale*motion["swing"]*cos(2*pi*(d-.1))
   E=A+.31*V((k*.235,sin(a),-cos(a)))
   H=E+.313*V((-k*.36,-cos(a+.04),-sin(a+.04)))
  else:
   E=A+V((k*.056,.088*w,-.30))
   H=E+V((k*.025,.085*w-.049,-.302))
   if k==-1 and i==1:
    lift=interp((55,0),(82,0),(98,.815),(115,1),(125,1),(150,.862),(151,.86))
    settle=interp((55,0),(125,0),(150,1),(151,1))
    H=H.lerp(sh+V((.024,-.234,.067)),lift)
    E=bend(A,H,V((-.69-.32*settle,.04,-1)),.317)
  hip=h+X*k*.1
  stance=.22 if run else .5
  f=(d-stance)/(1-stance)
  off=speed*period*(d-stance/2-(0 if f<0 else f*f*(3-2*f)))
  ankle=V((.46+(.084 if run else .1)*k,by+off,.078+(0 if f<0 else (scale*(.411-.032*sin(pi*f)**10) if run else .094)*sin(pi*f)**2)))
  if run and f>0:ankle.x-=k*.042*scale*sin(pi*f)**2
  if i==0:ankle=V((.46+.12*k,by,.078))
  q.extend([A,E,H,hip,bend(hip,ankle,-Y,.442),ankle])
 if i==0:q=[point-X*.69 for point in q]
 if run:
  drive(q,t)
  if t>=611:assert q[14].z>q[8].z and q[14].x>q[8].x,(t,q[14],q[8])
 draw('B',q,.1)
 if i==0:
  eye=V((-.71+.33*u,-2.04+.79*u**2,interp((0,.29),(16,.38),(25,.79),(47,.804),(54,.847))))
  aim=V((-.04+.002*u,0,interp((0,.32),(11,.38),(16,.445),(25,1.056),(35,1.087),(50,1.197),(54,1.186))))
  lens,shift=35-3*u-1*u**3,0
  if t<16 and rise_id:
   ease=sin(pi*t/16)**2
   lens*=1+.031*ease;shift-=.008*ease
   aim.z-=.009*ease
  if t<26:aim.z+=motion["rise"][t]*(aim-eye).length*36/(640*lens)
 elif i==1:
  eye=V((1.02,by-2.94+.24*u,1.49));aim=V((.46,by,1.31+.023*u));lens,shift=52,-.205+.013*wave
 elif i in [2,4]:
  close=i==4
  dist=.642+.297*u if close else interp((152,1.17),(200,1.034),(220,.994),(250,.968),(275,.956))
  eye=V((.22,p[2].y+dist,1.59 if close else 1.28+.174*u))
  aim=p[2]-Z*((.077-.01*u) if close else .061-.032*u)
  lens,shift=(62*(1+(cfg["lens"]-1)*(1-u)**3),.031*(1-u)) if close else (53,-.032)
 elif i==3:
  eye=V((1.14,by-1.69,1.55));aim=V((.46,by,1.422+.025*u));lens,shift=55,-.269
 else:
  # Separate linear dolly from gait timing, compensate subject scale optically.
  dolly=30-187*.041-135*u*speed
  gap=4.94-.12*u
  eye=V((.22,dolly-gap,1.26));aim=V((.46,by,.952+.13*u));lens,shift=46*(gap+by-dolly)/gap,-.084+.042*u-motion["pan"][t-480]/640
  if run_id:
   # Flat final pan, move the correction earlier, suppress end reversal.
   blend=(1-cos(pi*max(0,min(1,(t-577)/14))))/2
   shift=(1-blend)*shift+blend*(-.091+.022*(1-cos(pi*max(0,min(1,(t-578)/36))))/2)
  if abs(t-505)<17:lens*=1+.0204*(1+cos(pi*(t-505)/17))/2
  if t>598:aim.z-=.012*(1-cos(pi*(t-598)/17))/2
 dx,dy=offset[t]
 gain=params["cam"] if t<55 else params["pan"]
 roll=0
 if t<55:
  anchors=[(0,-2,-2,1,1.45),(4,-4,-2,1.02,1.8),(9,-11,-1,1.055,2.4),(16,10,3,.95,-5),(20,8,21,1.02,-6),(25,-13,13,.974,-6),(35,15,-27,.93,-4),(50,29,6,.987,-3),(54,14,16,1,-4)]
  tx,ty,zoom,roll=[interp(*[(a[0],a[k]) for a in anchors]) for k in [1,2,3,4]]
  lens*=zoom
  shift-=tx/640
  dy+=ty/gain if gain else 0
 shift-=gain*dx/640
 cam.data.shift_y=gain*dy/640
 cam.data.keyframe_insert('shift_y',frame=t+1)
 if t<20:
  eye=eye.lerp(rot@V((0,-2.1,.20)),alpha)
  aim=aim.lerp(V((0,0,.20)),alpha)
  lens=lens*(1-alpha)+alpha*620*36/640
  shift*=1-alpha;roll*=1-alpha
  horizon=interp((0,233),(3,253),(6,274),(9,286),(12,292),(16,305))-620*.20/2.1
  cam.data.shift_y=(1-alpha)*cam.data.shift_y+alpha*(horizon-180)/640
  cam.data.keyframe_insert('shift_y',frame=t+1)
 pose(cam,eye,(aim-eye).to_track_quat('-Z','Y')@Matrix.Rotation(-roll*pi/180,3,'Z').to_quaternion())
 for name,val in [('lens',lens),('shift_x',shift)]:
  setattr(cam.data,name,val);cam.data.keyframe_insert(name,frame=t+1)
s.frame_set(1)
for n in ['bodyR','hipsR','R4','headR']:
 ob=b.data.objects[n]
 b.context.view_layer.update()
 obj=ob.evaluated_get(b.context.evaluated_depsgraph_get())
 if n=='headR':
  ob.location+=rot@V((-.029,0,.016))
 else:ob.location.z+=(.010 if n=='R4' else 0)-min((obj.matrix_world@v.co).z for v in obj.data.vertices)
 ob.keyframe_insert('location',frame=1)
b.context.view_layer.update()


from mathutils.bvhtree import BVHTree
from math import floor,ceil
deps=b.context.evaluated_depsgraph_get()
def tree(ob):
 obj=ob.evaluated_get(deps)
 pts=[obj.matrix_world@v.co for v in obj.data.vertices]
 return BVHTree.FromPolygons(pts,[list(f.vertices) for f in obj.data.polygons]),pts
ground=[(o.name,tree(o)[0]) for o in s.objects if o.name.split('.')[0] in ['Deck','Edge','Grip','Stud']]
def clearance(name):
 mesh,pts=tree(b.data.objects[name])
 def span(i):
  return range(floor(min(v[i] for v in pts)*1000),ceil(max(v[i] for v in pts)*1000)+1)
 gap=1;hit=None
 for ix in span(0):
  for iy in span(1):
   x=ix/1000;y=iy/1000
   p=mesh.ray_cast(V((x,y,-.1)),V((0,0,1)))[0]
   if p is None:continue
   for n,g in ground:
    h=g.ray_cast(V((x,y,.25)),V((0,0,-1)))[0]
    if h is not None and p.z-h.z<gap:gap=p.z-h.z;hit=(n,x,y)
 return gap,hit
for name in ['R4','R3','R5','R11']:
 gap,hit=clearance(name)
 if name in ('R4','R5','R11'):
  obj=b.data.objects[name];obj.location.z-=gap;obj.keyframe_insert('location',frame=1)
  b.context.view_layer.update();gap,hit=clearance(name)
 print('touch',name,gap,hit)
 assert gap>=-.0001

s.frame_end=10
A=actors['R']
fix={j:(A[j].location.copy(),A[j].rotation_quaternion.copy()) for j in [4,5,11]}
start=[w.copy() for w in p]
for t in range(1,10):
 m=t/9;u=m*m*(3-2*m)
 p=[x.lerp(rot@V(y),u) for x,y in zip(start,upper[9])]
 p[5]=start[5]
 p[4]=start[4].lerp(rot@V((-.486,-.11,.145)),u)
 p[10]=rot@V((interp((0,.158),(3,.21),(6,.155),(9,.02)),interp((0,-.157),(3,-.1),(6,.08),(9,.22)),interp((0,.351),(3,.46),(6,.625),(9,.683))))
 p[11]=rot@V((interp((0,.287),(3,.47),(6,.39),(9,.105)),interp((0,-.105),(3,-.034),(6,.12),(9,.31)),interp((0,.026),(3,.25),(6,.70),(9,.812))))
 f=max(0,min(1,(t-2)/4));f=f*f*(3-2*f)
 p[14]=start[14].lerp(rot@V((.56,.084,.078)),f);p[14].z=.078+.095*sin(pi*f)
 p[8]=start[8].lerp(rot@V((.085,.83,.078)),u)
 p[8].z=.078
 for j in (6,12):
  p[j+1]=bend(p[j],p[j+2],p[j+1]-p[j],.442)
  p[j+1].z=max(.085,p[j+1].z)
 draw('R',p,0)
 pose(A[5],*fix[5])
 pose(A[14],p[14]+rot@V((.049*u,.05*(1-u),-.018)),Matrix.Rotation(-1.88*u,3,'Z').to_quaternion())
 pose(A[11],p[11],fix[11][1].slerp((p[11]-p[10]).to_track_quat('Z','Y'),u))
 for name in ['body','hips']:
  key=A[name].data.shape_keys.key_blocks['Side support'];key.value=1-u;key.keyframe_insert('value',frame=t+1)
 cam.data.shift_y=(interp((0,233),(3,253),(6,274),(9,275))-620*.20/2.1-180)/640
 cam.data.keyframe_insert('shift_y',frame=t+1)
 s.frame_set(t+1)
 for name in ['hips','body',4,11,7,13]:
  obj=A[name];ev=obj.evaluated_get(b.context.evaluated_depsgraph_get())
  lo=min((ev.matrix_world@v.co).z for v in ev.data.vertices)
  target=.010 if name==4 else 0
  if name=='hips' or lo<target:
   obj.location.z+=target-lo;obj.keyframe_insert('location',frame=t+1)
 b.context.view_layer.update()
 print('anchor',t,(A[5].location-fix[5][0]).length)

s.frame_end=17
prev=[rot.transposed()@x for x in p]
c0=cam.location.copy()
cam.keyframe_insert('location',frame=10)
for attr in ['shift_x','lens']:cam.data.keyframe_insert(attr,frame=17)
for t in range(10,17):
 u=(t-9)/7
 k=u*u*(3-2*u)
 def mix(i,a,b,c):
  w=[prev[i],V(a),V(b),V(c)]
  for j,(lo,hi) in enumerate([(9,11),(11,13),(13,16)]):
   if t<=hi:return w[j].lerp(w[j+1],(t-lo)/(hi-lo))
 h=mix(0,(.055,.015,.215),(.09,.015,.383),(.103,.10,.51))
 sh=mix(1,(-.236,.224,.48),(-.266,.22,.482),(-.278,.361,.407))
 z=(sh-h).normalized();sh=h+.484*z
 l=mix(3,(-.385,.138,.321),(-.339,.039,.365),(-.335,.16,.326))-sh
 l=(l-z*l.dot(z)).normalized()
 p=[h,sh,sh+mix(2,(-.405,.185,.532),(-.48,.085,.432),(-.504,.16,.284)).__sub__(sh).normalized()*.187]
 for j,sign in [(3,1),(9,-1)]:
  arm=sh+.209*sign*l;hip=h+.1*sign*l
  if sign==1:
   wrist=prev[5]
   elbow=bend(arm,wrist,V((-.28,-1,-.54)),.318)
   knee=mix(7,(.23,.16,.225),(.052,-.164,.075),(.036,-.21,.075))
   ankle=mix(8,(.35,.55,.165),(.45,-.12,.078),(.369,-.12,.078))
  else:
   wrist=mix(11,(.118,.54,.72),(-.17,.718,.17),(-.414,.602,.046))
   elbow=bend(arm,wrist,V((.5,1,.31)),.318)
   ankle=mix(14,(.56,.084,.078),(.644,-.047,.078),(.661,.005,.165))
   knee=mix(13,(.465,.05,.506),(.458,.11,.371),(.383,.036,.226))
  p.extend([arm,elbow,wrist,hip,knee,ankle])
 p=[rot@x for x in p];draw('R',p,0)
 pose(A[5],*fix[5])
 pose(A[11],p[11],(p[11]-p[10]).to_track_quat('Z','Y').slerp(fix[11][1],k))
 for j in (8,14):
  angle=(-1.88 if j==14 else -1.88*k)
  q=Matrix.Rotation(angle,3,'Z')@Matrix.Rotation((-1.11 if j==14 else -.16)*k,3,'X')
  pose(A[j],p[j]+rot@V((.061,-.08 if j==8 else .004,-.018)),q.to_quaternion())
 cam.location=c0+V((0,0,.29*k));cam.keyframe_insert('location',frame=t+1)
 cam.data.shift_y=(275+12*k-620*(.20+.29*k)/2.1-180)/640
 cam.data.keyframe_insert('shift_y',frame=t+1)
 s.frame_set(t+1)
 for name in ['hips','body',4,11,7,13,8,14,6,12,10,3,'head']:
  obj=A[name];ev=obj.evaluated_get(b.context.evaluated_depsgraph_get())
  lo=min((ev.matrix_world@v.co).z for v in ev.data.vertices)
  target=.010 if name==4 else 0
  if (name==11 and t>=15) or (name=='hips' and t<=11) or (name==7 and t>=13) or name==14 or (name==8 and t>=13) or lo<target:
   obj.location.z+=target-lo;obj.keyframe_insert('location',frame=t+1)
 b.context.view_layer.update()
 for j in [5,7,14]:
  ev=A[j].evaluated_get(b.context.evaluated_depsgraph_get())
  print('base mm',t,j,round(1000*min((ev.matrix_world@v.co).z for v in ev.data.vertices),2))
 print('anchor',t,(A[5].location-fix[5][0]).length)

s.frame_end=616
body=A['body']
arch=body.shape_key_add(name='Spine flexion',from_mix=False)
for vert in arch.data:
 vert.co.y-=.095*max(0,1-(vert.co.z/.2875)**2)
for frame,amt in [(0,0),(10,0),(13,.6),(16,1),(19,.96),(22,.56),(26,.14),(31,0)]:
 arch.value=amt;arch.keyframe_insert('value',frame=frame+1)
def join(P):
 for j in (3,4,6,7,9,10,12,13):
  obj=A[j];obj.scale.z=((P[j+1]-P[j]).length+.003)/(.445 if j in [6,7,12,13] else .32 if j in [3,9] else .324)
  obj.keyframe_insert('scale',frame=t+1)
for j in (3,4,6,7,9,10,12,13):
 A[j].keyframe_insert('scale',frame=17)

prev=[rot.transposed()@x for x in p]
for t in range(17,26):
 T=t
 t=T
 def at(i,*pts):
  a=[prev[i]]+list(map(V,pts))
  for j,(lo,hi) in enumerate([(16,18),(18,20),(20,21),(21,23),(23,25)]):
   if t<=hi:return a[j].lerp(a[j+1],(t-lo)/(hi-lo))
 h=at(0,(.127,.08,.523),(.205,.056,.585),(.218,.066,.63),(.255,.09,.731),(.25,.13,.808))
 sh=at(1,(-.287,.311,.417),(-.155,.318,.75),(-.12,.34,.856),(-.01,.333,1.08),(.185,.301,1.249))
 z=(sh-h).normalized();sh=h+.484*z
 l=(prev[3]-prev[1]).normalized().lerp(V((-1,0,0)),min(1,(t-16)/5))
 l=(l-z*l.dot(z)).normalized()
 p=[h,sh,sh+.187*(z+V((-.21,.15,-.01))).normalized().lerp(V((-.9,-.45,-.23)),max(0,(21-t)/5))]
 for j,sign in [(3,1),(9,-1)]:
  arm=sh+.209*sign*l;hip=h+.1*sign*l
  if sign==1:
   wrist=at(5,prev[5],prev[5],(-.522,.161,.145),(-.355,.195,.602),(-.314,.204,.788))
   elbow=bend(arm,wrist,V((-.38,-.94,-.49)),.318)
   elbow=prev[4].lerp(elbow,min(1,(t-16)/4))
   knee=at(7,(-.124,-.14,.073),(-.115,-.08,.105),(-.097,-.05,.159),(-.055,.027,.289),(.015,.166,.395))
   ankle=at(8,(.167,-.278,.146),(.074,-.261,.177),(.064,-.271,.167),(.017,-.22,.092),(.064,-.123,.078))
  else:
   wrist=at(11,(-.414,.602,.046),(-.074,.72,.211),(.12,.727,.343),(.413,.59,.61),(.581,.369,.758))
   elbow=bend(arm,wrist,V((.7,.25,.05)),.318)
   ankle=at(14,(.658,.01,.165),(.509,.028,.087),(.468,.048,.078),(.432,.083,.078),(.412,.083,.078))
   knee=bend(hip,ankle,V((.15,1,0)),.442)
  p.extend([arm,elbow,wrist,hip,knee,ankle])
 p=[rot@x for x in p]
 floorY=interp((16,287),(18,304),(20,354),(21,376),(23,471),(25,541))
 height=interp((16,.49),(18,.53),(20,.66),(21,.694),(23,.786),(25,.91))
 f=interp((16,620),(20,643),(25,699))
 slide=interp((16,0),(18,.015),(20,.048),(21,.063),(23,.091),(25,.087))
 k=(t-16)/9;lift=min(1,max(0,(t-20)/4))
 t=T
 join(p)
 draw('R',p,0)
 if t<=20:pose(A[5],*fix[5])
 else:pose(A[5],p[5],fix[5][1].slerp((p[5]-p[4]).to_track_quat('Z','Y'),lift))
 pose(A[11],p[11],fix[11][1].slerp((p[11]-p[10]).to_track_quat('Z','Y'),k))
 for j in (8,14):
  q=Matrix.Rotation(-1.88*(1-min(1,k*1.8))-.31*min(1,k*1.8),3,'Z')@Matrix.Rotation((-1.11 if j==14 else -.16)*max(0,1-k*2),3,'X')
  pose(A[j],p[j]+rot@V((.061*(1-k),(-.08 if j==8 else .004)*(1-k)+.04*k,-.018)),q.to_quaternion())
 zoom=1-.17*lift
 f*=zoom
 cam.location=c0+V((0,0,height-.20))+rot@V((0,2.1*(1-zoom),0));cam.keyframe_insert('location',frame=t+1)
 cam.data.shift_y=(floorY-f*height/(2.1*zoom)-180)/640
 cam.data.shift_x=-slide
 cam.data.lens=f*36/640
 for attr in ['shift_x','shift_y','lens']:cam.data.keyframe_insert(attr,frame=t+1)
 s.frame_set(t+1)
 for name in ['hips','body',4,11,7,13,8,14,6,12,10,3,'head']:
  obj=A[name];ev=obj.evaluated_get(b.context.evaluated_depsgraph_get())
  lo=min((ev.matrix_world@v.co).z for v in ev.data.vertices)
  target=.010 if name==4 else 0
  if name==14 or (name==11 and t<=18) or (name==7 and t<=19) or lo<target:
   obj.location.z+=target-lo;obj.keyframe_insert('location',frame=t+1)
 b.context.view_layer.update()
 print(t,'support', (A[5].location-fix[5][0]).length)

prev=[rot.transposed()@x for x in p]
for t in range(26,55):
 u=min(1,(t-25)/7);u=u*u*(3-2*u)
 m=(t-25)/29
 h=prev[0].lerp(V((.264,.14,.904)),u)
 sh=h+((prev[1]-prev[0]).lerp(V((-.032,.125,.47)),u)).normalized()*.484
 p=[h,sh,sh+((prev[2]-prev[1]).lerp(V((0,.075,.18)),u)).normalized()*.187]
 for j,sign in [(3,-1),(9,1)]:
  arm=sh+V((sign*.209,0,.01*sign+.033*sign*sin(pi*m)))
  wrist=prev[j+2].lerp(sh+V((sign*(.41-.046*m),-.07,-.56)),u)
  if sign<0:
   wrist+=V((-.045,.095,.135))*sin(pi*min(1,(t-25)/12))
  wrist+=V((sign*.052,0,.041))*sin(pi*m)
  elbow=bend(arm,wrist,V((sign,-1,.13)),.318)
  elbow=prev[j+1].lerp(elbow,min(1,(t-25)/4))
  if sign<0:elbow.z-=.096*sin(pi*min(1,(t-25)/12))
  hip=h+V((sign*.10,0,0))
  ankle=prev[j+5].lerp(V((.26+.216*sign,.13,.078)),u)
  p.extend([arm,elbow,wrist,hip,bend(hip,ankle,V((0,1,0)),.442),ankle])
 p=[rot@x for x in p];drive(p,t);join(p);draw('R',p,0)
 height=.91-.09*m
 d=2.1-.59*m*m
 f=699-109*m
 top=interp((25,92),(28,40),(32,-15),(36,-22),(42,1),(50,54),(54,68))
 zoom=.83+.25*min(1,m*1.15)
 f*=zoom;d*=zoom
 cam.location=rot@V((0,-d,height));cam.keyframe_insert('location',frame=t+1)
 cam.data.shift_y=(top+11*m-180+f*(p[2].z+.154-height)/(d+(rot.transposed()@p[2]).y))/640
 cam.data.shift_x=-.087+.056*u+.006*m
 cam.data.lens=f*36/640
 for attr in ['shift_x','shift_y','lens']:cam.data.keyframe_insert(attr,frame=t+1)
for j in (3,4,6,7,9,10,12,13,5):
 A[j].keyframe_insert('scale',frame=55);A[j].scale=(1,1,1);A[j].keyframe_insert('scale',frame=56)
s.frame_set(1)
for obj in actors['B'].values():
 for attr in ['location','rotation_quaternion']:obj.keyframe_insert(attr,frame=55)
params.update(run=.14,travel=1.0,pan=.09)
for t in range(55,616):

 i=next(k for k in range(6) if t<cuts[k+1])
 u=(t-cuts[i])/(cuts[i+1]-cuts[i]-1)
 cam=cams[i]
 p=list(map(V,rise[min(t,47)]))
 if t>=55:
  a=interp((48,.18),(54,.26),(152,.51),(275,.38),(368,.18),(479,.09))
  h=p[0];p[1]=h+.48*V((0,sin(a),cos(a)))
  p[2]=p[1]+.205*V((0,sin(a+.13),cos(a+.13)))
  for j,k in [(3,-1),(9,1)]:
   p[j]=p[1]+X*k*.21
   p[j+1]=p[j]+V((k*.096,-.068,-.276));p[j+2]=p[j+1]+V((k*.072,.05,-.32))
 if t<55:drive(p,t)
 draw('R',p,interp((0,0),(54,0),(152,-.075),(200,.22),(220,.32),(250,.39),(275,.373),(368,.16),(450,.355),(479,.32)) + (min(.26,max(0,(cfg["lens"]-1)*19))*(1+cos(pi*(t-368)/40))/2 if 368<=t<408 else 0))
 run=t>=480
 dt=max(0,t-480) if run else max(0,min(96,t-55))+max(0,min(91,t-276))
 period=27 if run else 26
 speed=params["travel"]*.059*cfg["travel"]*motion["move"] if run else .041
 if run:
  time=t+(motion['phase'][t-480]-(t-480))*[1,.52,.24][run_id]
  knots=[(480,0),(496,.57),(500,.75),(550,2.5),(592,4),(615,5)]
  dt=period*next(x+(y-x)*(time-a)/(d-a) for (a,x),(d,y) in zip(knots,knots[1:]) if time<=d)
 by=16.8 if i==0 else 30-187*.041-dt*speed if run else 30-dt*speed
 phase=(dt/period+(.11 if run else 0))%1
 wave=sin(2*pi*phase)
 h=V((.46+(.008*scale**3 if run else .026)*wave,by,.884+(.012*scale if run else (.042 if i==3 else .013))*wave**2))
 sh=h+V((0,-.106 if run else -.045,.484 if run else .492))
 q=[h,sh,sh+V((0,-.043,.213))]
 for k in (-1,1):
  d=(phase+(.5 if k==1 else 0))%1
  v=sin(2*pi*d);w=cos(2*pi*d)
  A=sh+X*k*.227+Y*w*.049
  if i==0:
   A=sh+X*k*.201
   E=A+V((-k*.005,-.032,-.309));H=E+V((0,-.035,-.31))
  elif run:
   a=-.017-.032*run_id+.943*scale*motion["swing"]*cos(2*pi*(d-.1))
   E=A+.31*V((k*.235,sin(a),-cos(a)))
   H=E+.313*V((-k*.36,-cos(a+.04),-sin(a+.04)))
  else:
   E=A+V((k*.056,.088*w,-.30))
   H=E+V((k*.025,.085*w-.049,-.302))
   if k==-1 and i==1:
    lift=interp((55,0),(82,0),(98,.815),(115,1),(125,1),(150,.862),(151,.86))
    settle=interp((55,0),(125,0),(150,1),(151,1))
    H=H.lerp(sh+V((.024,-.234,.067)),lift)
    E=bend(A,H,V((-.69-.32*settle,.04,-1)),.317)
  hip=h+X*k*.1
  stance=.22 if run else .5
  f=(d-stance)/(1-stance)
  off=speed*period*(d-stance/2-(0 if f<0 else f*f*(3-2*f)))
  ankle=V((.46+(.084 if run else .1)*k,by+off,.078+(0 if f<0 else (scale*(.411-.032*sin(pi*f)**10) if run else .094)*sin(pi*f)**2)))
  if run and f>0:ankle.x-=k*.042*scale*sin(pi*f)**2
  if i==0:ankle=V((.46+.12*k,by,.078))
  q.extend([A,E,H,hip,bend(hip,ankle,-Y,.442),ankle])
 if i==0:q=[point-X*.69 for point in q]
 if run:
  drive(q,t)
  if t>=611:assert q[14].z>q[8].z and q[14].x>q[8].x,(t,q[14],q[8])
 draw('B',q,.1)
 if i==0:
  eye=V((-.71+.33*u,-2.04+.79*u**2,interp((0,.29),(16,.38),(25,.79),(47,.804),(54,.847))))
  aim=V((-.04+.002*u,0,interp((0,.32),(11,.38),(16,.445),(25,1.056),(35,1.087),(50,1.197),(54,1.186))))
  lens,shift=35-3*u-1*u**3,0
  if t<16 and rise_id:
   ease=sin(pi*t/16)**2
   lens*=1+.031*ease;shift-=.008*ease
   aim.z-=.009*ease
  if t<26:aim.z+=motion["rise"][t]*(aim-eye).length*36/(640*lens)
 elif i==1:
  eye=V((1.02,by-2.94+.24*u,1.49));aim=V((.46,by,1.31+.023*u));lens,shift=52,-.205+.013*wave
 elif i in [2,4]:
  close=i==4
  dist=.642+.297*u if close else interp((152,1.17),(200,1.034),(220,.994),(250,.968),(275,.956))
  eye=V((.22,p[2].y+dist,1.59 if close else 1.28+.174*u))
  aim=p[2]-Z*((.077-.01*u) if close else .061-.032*u)
  lens,shift=(62*(1+(cfg["lens"]-1)*(1-u)**3),.031*(1-u)) if close else (53,-.032)
 elif i==3:
  eye=V((1.14,by-1.69,1.55));aim=V((.46,by,1.422+.025*u));lens,shift=55,-.269
 else:
  # Separate linear dolly from gait timing, compensate subject scale optically.
  dolly=30-187*.041-135*u*speed
  gap=4.94-.12*u
  eye=V((.22,dolly-gap,1.26));aim=V((.46,by,.952+.13*u));lens,shift=46*(gap+by-dolly)/gap,-.084+.042*u-motion["pan"][t-480]/640
  if run_id:
   # Flat final pan, move the correction earlier, suppress end reversal.
   blend=(1-cos(pi*max(0,min(1,(t-577)/14))))/2
   shift=(1-blend)*shift+blend*(-.091+.022*(1-cos(pi*max(0,min(1,(t-578)/36))))/2)
  if abs(t-505)<17:lens*=1+.0204*(1+cos(pi*(t-505)/17))/2
  if t>598:aim.z-=.012*(1-cos(pi*(t-598)/17))/2
 dx,dy=offset[t]
 gain=params["cam"] if t<55 else params["pan"]
 roll=0
 if t<55:
  anchors=[(0,-2,-2,1,1.45),(4,-4,-2,1.02,1.8),(9,-11,-1,1.055,2.4),(16,10,3,.95,-5),(20,8,21,1.02,-6),(25,-13,13,.974,-6),(35,15,-27,.93,-4),(50,29,6,.987,-3),(54,14,16,1,-4)]
  tx,ty,zoom,roll=[interp(*[(a[0],a[k]) for a in anchors]) for k in [1,2,3,4]]
  lens*=zoom
  shift-=tx/640
  dy+=ty/gain if gain else 0
 shift-=gain*dx/640
 cam.data.shift_y=gain*dy/640
 cam.data.keyframe_insert('shift_y',frame=t+1)
 pose(cam,eye,(aim-eye).to_track_quat('-Z','Y')@Matrix.Rotation(-roll*pi/180,3,'Z').to_quaternion())
 for name,val in [('lens',lens),('shift_x',shift)]:
  setattr(cam.data,name,val);cam.data.keyframe_insert(name,frame=t+1)

s.frame_set(1)
r.filepath='//frames/v1_'
b.ops.wm.save_as_mainfile(filepath=str(root/'Metro.blend'),compress=True)
if 'proof' in sys.argv:
 for t in [0,9,16,25,50,54]:
  s.frame_set(t+1);r.filepath=str(root/f'probe{t}.png');b.ops.render.render(write_still=True)






