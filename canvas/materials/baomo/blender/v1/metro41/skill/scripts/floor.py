import bpy as b
from mathutils import Vector
s=b.context.scene
for t in range(55):
 s.frame_set(t+1)
 below={}
 for n in ['headR','bodyR','hipsR']+['R'+str(i) for i in range(3,15)]:
  o=b.data.objects[n].evaluated_get(b.context.evaluated_depsgraph_get());height=min((o.matrix_world@v.co).z for v in o.data.vertices)
  if height<-.002:below[n]=round(height,3)
 if below:print(t,below)
 if below:raise ValueError((t,below))
