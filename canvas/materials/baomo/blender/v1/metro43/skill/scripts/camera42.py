import bpy as b
from pathlib import Path
s=b.context.scene
for knots in [[(18,0,0),(21,-25,8),(23,-40,-5),(25,-48,-23),(26,-41,-29),(28,-19,-26),(30,-2,-17),(32,4,-7),(35,0,0)],[(554,0,0),(570,5,0),(588,11,0),(600,18,0),(610,24,0),(615,25,0)]]:
 for t in range(knots[0][0],knots[-1][0]+1):
  s.frame_set(t+1)
  a=s.camera.data
  for (lo,x,y),(hi,X,Y) in zip(knots,knots[1:]):
   if lo<=t<=hi:
    k=(t-lo)/(hi-lo)
    a.shift_x-=(x+(X-x)*k)/640
    a.shift_y+=(y+(Y-y)*k)/640
    for attr in ['shift_x','shift_y']:a.keyframe_insert(attr,frame=t+1)
    break
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(Path(b.data.filepath).with_name('Adjusted.blend')),compress=True)
