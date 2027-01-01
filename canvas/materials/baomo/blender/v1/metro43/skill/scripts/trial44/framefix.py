import bpy as b
s=b.context.scene
for t,dy in enumerate([1,3,6,9,6,3,1],17):
 s.frame_set(t+1)
 c=s.camera.data
 c.shift_y-=dy/640
 c.keyframe_insert('shift_y',frame=t+1)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=b.path.abspath('//FramingFix.blend'),compress=True)
