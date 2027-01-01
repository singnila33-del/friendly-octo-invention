import bpy as b,json
from mathutils import Vector
out={}
for t in range(22,31):
 b.context.scene.frame_set(t+1)
 def joint(i):return b.data.objects['Motion_R'+str(i)].matrix_world@Vector((0,0,.2225))
 out[t]=dict(knee_distance_m=(joint(6)-joint(12)).length)
open('knee-space.json','w').write(json.dumps(out,indent=2))
