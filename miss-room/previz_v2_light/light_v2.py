# Lighting pass on the confirmed previz_v2 layout: moonlight constant, desk lamp ON/OFF only toggles the warm lamp.
import bpy, os, time
OUT = r"E:\claude 3d\miss-room"; PRE = os.path.join(OUT, "previz_v2_light"); os.makedirs(PRE, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "miss_room_previz_v2.blend"))
sc = bpy.context.scene
MOON = (0.62, 0.74, 1.0)          # same in lamp-on and lamp-off frames
LAMP = (1.0, 0.62, 0.30)
# materials from object colors
cache = {}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    c = tuple(round(x, 3) for x in o.color[:3])
    if o.name == "win_daylight":
        key = ("glass",)
        if key not in cache:
            m = bpy.data.materials.new("glass"); m.use_nodes = True
            n = m.node_tree.nodes; n.clear()
            e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*MOON, 1); e.inputs[1].default_value = 3.0
            out = n.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0], out.inputs[0]); cache[key] = m
        m = cache[key]
    else:
        if c not in cache:
            m = bpy.data.materials.new(f"m{len(cache)}"); m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]; v = max(c[0], 0.005)
            b.inputs["Base Color"].default_value = (v, v, v, 1); b.inputs["Roughness"].default_value = 0.8
            cache[c] = m
        m = cache[c]
    o.data.materials.clear(); o.data.materials.append(m)
# world: very dim neutral, identical in all frames
w = sc.world; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.004, 0.0045, 0.006, 1); bg.inputs[1].default_value = 1.0
# lights
moon = bpy.data.objects["WINDOW_SUN"]; moon.data.type = 'AREA'; moon.data.color = MOON
moon.data.energy = 150; moon.data.size = 1.2; moon.data.size_y = 1.58
bpy.data.objects["win_daylight"].visible_shadow = False
moon.location = (-2.2, 1.4, 1.9); moon.rotation_euler = (0, 1.5708 * -1, 0)   # faces +X into the room
lamp = bpy.data.objects["LAMP_WARM"]; lamp.data.color = LAMP; lamp.data.shadow_soft_size = 0.05
# lamp position = under the shade
shade = bpy.data.objects["lamp_shade"]; lamp.location = (shade.location.x, shade.location.y, shade.location.z - 0.06)
sc.render.engine = 'BLENDER_EEVEE_NEXT'
ev = sc.eevee; ev.use_raytracing = True; ev.taa_render_samples = 128
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = 'Filmic' if 'Filmic' in [x.identifier for x in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'AgX'
for l in [o for o in bpy.data.objects if o.name.startswith("LBL_")]: l.hide_render = True
for o in bpy.data.objects:
    if o.name.startswith("ceil"): o.hide_render = False
STAND = bpy.data.collections["STAND"]; SIT = bpy.data.collections["SIT"]
jobs = [("STAND", STAND, SIT, ["CAM_WIDE", "CAM_DESK_STAND", "CAM_HANDS"]), ("SIT", SIT, STAND, ["CAM_WIDE", "CAM_DESK_SIT"])]
times = {}
for pose, on, off, cams in jobs:
    on.hide_render = False; off.hide_render = True
    for lamp_on in (True, False):
        lamp.data.energy = 120 if lamp_on else 0
        for cn in cams:
            sc.camera = bpy.data.objects[cn]
            name = f"{cn.replace('CAM_','')}_{pose}_lamp{'ON' if lamp_on else 'OFF'}".replace("DESK_STAND_STAND", "DESK_STAND").replace("DESK_SIT_SIT", "DESK_SIT")
            sc.render.filepath = os.path.join(PRE, name + ".png")
            t = time.time(); bpy.ops.render.render(write_still=True); times[name] = round(time.time() - t, 1)
print("RENDER_TIMES", times)
