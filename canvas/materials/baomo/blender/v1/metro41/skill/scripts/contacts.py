import bpy as b,csv,math,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
root=Path(b.data.filepath).parent
sc=b.context.scene
poses=dict(json.loads(l) for l in (root/'joints.jsonl').read_text().splitlines())
def base(n):
 obj=b.data.objects[n].evaluated_get(b.context.evaluated_depsgraph_get())
 return min((obj.matrix_world@p.co).z for p in obj.data.vertices)
def project(p):
 v=world_to_camera_view(sc,sc.camera,p)
 return (v.x*640,(1-v.y)*360)
def point(n,d=0):
 return b.data.objects[n].matrix_world@Vector((0,0,d))
projected={}
maxerr=0;slip=0;low=1
with (root/'contact.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['t','wrist_base','body_base','foot1','foot2','coco_error_min_pairing_px','observed_landmarks','rig_max_error','foot_slip_m'])
 for t in range(616):
  sc.frame_set(t+1)
  for c in 'RB':
   for bone in b.data.objects['Rig_'+c].pose.bones:
    x=b.data.objects[bone.name].matrix_world;y=b.data.objects['Motion_'+bone.name].matrix_world
    maxerr=max(maxerr,max(abs(a-d) for row,ref in zip(x,y) for a,d in zip(row,ref)))
  c='B' if 55<=t<152 or 276<=t<368 or t>=480 else 'R'
  feet=[point(c+k) for k in ('8','14')]
  step=0
  if t>=481:
   for a,d in zip(feet,last):
    if max(a.z,d.z)<.0601:step=max(step,(a-d).length)
   slip=max(slip,step)
  last=feet
  vals=[base(n) for n in [c+'5','body'+c,c+'8',c+'14']]
  if t==0:anchor=point('R5')
  if t<=9:
   assert (point('R5')-anchor).length<.001 and abs(vals[0]-.002)<.001 and min(vals)>-.002,(t,vals)
  if t in (480,496,592,550):
   assert abs(feet[0].z-feet[1].z)>.23,(t,feet)
   arms=[point('B5'),point('B11')]
   assert max(v.z for v in arms)>point('bodyB').z,(t,arms)
  if t==500:assert abs(feet[0].z-feet[1].z)<.04
  if t==0:print('0 contact bases',vals);assert max(map(abs,vals))<.005
  if t>=480:low=min(low,*vals[2:])
  pred=[project(point(c+str(j+k),z)) for k,z in [(0,-.16),(0,.16),(2,0),(3,-.2225),(3,.2225),(5,0)] for j in [3,9]]
  projected[t]=pred
  hits=[(i,p) for i,p in enumerate(poses[t][5:]) if p and p[2]>=.6]
  err=min(sum(math.dist(pred[i^flip],p[:2]) for i,p in hits) for flip in [0,1])/len(hits) if len(hits)>=4 else ''
  w.writerow([t,*vals,err,len(hits),maxerr,step])
print('rig max delta',maxerr,'slip',slip,'foot low',low)
assert maxerr<.0001 and slip<.002 and low>-.003

(root/'projected.json').write_text(json.dumps(projected))
