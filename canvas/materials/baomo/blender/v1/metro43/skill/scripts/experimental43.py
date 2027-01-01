import bpy as b,math,numpy as np
from mathutils import Matrix,Vector as V
from pathlib import Path
if '--trial43' not in __import__('sys').argv: raise RuntimeError('Only on a trial copy with -- --trial43')
s=b.context.scene
def key(o,*attrs):
 for attr in attrs:o.keyframe_insert(attr,frame=t+1)
def link(o,p,q):
 o.location=(p+q)*.5
 o.rotation_quaternion=(q-p).to_track_quat('Z','Y')
 o.scale.z=((p-q).length+.002)/.445
 key(o,'rotation_quaternion','location','scale')
for t in range(22,31):
 s.frame_set(t+1)
 w=(1+math.cos(math.pi*(t-25)/(4 if t<25 else 6)))*.5
 for j,side in [(6,1),(12,-1)]:
  a,d=[b.data.objects['Motion_R'+str(i)] for i in [j,j+1]]
  hip=a.matrix_world@V((0,0,-.2225))
  ankle=d.matrix_world@V((0,0,.2225))
  knee=(a.matrix_world@V((0,0,.2225))+d.matrix_world@V((0,0,-.2225)))*.5
  delta=Matrix.Rotation(-.31,3,'Z')@V((side*w,0,0))
  knee+=delta*.067
  hip+=delta*.035
  link(a,hip,knee);link(d,knee,ankle)
for t in range(22,36):
 s.frame_set(t+1)
 a,d,hand=[b.data.objects['Motion_R'+str(i)] for i in (3,4,5)]
 shoulder=a.matrix_world@V((0,0,-.16))
 old=a.matrix_world@V((0,0,.16))
 wrist=hand.location.copy()
 dx=[-.04,-.039,-.016,.024,.093,.14,.154,.142,.115,.092,.068,.04,.02,.008][t-22]
 dz=[.03,.079,.106,.158,.218,.24,.222,.188,.144,.11,.075,.045,.02,.008][t-22]
 wrist+=Matrix.Rotation(-.31,3,'Z')@V((dx,.032*dz/.24,dz))
 axis=(wrist-shoulder).normalized()
 pole=old-shoulder
 pole=(pole-axis*pole.dot(axis)).normalized()
 elbow=(shoulder+wrist)/2+pole*math.sqrt(max(.0001,.321**2-(shoulder-wrist).length_squared/4))
 for o,p,q,L in [(a,shoulder,elbow,.32),(d,elbow,wrist,.324)]:
  link(o,p,q);o.scale.z=((p-q).length+.003)/L;key(o,'scale')
 hand.location=wrist;hand.rotation_quaternion=(wrist-elbow).to_track_quat('Z','Y')
 key(hand,'location','rotation_quaternion')
for t in range(368,377):
 s.frame_set(t+1);c=s.camera.data
 c.lens*=1+.0026*(1+math.cos(math.pi*(t-368)/9))*.5
 key(c,'lens')
samples=[]
for t in range(480,616):
 s.frame_set(t+1);c=s.camera.data
 samples.append([c.lens,c.shift_x,c.shift_y])
arr=np.array(samples)
for t in range(480,616):
 s.frame_set(t+1);c=s.camera.data;i=t-480
 weights=np.exp(-.5*((np.arange(136)-i)/5.5)**2)
 z=np.average(arr,axis=0,weights=weights)
 c.shift_x=float(z[1]);c.shift_y=float(z[2])
 c.lens=float(z[0])
 key(c,'lens','shift_x','shift_y')
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'Trial43.blend'),compress=True)

