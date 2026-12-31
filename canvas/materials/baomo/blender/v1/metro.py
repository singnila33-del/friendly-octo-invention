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
 for k in range(-9,10):
  a=k*.083
  stripe=box('Visor '+c,(.133*sin(a),.129*cos(a),-.014),(.012,.005,.057),'white')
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
 for i in range(5):box('Seat',(1.8+i*.108,y,.46),(.094,2.43,.073),'chalk',.015)
 box('Back',(2.27,y,.78),(.082,2.43,.57),'stone',.025)
 for k in [-1,1]:
  box('Support',(2,y+k,.22),(.4,.09,.44),'ink')
  box('Arm',(2,y+k,.71),(.56,.07,.06),'ink')
  box('Post',(1.78,y+k,.57),(.06,.07,.26),'ink')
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
for t in range(616):
 i=next(k for k in range(6) if t<cuts[k+1])
 u=(t-cuts[i])/(cuts[i+1]-cuts[i]-1)
 cam=cams[i]
 p=list(map(V,rise[min(t,47)]))
 if t<17:
  w=max(0,1-t/16)
  p[2].z-=.062*w
  p[3].z-=.075*w;p[9].z+=.043*w
  p[5]=p[5].lerp(V((-.748,-.038,.075)),w)
  p[4]=bend(p[3],p[5],V((.37,-1,-.055)),.311)
  p[7].z+=.126*w;p[13]=p[13].lerp(V((.332,-.154,.479)),w);p[14]=p[14].lerp(V((.521,-.12,.078)),w)
 if t>=48:
  a=interp((48,.18),(54,.26),(152,.51),(275,.38),(368,.18),(479,.09))
  h=p[0];p[1]=h+.48*V((0,sin(a),cos(a)))
  p[2]=p[1]+.205*V((0,sin(a+.13),cos(a+.13)))
  for j,k in [(3,-1),(9,1)]:
   p[j]=p[1]+X*k*.21
   p[j+1]=p[j]+V((k*.096,-.068,-.276));p[j+2]=p[j+1]+V((k*.072,.05,-.32))
 draw('R',p,interp((0,0),(54,0),(152,-.035),(200,.118),(220,.185),(250,.268),(275,.285),(368,.31),(450,.606),(479,.56)))
 run=t>=480
 dt=max(0,t-480) if run else max(0,min(96,t-55))+max(0,min(91,t-276))
 period=200/13 if run else 26
 speed=.12 if run else .041
 by=11.4 if i==0 else 30-187*.041-dt*speed if run else 30-dt*speed
 phase=(dt/period+(.86 if run else 0))%1
 wave=sin(2*pi*phase)
 h=V((.46+.026*wave,by,.884+(.052 if run else .013)*wave**2))
 sh=h+V((0,-.188 if run else -.045,.474 if run else .492))
 q=[h,sh,sh+V((0,-.043,.213))]
 for k in (-1,1):
  d=(phase+(.5 if k==1 else 0))%1
  v=sin(2*pi*d);w=cos(2*pi*d)
  A=sh+X*k*.227+Y*w*.049
  if i==0:
   A=sh+X*k*.225
   E=A+V((k*.044,0,-.309));H=E+V((0,-.035,-.31))
  elif run:
   a=.18+1.02*w
   E=A+.31*V((k*.235,sin(a),-cos(a)))
   H=E+.313*V((-k*.27,-cos(a),-sin(a)))
  else:
   E=A+V((k*.056,.088*w,-.30))
   H=E+V((k*.025,.085*w-.049,-.302))
   if k==-1 and i==1:
    lift=interp((55,0),(82,0),(98,.815),(115,1),(125,1),(150,.862),(151,.86))
    settle=interp((55,0),(125,0),(150,1),(151,1))
    H=H.lerp(sh+V((.024,-.234,.067)),lift)
    E=bend(A,H,V((-.69-.32*settle,.04,-1)),.317)
  hip=h+X*k*.1
  stance=.32 if run else .5
  f=(d-stance)/(1-stance)
  off=speed*period*(d-stance/2-(0 if f<0 else f*f*(3-2*f)))
  ankle=V((.46+(.076 if run else .1)*k,by+off,.078+(0 if f<0 else (.31-.155*sin(pi*f)**8 if run else .094)*sin(pi*f)**2)))
  if run and f>0:ankle.x-=k*.044*sin(pi*f)**4
  if i==0:ankle=V((.46+.12*k,by,.078))
  q.extend([A,E,H,hip,bend(hip,ankle,-Y,.442),ankle])
 if i==0:q=[point-X*.84 for point in q]
 draw('B',q,.1)
 if i==0:
  eye=V((-.71+.29*u,-2.04,interp((0,.29),(16,.38),(29,.59),(47,1.12),(54,1.16))))
  aim=V((-.04,0,interp((0,.32),(11,.38),(20,.45),(28,.79),(35,.99),(47,1.178),(54,1.205))))
  lens,shift=35-6*u,0
 elif i==1:
  eye=V((1.02,by-2.94+.24*u,1.49));aim=V((.46,by,1.31+.023*u));lens,shift=52,-.205+.013*wave
 elif i in [2,4]:
  close=i==4
  dist=.99+.245*u if close else interp((152,1.17),(200,.863),(220,.714),(250,.671),(275,.638))
  eye=V((.22,p[2].y+dist,1.46 if close else 1.215))
  aim=p[2]-Z*((.066-.009*u) if close else .122-.033*u)
  lens,shift=(62,.031*(1-u)) if close else (53,-.032)
 elif i==3:
  eye=V((1.14,by-1.69,1.55));aim=V((.46,by,1.422+.025*u));lens,shift=55,-.248
 else:
  eye=V((.22,by-5.67+.875*u,1.26));aim=V((.46,by,.95+.115*u));lens,shift=46,-.083-.055*u
 pose(cam,eye,(aim-eye).to_track_quat('-Z','Y'))
 for name,val in [('lens',lens),('shift_x',shift)]:
  setattr(cam.data,name,val);cam.data.keyframe_insert(name,frame=t+1)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(root/'Metro.blend'),compress=True)
if 'test' in sys.argv:
 r.resolution_percentage=100
 for t in [0,25,50,54,98,115,150,220,450,500,550,615]:
  s.frame_set(t+1);r.filepath=str(root/('%03d.png'%t))
  b.ops.render.render(write_still=True)



