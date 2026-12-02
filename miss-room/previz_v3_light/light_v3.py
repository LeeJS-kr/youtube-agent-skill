# Lighting v3 on the locked previz_v2 layout: WARM amber moonlight (constant, lamp ON/OFF only toggles the lamp),
# neutral-warm world, and the endless aisle fades to black with distance (albedo falloff along world Y).
import bpy, os, time
OUT = r"E:\claude 3d\miss-room"; PRE = os.path.join(OUT, "previz_v3_light"); os.makedirs(PRE, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "miss_room_previz_v2.blend"))
sc = bpy.context.scene
MOON = (1.0, 0.84, 0.62)          # warm pale amber, same in lamp-on and lamp-off frames
LAMP = (1.0, 0.62, 0.30)
FADE_NEAR, FADE_FAR = 1.5, 11.0   # world Y: fully lit until NEAR, pure black at FAR
cache = {}
def fade_material(name, v):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.8
    g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(g.outputs["Position"], sp.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.clamp = True; mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs[1].default_value = FADE_NEAR; mr.inputs[2].default_value = FADE_FAR
    mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.0
    Lk.new(sp.outputs["Y"], mr.inputs[0])
    mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; Lk.new(mr.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = v
    comb = N.new("ShaderNodeCombineColor")
    for i in range(3): Lk.new(mul.outputs[0], comb.inputs[i])
    Lk.new(comb.outputs[0], b.inputs["Base Color"])
    return m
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
            cache[c] = fade_material(f"m{len(cache)}", max(c[0], 0.005))
        m = cache[c]
    o.data.materials.clear(); o.data.materials.append(m)
# world: very dim neutral-warm, identical in all frames
w = sc.world; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.006, 0.0055, 0.0045, 1); bg.inputs[1].default_value = 0.6
# lights
moon = bpy.data.objects["WINDOW_SUN"]; moon.data.type = 'AREA'; moon.data.color = MOON
moon.data.energy = 150; moon.data.size = 1.2; moon.data.size_y = 1.58
bpy.data.objects["win_daylight"].visible_shadow = False
moon.location = (-2.2, 1.4, 1.9); moon.rotation_euler = (0, 1.5708 * -1, 0)   # faces +X into the room
lamp = bpy.data.objects["LAMP_WARM"]; lamp.data.color = LAMP; lamp.data.shadow_soft_size = 0.05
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
