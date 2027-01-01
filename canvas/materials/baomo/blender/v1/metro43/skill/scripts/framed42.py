import bpy as b,math
from mathutils import Vector as V,Matrix
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
s=b.context.scene
def obj(i):return b.data.objects['Motion_R'+str(i)]
for t in range(21,32):
 s.frame_set(t+1)
 # Shift the knee pole only, keep ankle and hip anchors.
 w=math.sin(math.pi*(t-21)/10)**2
 for j,side in [(6,1),(12,-1)]:
  a,d=obj(j),obj(j+1)
  hip=a.matrix_world@V((0,0,-.2225))
  ankle=d.matrix_world@V((0,0,.2225))
  knee=(a.matrix_world@V((0,0,.2225))+d.matrix_world@V((0,0,-.2225)))*.5
  knee+=Matrix.Rotation(-.31,3,'Z')@V((side*w*.047,0,0))
  if not 21<t<31:continue
  for o,p,q in [(a,hip,knee),(d,knee,ankle)]:
   o.location=(p+q)/2
   o.rotation_quaternion=(q-p).to_track_quat('Z','Y')
   o.scale.z=((p-q).length+.002)/.445
   for key in ['rotation_quaternion','location','scale']:o.keyframe_insert(key,frame=t+1)
for t in range(550,616):
 s.frame_set(t+1)
 cam=s.camera
 y=max((1-world_to_camera_view(s,cam,o.matrix_world@v.co).y)*360 for o in [b.data.objects[n] for n in ['B8','B14']] for v in o.data.vertices)
 print('bottom',t,round(y,1))
 k=min(1,(t-550)/19)
 cam.data.lens*=1-.052*k
 cam.data.keyframe_insert("lens",frame=t+1)
 cam.data.shift_y-=k*7.5/640
 cam.data.keyframe_insert('shift_y',frame=t+1)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(Path(b.data.filepath).with_name('Framed.blend')),compress=True)

