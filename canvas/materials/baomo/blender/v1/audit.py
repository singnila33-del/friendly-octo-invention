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
