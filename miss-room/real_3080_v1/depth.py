import bpy, os
sc=bpy.context.scene
bpy.ops.wm.open_mainfile(filepath=r"E:\claude 3d\miss-room\miss_room_previz_v2.blend")
sc=bpy.context.scene
m=bpy.data.materials.new("depthm"); m.use_nodes=True
N=m.node_tree.nodes; L=m.node_tree.links; N.clear()
cd=N.new("ShaderNodeCameraData"); mr=N.new("ShaderNodeMapRange"); mr.clamp=True
mr.inputs[1].default_value=0.6; mr.inputs[2].default_value=11.0; mr.inputs[3].default_value=1.0; mr.inputs[4].default_value=0.0
L.new(cd.outputs["View Z Depth"],mr.inputs[0])
pw=N.new("ShaderNodeMath"); pw.operation="POWER"; pw.inputs[1].default_value=2.6; L.new(mr.outputs[0],pw.inputs[0]); e=N.new("ShaderNodeEmission"); L.new(pw.outputs[0],e.inputs[0])
# gamma-ish: pass through
o=N.new("ShaderNodeOutputMaterial"); L.new(e.outputs[0],o.inputs[0])
for ob in bpy.data.objects:
    if ob.type=='MESH':
        ob.data.materials.clear(); ob.data.materials.append(m); ob.visible_shadow=True
for l in [o for o in bpy.data.objects if o.name.startswith("LBL_")]: l.hide_render=True
for o in bpy.data.objects:
    if o.name.startswith("ceil"): o.hide_render=False
sc.render.engine='BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples=16
sc.render.resolution_x,sc.render.resolution_y=1920,1080
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.display_settings.display_device='sRGB'
w=sc.world; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(0.05,0.05,0.05,1)
ST=bpy.data.collections["STAND"]; SI=bpy.data.collections["SIT"]
for name,col,oth,cam in [("WIDE_STAND",ST,SI,"CAM_WIDE"),("DESK_SIT",SI,ST,"CAM_DESK_SIT"),("HANDS_STAND",ST,SI,"CAM_HANDS")]:
    col.hide_render=False; oth.hide_render=True
    sc.camera=bpy.data.objects[cam]
    sc.render.filepath=rf"E:\claude 3d\miss-room\work\depth_{name}.png"
    bpy.ops.render.render(write_still=True)
print("DONE")

