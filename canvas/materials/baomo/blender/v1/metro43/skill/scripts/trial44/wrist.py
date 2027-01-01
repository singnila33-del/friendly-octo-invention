import bpy as b
from mathutils import Vector as V
s=b.context.scene
for t,w in [(17,.18),(18,.48),(19,.84),(20,1),(21,.5),(22,.2)]:
 s.frame_set(t+1)
 o=b.data.objects['Motion_R4']
 h=b.data.objects['Motion_R5']
 a=o.matrix_world@V((0,0,-.162))
 p=(o.matrix_world@V((0,0,.162))).lerp(h.location+V((.012,-.018,.019)),w)
 o.location=(a+p)/2
 o.rotation_quaternion=(p-a).to_track_quat('Z','Y')
 o.scale.z=((p-a).length+.003)/.324
 for k in ('location','rotation_quaternion','scale'):o.keyframe_insert(k,frame=t+1)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=b.path.abspath('//PalmFix.blend'),compress=True)
