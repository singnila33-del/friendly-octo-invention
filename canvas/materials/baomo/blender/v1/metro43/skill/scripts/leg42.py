import bpy as b,json
from bpy_extras.object_utils import world_to_camera_view
s=b.context.scene
data={}
for t in range(611,616):
 s.frame_set(t+1)
 def foot(name):
  p=b.data.objects[name].matrix_world.translation
  v=world_to_camera_view(s,s.camera,p)
  return [round(v.x*640,2),round((1-v.y)*360,2),round(p.z,4)]
 left,right=foot('B8'),foot('B14')
 assert right[0]>left[0] and right[1]<left[1] and right[2]>left[2],(t,left,right)
 data[t]=[left,right]
print(data)
open('leg-proof.json','w').write(json.dumps(data,indent=2))
