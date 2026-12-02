# v2 previz: small room, window on BACK wall, desk under window, U-shaped shelving, STAND/SIT poses.
# blender.exe -b -P build_previz_v2.py   (Workbench, Z up, camera side = -Y)
import bpy, math, time, os, random
from mathutils import Vector
OUT = r"E:\claude 3d\miss-room"; PRE = os.path.join(OUT, "previz_v2"); os.makedirs(PRE, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def newcol(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
ROOM = newcol("ROOM"); STAND = newcol("STAND"); SIT = newcol("SIT"); CUR = [ROOM]
def reg(o, c): CUR[0].objects.link(o); o.color = (c, c, c, 1); return o
def _un(o):
    for k in list(o.users_collection): k.objects.unlink(o)
def box(name, loc, size, c=0.5):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object
    o.name = name; o.scale = size; _un(o); return reg(o, c)
def cyl(name, loc, r, h, c=0.5):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=24); o = bpy.context.active_object
    o.name = name; _un(o); return reg(o, c)
def sph(name, loc, r, c=0.5, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12); o = bpy.context.active_object
    o.name = name; o.scale = s; _un(o); return reg(o, c)
def capsule(name, a, b, r, c=0.6):
    a, b = Vector(a), Vector(b); d = b - a
    cy = cyl(name, (a + b) / 2, r, d.length, c); cy.rotation_mode = 'QUATERNION'
    cy.rotation_quaternion = d.to_track_quat('Z', 'Y'); sph(name + "_a", a, r, c); sph(name + "_b", b, r, c)

# ---- room X -2.1..2.1, Y -1..3, H 3.0 (front wall omitted) ----
X0, X1, Y0, Y1, H = -2.1, 2.1, -1.0, 3.0, 3.0
CY = (Y0 + Y1) / 2; LW = Y1 - Y0
box("floor", (0, CY, -0.05), (4.2, LW, 0.1), 0.10)
ceil = box("ceiling", (0, CY, H + 0.05), (4.4, LW + 0.1, 0.1), 0.14)
box("wall_left", (X0 - 0.05, CY, H / 2), (0.1, LW + 0.1, H), 0.15)
box("wall_right", (X1 + 0.05, CY, H / 2), (0.1, LW + 0.1, H), 0.15)
# back wall (y=3) with window x -0.6..0.6, z 0.9..2.7
ww, sill, top = 1.2, 0.9, 2.7; zc = (sill + top) / 2
box("wall_back_l", (X0 / 2 - 0.3 - 0.05, Y1 + 0.05, H / 2), (X1 - 0.6 + 0.1, 0.1, H), 0.16)
box("wall_back_r", (X1 / 2 + 0.3 + 0.05, Y1 + 0.05, H / 2), (X1 - 0.6 + 0.1, 0.1, H), 0.16)
box("wall_back_below", (0, Y1 + 0.05, sill / 2), (ww, 0.1, sill), 0.16)
box("wall_back_above", (0, Y1 + 0.05, (top + H) / 2), (ww, 0.1, H - top), 0.16)
fc = 0.55
box("win_frame_l", (-0.6, Y1, zc), (0.06, 0.12, top - sill), fc)
box("win_frame_r", (0.6, Y1, zc), (0.06, 0.12, top - sill), fc)
box("win_frame_t", (0, Y1, top), (ww + 0.06, 0.12, 0.06), fc)
box("win_frame_b", (0, Y1 - 0.02, sill), (ww + 0.1, 0.16, 0.05), fc)
box("win_mullion", (0, Y1, zc), (0.04, 0.08, top - sill), fc)
box("win_daylight", (0, Y1 + 0.3, zc), (ww, 0.02, top - sill), 0.95)

# ---- desk center (0,2.2), 1.5 x 0.75, top 0.76 ----
DX, DY, DZ = 0, 2.2, 0.76
box("desk_top", (DX, DY, DZ - 0.02), (1.5, 0.75, 0.04), 0.42)
for i, (x, y) in enumerate([(-0.7, -0.33), (0.7, -0.33), (-0.7, 0.33), (0.7, 0.33)]):
    box(f"desk_leg{i}", (DX + x, DY + y, (DZ - 0.04) / 2), (0.05, 0.05, DZ - 0.04), 0.38)
box("desk_apron_front", (DX, DY - 0.36, DZ - 0.1), (1.4, 0.02, 0.12), 0.38)
LX, LY = -0.55, 2.4                                  # lamp, LEFT corner
cyl("lamp_base", (LX, LY, DZ + 0.015), 0.08, 0.03, 0.2); cyl("lamp_stem", (LX, LY, DZ + 0.15), 0.012, 0.28, 0.2)
s_ = box("lamp_shade", (LX + 0.03, LY, DZ + 0.31), (0.34, 0.12, 0.07), 0.25); s_.rotation_euler = (0, math.radians(-12), 0)
bx, by = 0.45, 2.3                                   # case box, RIGHT side
box("case_box", (bx, by, DZ + 0.14), (0.4, 0.3, 0.28), 0.62)
l_ = box("case_lid", (bx + 0.02, by, DZ + 0.35), (0.42, 0.32, 0.06), 0.72); l_.rotation_euler = (0, math.radians(-4), 0)
box("folder", (0.0, 2.1, DZ + 0.006), (0.3, 0.23, 0.012), 0.8)
box("ribbon_strip", (-0.25, 2.1, DZ + 0.004), (0.04, 0.3, 0.008), 0.9)     # ribbon area
cyl("ribbon_spool", (-0.25, 2.3, DZ + 0.015), 0.035, 0.03, 0.55)
box("stamp_base", (0.2, 2.05, DZ + 0.02), (0.08, 0.05, 0.04), 0.3); cyl("stamp_handle", (0.2, 2.05, DZ + 0.06), 0.02, 0.05, 0.3)  # stamp

# ---- U-shaped shelving (open toward camera) ----
def shelf_unit(name, cx, cy, along, length=1.0, depth=0.45, h=2.4, n=5, seed=0):
    rnd = random.Random(seed); sx, sy = (depth, length) if along == 'y' else (length, depth)
    for i in range(n):
        z = 0.06 + i * (h - 0.06) / (n - 1) if i < n - 1 else h
        box(f"{name}_board{i}", (cx, cy, z), (sx, sy, 0.03), 0.38)
    for ix in (-1, 1):
        for iy in (-1, 1):
            box(f"{name}_post", (cx + ix * (sx / 2 - 0.02), cy + iy * (sy / 2 - 0.02), h / 2), (0.04, 0.04, h), 0.34)
    gap = (h - 0.06) / (n - 1)
    for i in range(n - 1):
        zb = 0.06 + i * gap + 0.015; t = -length / 2 + 0.06
        while t < length / 2 - 0.1:
            w = rnd.uniform(0.08, 0.2); bh = rnd.uniform(0.18, gap - 0.08); d = rnd.uniform(0.28, depth - 0.07)
            if t + w > length / 2 - 0.05: break
            if rnd.random() < 0.88:
                u = t + w / 2
                if along == 'y': box(f"{name}_b", (cx, cy + u, zb + bh / 2), (d, w, bh), rnd.uniform(0.5, 0.72))
                else:            box(f"{name}_b", (cx + u, cy, zb + bh / 2), (w, d, bh), rnd.uniform(0.5, 0.72))
            t += w + 0.02
SD = 0.45
for k, (y, L) in enumerate([(0.0, 1.0), (1.0, 1.0), (2.025, 1.05)]):   # left & right runs y -0.5..2.55
    shelf_unit(f"shL{k}", X0 + SD / 2, y, 'y', L, seed=k); shelf_unit(f"shR{k}", X1 - SD / 2, y, 'y', L, seed=10 + k)
shelf_unit("shBL", -1.45, Y1 - SD / 2, 'x', 1.3, seed=21)              # back wall, both sides of window
shelf_unit("shBR", 1.45, Y1 - SD / 2, 'x', 1.3, seed=22)

# ---- Miss (STAND / SIT), same bust ----
mx, my = 0.0, 2.68; mc = 0.82
def torso(dz, y):
    capsule("torso", (mx, y, 0.98 + dz), (mx, y, 1.38 + dz), 0.15, mc)
    sph("bust_L", (mx - 0.07, y - 0.105, 1.25 + dz), 0.072, mc, (1, 0.8, 0.95))
    sph("bust_R", (mx + 0.07, y - 0.105, 1.25 + dz), 0.072, mc, (1, 0.8, 0.95))
    capsule("hips", (mx - 0.07, y, 0.95 + dz), (mx + 0.07, y, 0.95 + dz), 0.12, mc)
    capsule("neck", (mx, y, 1.44 + dz), (mx, y, 1.51 + dz), 0.04, mc)
    sph("head", (mx, y, 1.585 + dz), 0.09, mc, (0.9, 1, 1.18))
def chair(x, y):
    box("chair_seat", (x, y, 0.46), (0.45, 0.45, 0.06), 0.3); box("chair_back", (x, y + 0.22, 0.8), (0.45, 0.05, 0.6), 0.3)
    cyl("chair_post", (x, y, 0.22), 0.03, 0.4, 0.3); box("chair_base", (x, y, 0.03), (0.5, 0.5, 0.04), 0.3)
CUR[0] = STAND; torso(0, my)
for s in (-1, 1): capsule("leg", (mx + s * 0.09, my, 0.05), (mx + s * 0.09, my, 0.88), 0.065, mc)
capsule("arm_L", (mx - 0.20, my, 1.40), (mx - 0.24, my - 0.12, 1.05), 0.04, mc)
capsule("arm_R", (mx + 0.20, my, 1.40), (mx + 0.25, my - 0.20, 1.02), 0.04, mc)
chair(0.5, 2.5)
CUR[0] = SIT; sy_ = 2.7; dz = -0.37; chair(mx, sy_); torso(dz, sy_)
for s in (-1, 1):
    capsule("thigh", (mx + s * 0.09, sy_, 0.56), (mx + s * 0.09, sy_ - 0.42, 0.56), 0.065, mc)
    capsule("shin", (mx + s * 0.09, sy_ - 0.42, 0.56), (mx + s * 0.09, sy_ - 0.42, 0.06), 0.055, mc)
capsule("arm_L", (mx - 0.20, sy_, 1.03), (mx - 0.14, sy_ - 0.42, 0.80), 0.04, mc)
capsule("arm_R", (mx + 0.20, sy_, 1.03), (mx + 0.14, sy_ - 0.42, 0.80), 0.04, mc)

# ---- labels (top view only) ----
CUR[0] = ROOM
def label(txt, loc, size=0.2):
    bpy.ops.object.text_add(location=loc); o = bpy.context.active_object
    o.data.body = txt; o.data.size = size; o.data.align_x = 'CENTER'; o.name = "LBL_" + txt
    _un(o); reg(o, 1.0); o.hide_render = True; return o
labels = [label("DESK", (0, 1.75, 0.9), 0.2), label("WINDOW (back)", (0, 2.85, 3.1), 0.2),
          label("MISS", (0.55, 3.0 - 0.1, 1.8), 0.0001), label("SHELVES (U)", (-1.4, 0.6, 2.5), 0.2),
          label("SHELVES (U)", (1.4, 0.6, 2.5), 0.2), label("AISLE / OPEN", (0, 0.4, 0.1), 0.25),
          label("CAMERA SIDE (-Y)", (0, -0.8, 0.1), 0.22)]

# ---- lights / cameras ----
def light(name, typ, loc, energy, color, rot=(0, 0, 0), size=None):
    ld = bpy.data.lights.new(name, typ); ld.energy = energy; ld.color = color
    if size and typ == 'AREA': ld.size = size
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot; ROOM.objects.link(o)
light("LAMP_WARM", 'POINT', (LX + 0.1, LY, DZ + 0.27), 60, (1.0, 0.7, 0.4))
light("WINDOW_SUN", 'AREA', (0, Y1 - 0.2, 2.0), 800, (0.75, 0.85, 1.0), (math.radians(90), 0, 0), 1.2)
def cam(name, loc, target, lens, ortho=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    o = bpy.data.objects.new(name, cd); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); ROOM.objects.link(o); return o
C = {"WIDE": cam("CAM_WIDE", (0, -3.8, 1.5), (0, 2.0, 1.35), 28),
     "DESK_STAND": cam("CAM_DESK_STAND", (0, -0.15, 1.35), (0, 2.4, 1.2), 50),
     "DESK_SIT": cam("CAM_DESK_SIT", (0, 0.35, 1.2), (0, 2.4, 1.0), 50),
     "HANDS": cam("CAM_HANDS", (0.05, 1.0, 1.5), (0.05, 2.2, 0.8), 40),
     "TOP": cam("TOP", (0, 1.0, 12), (0, 1.0, 0), 50, ortho=8.0)}
C["TOP"].rotation_euler = (0, 0, 0)

sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.image_settings.file_format = 'PNG'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True
sh.show_object_outline = True; sc.display.render_aa = '8'
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.02, 0.02, 0.025)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "miss_room_previz_v2.blend"))
jobs = [("STAND", STAND, SIT, ["WIDE", "DESK_STAND", "HANDS", "TOP"]), ("SIT", SIT, STAND, ["WIDE", "DESK_SIT", "HANDS", "TOP"])]
times = {}
for pose, on, off, keys in jobs:
    on.hide_render = False; off.hide_render = True
    for key in keys:
        sc.camera = C[key]; ceil.hide_render = (key == "TOP"); sh.show_shadows = (key != "TOP")
        for l in labels: l.hide_render = (key != "TOP")
        sc.render.filepath = os.path.join(PRE, f"{key}_{pose}.png".replace("DESK_STAND_STAND", "DESK_STAND").replace("DESK_SIT_SIT", "DESK_SIT"))
        t = time.time(); bpy.ops.render.render(write_still=True); times[f"{key}_{pose}"] = time.time() - t
print("RENDER_TIMES", {k: round(v, 2) for k, v in times.items()})
