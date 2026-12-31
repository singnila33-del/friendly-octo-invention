"""Convert baked rigid segments to editable armature channels, preserving world transforms."""
import bpy as b
from mathutils import Vector as V
sc=b.context.scene
sc.frame_set(1)
if not b.data.objects.get('Rig_R'):
 for c in 'RB':
  names=['body'+c,'hips'+c,'head'+c]+[c+str(i) for i in range(3,15)]
  objs=[b.data.objects[n] for n in names]
  saved={n:b.data.objects[n].matrix_world.copy() for n in names}
  data=b.data.armatures.new('Skeleton_'+c)
  rig=b.data.objects.new('Rig_'+c,data)
  sc.collection.objects.link(rig)
  b.context.view_layer.objects.active=rig
  rig.select_set(True)
  b.ops.object.mode_set(mode='EDIT')
  for obj in objs:
   bone=data.edit_bones.new(obj.name)
   bone.head=(0,0,0);bone.tail=(0,max(.08,obj.dimensions.z),0)
  b.ops.object.mode_set(mode='POSE')
  for obj in objs:
   bone=rig.pose.bones[obj.name]
   # The rigid pieces use +Z as their long axis. World copy preserves the original +Z.
   src=b.data.objects.new('Motion_'+obj.name,None)
   sc.collection.objects.link(src);src.empty_display_size=.025
   src.animation_data_create()
   src.animation_data.action=obj.animation_data.action
   src.animation_data.action_slot=obj.animation_data.action_slot
   src.rotation_mode='QUATERNION'
   obj.animation_data_clear()
   for target,source,sub in [(bone,src,''),(obj,rig,obj.name)]:
    con=target.constraints.new('COPY_TRANSFORMS');con.target=source
    if sub:con.subtarget=sub
    con.target_space='WORLD';con.owner_space='WORLD'
  b.ops.object.mode_set(mode='OBJECT')
  rig.select_set(False)
  sc.frame_set(1)
  for obj in objs:
   assert max(abs(a-bb) for row,ref in zip(obj.matrix_world,saved[obj.name]) for a,bb in zip(row,ref))<.0001,obj.name
 b.ops.wm.save_as_mainfile(filepath=b.data.filepath,compress=True)
print('rigs ready')
