"""Blender V1 diagnostic. Measure contact footprint, not load or pose approval."""
import bpy as b,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=b.context.scene
def mesh(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get())
 v=[e.matrix_world@p.co for p in e.data.vertices]
 return BVHTree.FromPolygons(v,[list(f.vertices) for f in e.data.polygons]),v
s.frame_set(1)
ground=[(o.name,mesh(o)[0]) for o in s.objects if o.name.split('.')[0] in ('Deck','Grip','Stud','Edge')]
rows=[]
for t in range(21):
 s.frame_set(t+1)
 palm,v=mesh(b.data.objects['R5'])
 arm,_=mesh(b.data.objects['R4'])
 hits={};gaps=[]
 for i in range(17):
  for j in range(17):
   x,y=[min(a[k] for a in v)+(u+.5)/17*(max(a[k] for a in v)-min(a[k] for a in v)) for k,u in enumerate((i,j))]
   p=palm.ray_cast(Vector((x,y,-.1)),Vector((0,0,1)))[0]
   if p is None:continue
   z,n=max((h.z,n) for n,g in ground if (h:=g.ray_cast(Vector((x,y,.25)),Vector((0,0,-1)))[0]) is not None)
   gaps.append(p.z-z)
   if abs(gaps[-1])<=.001:hits[n]=hits.get(n,0)+1
 rows.append(dict(frame=t,samples=len(gaps),surface=hits,ratio=round(sum(hits.values())/len(gaps),4),min_mm=round(min(gaps)*1000,3),mesh_overlap=bool(palm.overlap(arm))))
print(rows[0], 'disjoint frames',[r['frame'] for r in rows if not r['mesh_overlap']])
open('support-report.json','w').write(json.dumps(rows,indent=2))
