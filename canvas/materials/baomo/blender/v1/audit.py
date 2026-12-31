import bpy as b
s=b.context.scene
assert s.render.fps==24 and s.frame_end==616
assert s.render.engine=='BLENDER_EEVEE'
marks=sorted(s.timeline_markers,key=lambda m:m.frame)
assert [m.frame for m in marks]==[1,56,153,277,369,481]
floor=10
for f in range(1,617):
 s.frame_set(f)
 assert s.camera==[m.camera for m in marks if m.frame<=f][-1]
 for c in 'RB':
  for k in [8,14]:
   o=b.data.objects[c+str(k)]
   floor=min(floor,o.location.z-.06)
  assert b.data.objects['head'+c].active_material.name==c
print('Audit 616 OK, lowest foot base m',floor)
assert floor>-.001
# Additional checks for source-frame windows requested by Muse.
import math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
def loc(n):return b.data.objects[n].matrix_world.translation.copy()
def screen(n):
 o=b.data.objects[n]
 return [world_to_camera_view(s,s.camera,o.matrix_world@Vector(v)) for v in o.bound_box]
pitches=[]; slips=[]; contacts={}; xs=[]; distances=[]; frames=[]
for t in range(616):
 s.frame_set(t+1)
 if 55<=t<=151:
  xs.append(world_to_camera_view(s,s.camera,loc('headB')).x)
  if t in (98,115,125,151): distances.append((t,round((loc('B5')-loc('headB')).length,3)))
 if 152<=t<=275:
  forward=b.data.objects['headR'].matrix_world.to_quaternion()@Vector((0,1,0))
  pitches.append(math.degrees(math.asin(forward.z)))
 if 276<=t<=367 or t>=480:
  for n in ['B8','B14']:
   p=loc(n)
   if n in contacts:
    f,old=contacts[n]
    if t==f+1 and max(p.z,old.z)<.0601:slips.append((p-old).length)
   contacts[n]=(t,p)
 if t in (368,479):
  head=screen('headR')
  frames.append((t,round(max(v.y for v in head),3),round(max(v.x for v in head)-min(v.x for v in head),3)))
print('02 head X',min(xs),max(xs),'hand-head centres',distances)
print('03 forward elevation degrees',pitches[0],pitches[-1], 'reversals',sum(a>b+.001 for a,b in zip(pitches,pitches[1:])))
print('04/06 planted foot steps',len(slips),'max m',max(slips))
print('05 top, width',frames)
fixed=[]; angles=[]
for t in range(616):
 s.frame_set(t+1)
 if t<=54:fixed.append([loc(n) for n in ['headB','B5','B8','B11','B14']])
 if t==150:
  x,y=[world_to_camera_view(s,s.camera,loc(n)) for n in ['B4','B5']]
  print('forearm angle',math.degrees(math.atan2(abs(x.y-y.y)*360,abs(x.x-y.x)*640)))
 if t in [500,550]:
  d=loc('B8')-loc('B14')
  print(t,'ankle difference',d)
print('stationary',max((a-b).length for row in fixed for a,b in zip(row,fixed[0])))
