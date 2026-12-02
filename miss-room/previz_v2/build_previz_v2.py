# previz v2 (final layout): small front room, window on LEFT wall, desk beside/under it,
# no back wall -> long aisle of shelves receding ~25 m into darkness, side aisles.
# Poses STAND / SIT. blender.exe -b -P build_previz_v2.py   (Workbench, Z up, camera side = -Y)
import bpy, bmesh, math, time, os, random
from mathutils import Vector, Matrix
OUT = r"E:\claude 3d\miss-room"; PRE = os.path.join(OUT, "previz_v2"); os.makedirs(PRE, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def newcol(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
ROOM = newcol("ROOM"); STAND = newcol("STAND"); SIT = newcol("SIT"); CUR = [ROOM]

def mkobj(name, bm, c):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); CUR[0].objects.link(o); o.color = (c, c, c, 1); return o
def addcube(bm, loc, size):
    m = Matrix.Translation(loc) @ Matrix.Diagonal((size[0], size[1], size[2], 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)
def box(name, loc, size, c=0.5, rotz=0, roty=0):
    bm = bmesh.new(); addcube(bm, (0, 0, 0), size)
    o = mkobj(name, bm, c); o.location = loc; o.rotation_euler = (0, math.radians(roty), 0); return o
def _un(o):
    for k in list(o.users_collection): k.objects.unlink(o)
def cyl(name, loc, r, h, c=0.5):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=24); o = bpy.context.active_object
    o.name = name; _un(o); CUR[0].objects.link(o); o.color = (c, c, c, 1); return o
def sph(name, loc, r, c=0.5, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12); o = bpy.context.active_object
    o.name = name; o.scale = s; _un(o); CUR[0].objects.link(o); o.color = (c, c, c, 1); return o
def capsule(name, a, b, r, c=0.6):
    a, b = Vector(a), Vector(b); d = b - a
    cy = cyl(name, (a + b) / 2, r, d.length, c); cy.rotation_mode = 'QUATERNION'
    cy.rotation_quaternion = d.to_track_quat('Z', 'Y'); sph(name + "_a", a, r, c); sph(name + "_b", b, r, c)

def fade(y): return max(0.04, min(1.0, 1.0 - (y - 2.6) / 20.0))   # darken with distance (no fog in Workbench)

# ---------------- front room X -2.1..2.1, Y -1..2.6, H 3.0 (front wall omitted) ----------------
X0, X1, Y0, Y1, H = -2.1, 2.1, -1.0, 2.6, 3.0
AIS = 0.8                      # aisle half-width (1.6 m wide)
YEND = 28.0
box("floor_front", (0, (Y0 + Y1) / 2, -0.05), (4.2, Y1 - Y0, 0.1), 0.10)
ceils = [box("ceiling_front", (0, (Y0 + Y1) / 2, H + 0.05), (4.4, Y1 - Y0 + 0.1, 0.1), 0.14)]
box("wall_right", (X1 + 0.05, (Y0 + Y1) / 2, H / 2), (0.1, Y1 - Y0, H), 0.15)
WYC, WW, sill, top = 1.6, 1.2, 0.9, 2.7; zc = (sill + top) / 2          # window on left wall
wy0, wy1 = WYC - WW / 2, WYC + WW / 2
box("wall_left_a", (X0 - 0.05, (Y0 + wy0) / 2, H / 2), (0.1, wy0 - Y0, H), 0.15)
box("wall_left_b", (X0 - 0.05, (wy1 + Y1) / 2, H / 2), (0.1, Y1 - wy1, H), 0.15)
box("wall_left_below", (X0 - 0.05, WYC, sill / 2), (0.1, WW, sill), 0.15)
box("wall_left_above", (X0 - 0.05, WYC, (top + H) / 2), (0.1, WW, H - top), 0.15)
fc = 0.55
box("win_frame_a", (X0, wy0, zc), (0.12, 0.06, top - sill), fc); box("win_frame_b", (X0, wy1, zc), (0.12, 0.06, top - sill), fc)
box("win_frame_t", (X0, WYC, top), (0.12, WW + 0.06, 0.06), fc); box("win_frame_s", (X0, WYC, sill), (0.16, WW + 0.1, 0.05), fc)
box("win_mullion", (X0, WYC, zc), (0.08, 0.04, top - sill), fc); box("win_daylight", (X0 - 0.3, WYC, zc), (0.02, WW, top - sill), 0.95)
# end-wall stubs where the aisle opens (back wall omitted between the aisle shelves)
box("endwall_L", (-(AIS + 0.45 + 2.1) / 2 - 0.0, Y1 + 0.05, H / 2), (2.1 - AIS - 0.45 + 0.0, 0.1, H), 0.15)
box("endwall_R", ((AIS + 0.45 + 2.1) / 2, Y1 + 0.05, H / 2), (2.1 - AIS - 0.45, 0.1, H), 0.15)

# ---------------- shelving builder (frame + boxes as two meshes per unit) ----------------
def shelf_unit(name, cx, cy, along, length=1.0, depth=0.45, h=2.4, n=5, seed=0, f=1.0):
    rnd = random.Random(seed); sx, sy = (depth, length) if along == 'y' else (length, depth)
    fr = bmesh.new(); bx = bmesh.new()
    for i in range(n):
        z = 0.06 + i * (h - 0.06) / (n - 1) if i < n - 1 else h
        addcube(fr, (0, 0, z), (sx, sy, 0.03))
    for ix in (-1, 1):
        for iy in (-1, 1):
            addcube(fr, (ix * (sx / 2 - 0.02), iy * (sy / 2 - 0.02), h / 2), (0.04, 0.04, h))
    gap = (h - 0.06) / (n - 1)
    for i in range(n - 1):
        zb = 0.06 + i * gap + 0.015; t = -length / 2 + 0.06
        while t < length / 2 - 0.1:
            w = rnd.uniform(0.08, 0.2); bh = rnd.uniform(0.18, gap - 0.08); d = rnd.uniform(0.28, depth - 0.07)
            if t + w > length / 2 - 0.05: break
            if rnd.random() < 0.88:
                u = t + w / 2
                addcube(bx, (0, u, zb + bh / 2) if along == 'y' else (u, 0, zb + bh / 2),
                        (d, w, bh) if along == 'y' else (w, d, bh))
            t += w + 0.02
    o1 = mkobj(name + "_frame", fr, 0.36 * f); o1.location = (cx, cy, 0)
    o2 = mkobj(name + "_boxes", bx, 0.62 * f); o2.location = (cx, cy, 0)

SD = 0.45
# front room: right wall full, left wall only in front of the window (y -0.5..0.9) -> window stays clear
for k, y in enumerate([0.0, 1.0, 2.05]): shelf_unit(f"shR{k}", X1 - SD / 2, y, 'y', 1.0, seed=10 + k)
shelf_unit("shL0", X0 + SD / 2, 0.0, 'y', 1.0, seed=1); shelf_unit("shL1", X0 + SD / 2, 0.7, 'y', 0.4, seed=2)

# ---------------- the endless aisle (y 2.6 .. 28) ----------------
GAPS = [(11.0, 12.6), (19.0, 20.6)]           # side-aisle openings
def in_gap(y0, y1): return any(y0 < g1 and y1 > g0 for g0, g1 in GAPS)
y = Y1; k = 0
while y < YEND - 0.5:
    y1 = y + 1.0
    if not in_gap(y, y1):
        for sgn in (-1, 1):
            shelf_unit(f"A{k}{'L' if sgn < 0 else 'R'}", sgn * (AIS + SD / 2), y + 0.5, 'y', 1.0, seed=100 + k * 2 + (sgn > 0), f=fade(y + 0.5))
    k += 1; y = y1
for gi, (g0, g1) in enumerate(GAPS):               # side aisles: shelf rows along X, 6 m long, both sides
    for sgn in (-1, 1):
        for yy, tag in ((g0 - SD / 2, 'a'), (g1 + SD / 2, 'b')):
            for j in range(6):
                shelf_unit(f"S{gi}{tag}{'L' if sgn < 0 else 'R'}{j}", sgn * (AIS + SD + 0.5 + j), yy, 'x', 1.0, seed=300 + gi * 50 + j, f=fade(yy))
# dark floor / ceiling / backing walls in 2 m segments so they darken with distance; far end closed in black
seg = 2.0; yy = Y1
while yy < YEND:
    f = fade(yy + seg / 2); L = min(seg, YEND - yy)
    box(f"afloor{yy:.0f}", (0, yy + L / 2, -0.05), (2 * (AIS + SD + 0.02), L, 0.1), 0.10 * f + 0.01)
    ceils.append(box(f"aceil{yy:.0f}", (0, yy + L / 2, H + 0.05), (2 * (AIS + SD + 0.02), L, 0.1), 0.14 * f + 0.01))
    for sgn in (-1, 1):
        if not in_gap(yy, yy + L):
            box(f"aback{yy:.0f}{sgn}", (sgn * (AIS + SD + 0.07), yy + L / 2, H / 2), (0.1, L, H), 0.15 * f + 0.01)
    yy += seg
box("aisle_end", (0, YEND + 0.05, H / 2), (2 * (AIS + SD), 0.1, H), 0.0)

# ---------------- desk beside/under window (center -0.9, 1.6), long side to camera ----------------
DX, DY, DZ = -0.9, 1.6, 0.76
box("desk_top", (DX, DY, DZ - 0.02), (1.5, 0.75, 0.04), 0.42)
for i, (x, yv) in enumerate([(-0.7, -0.33), (0.7, -0.33), (-0.7, 0.33), (0.7, 0.33)]):
    box(f"desk_leg{i}", (DX + x, DY + yv, (DZ - 0.04) / 2), (0.05, 0.05, DZ - 0.04), 0.38)
box("desk_apron_front", (DX, DY - 0.36, DZ - 0.1), (1.4, 0.02, 0.12), 0.38)
LX, LY = DX - 0.55, DY + 0.2                     # lamp: desk LEFT (window side)
cyl("lamp_base", (LX, LY, DZ + 0.015), 0.08, 0.03, 0.2); cyl("lamp_stem", (LX, LY, DZ + 0.15), 0.012, 0.28, 0.2)
box("lamp_shade", (LX + 0.03, LY, DZ + 0.31), (0.34, 0.12, 0.07), 0.25, roty=-12)
bx_, by_ = DX + 0.45, DY + 0.1                   # case box: desk RIGHT
box("case_box", (bx_, by_, DZ + 0.14), (0.4, 0.3, 0.28), 0.62)
box("case_lid", (bx_ + 0.02, by_, DZ + 0.35), (0.42, 0.32, 0.06), 0.72, roty=-4)
box("folder", (DX, DY - 0.1, DZ + 0.006), (0.3, 0.23, 0.012), 0.8)
box("ribbon_strip", (DX - 0.25, DY - 0.1, DZ + 0.004), (0.04, 0.3, 0.008), 0.9)
cyl("ribbon_spool", (DX - 0.25, DY + 0.1, DZ + 0.015), 0.035, 0.03, 0.55)
box("stamp_base", (DX + 0.2, DY - 0.15, DZ + 0.02), (0.08, 0.05, 0.04), 0.3); cyl("stamp_handle", (DX + 0.2, DY - 0.15, DZ + 0.06), 0.02, 0.05, 0.3)

# ---------------- Miss: STAND / SIT (bust kept) ----------------
mx, my = DX, 2.3; mc = 0.82
def torso(dz, yv):
    capsule("torso", (mx, yv, 0.98 + dz), (mx, yv, 1.38 + dz), 0.15, mc)
    sph("bust_L", (mx - 0.07, yv - 0.105, 1.25 + dz), 0.072, mc, (1, 0.8, 0.95))
    sph("bust_R", (mx + 0.07, yv - 0.105, 1.25 + dz), 0.072, mc, (1, 0.8, 0.95))
    capsule("hips", (mx - 0.07, yv, 0.95 + dz), (mx + 0.07, yv, 0.95 + dz), 0.12, mc)
    capsule("neck", (mx, yv, 1.44 + dz), (mx, yv, 1.51 + dz), 0.04, mc)
    sph("head", (mx, yv, 1.585 + dz), 0.09, mc, (0.9, 1, 1.18))
def chair(x, yv):
    box("chair_seat", (x, yv, 0.46), (0.45, 0.45, 0.06), 0.3); box("chair_back", (x, yv + 0.22, 0.8), (0.45, 0.05, 0.6), 0.3)
    cyl("chair_post", (x, yv, 0.22), 0.03, 0.4, 0.3); box("chair_base", (x, yv, 0.03), (0.5, 0.5, 0.04), 0.3)
CUR[0] = STAND; torso(0, my)
for s in (-1, 1): capsule("leg", (mx + s * 0.09, my, 0.05), (mx + s * 0.09, my, 0.88), 0.065, mc)
capsule("arm_L", (mx - 0.20, my, 1.40), (mx - 0.24, my - 0.12, 1.05), 0.04, mc)
capsule("arm_R", (mx + 0.20, my, 1.40), (mx + 0.25, my - 0.20, 1.02), 0.04, mc)
chair(0.0, 2.3)
CUR[0] = SIT; sy_ = 2.38; dz = -0.37; chair(mx, sy_); torso(dz, sy_)
for s in (-1, 1):
    capsule("thigh", (mx + s * 0.09, sy_, 0.56), (mx + s * 0.09, sy_ - 0.42, 0.56), 0.065, mc)
    capsule("shin", (mx + s * 0.09, sy_ - 0.42, 0.56), (mx + s * 0.09, sy_ - 0.42, 0.06), 0.055, mc)
capsule("arm_L", (mx - 0.20, sy_, 1.03), (mx - 0.14, sy_ - 0.42, 0.80), 0.04, mc)
capsule("arm_R", (mx + 0.20, sy_, 1.03), (mx + 0.14, sy_ - 0.42, 0.80), 0.04, mc)

# ---------------- labels (top view only) ----------------
CUR[0] = ROOM
def label(txt, loc, size=0.3):
    bpy.ops.object.text_add(location=loc); o = bpy.context.active_object
    o.data.body = txt; o.data.size = size; o.data.align_x = 'CENTER'; o.name = "LBL_" + txt
    _un(o); CUR[0].objects.link(o); o.color = (1, 1, 1, 1); o.hide_render = True; return o
labels = [label("DESK", (DX, DY + 0.0, 0.9), 0.22), label("WINDOW (L)", (X0 + 0.9, 3.15, 0.1), 0.0001),
          label("WINDOW (L)", (-1.35, 0.6, 0.1), 0.25), label("CAMERA SIDE (-Y)", (0, -0.7, 0.1), 0.3),
          label("MISS", (DX + 0.9, 2.75, 1.8), 0.25), label("AISLE  >>>  25 m", (0, 6.0, 3.3), 0.35),
          label("SIDE AISLE", (3.6, 11.8, 3.3), 0.3), label("SHELVES", (-1.0, 4.5, 3.3), 0.25)]

# ---------------- lights / cameras ----------------
def light(name, typ, loc, energy, color, rot=(0, 0, 0), size=None):
    ld = bpy.data.lights.new(name, typ); ld.energy = energy; ld.color = color
    if size and typ == 'AREA': ld.size = size
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot; ROOM.objects.link(o)
light("LAMP_WARM", 'POINT', (LX + 0.1, LY, DZ + 0.27), 60, (1.0, 0.7, 0.4))
light("WINDOW_SUN", 'AREA', (X0 + 0.2, WYC, 2.0), 800, (0.75, 0.85, 1.0), (0, math.radians(90), 0), 1.2)
def cam(name, loc, target, lens, ortho=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 200
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    o = bpy.data.objects.new(name, cd); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); ROOM.objects.link(o); return o
C = {"WIDE": cam("CAM_WIDE", (0.3, -3.6, 1.5), (-0.3, 3.5, 1.4), 28),
     "DESK_STAND": cam("CAM_DESK_STAND", (-0.8, -0.45, 1.35), (-0.8, 2.3, 1.2), 50),
     "DESK_SIT": cam("CAM_DESK_SIT", (-0.8, 0.1, 1.2), (-0.8, 2.3, 1.0), 50),
     "HANDS": cam("CAM_HANDS", (-0.85, 0.4, 1.5), (-0.85, 1.6, 0.8), 40),
     "TOP": cam("TOP", (0.8, 4.0, 40), (0.8, 4.0, 0), 50, ortho=17.8)}
C["TOP"].rotation_euler = (0, 0, 0)

sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.image_settings.file_format = 'PNG'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True
sh.show_object_outline = True; sc.display.render_aa = '8'
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.0, 0.0, 0.0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "miss_room_previz_v2.blend"))
jobs = [("STAND", STAND, SIT, ["WIDE", "DESK_STAND", "HANDS", "TOP"]), ("SIT", SIT, STAND, ["WIDE", "DESK_SIT", "HANDS", "TOP"])]
times = {}
for pose, on, off, keys in jobs:
    on.hide_render = False; off.hide_render = True
    for key in keys:
        sc.camera = C[key]
        for c_ in ceils: c_.hide_render = (key == "TOP")
        sh.show_shadows = (key != "TOP")
        for l in labels: l.hide_render = (key != "TOP")
        name = key if key.startswith("DESK") else f"{key}_{pose}"
        sc.render.filepath = os.path.join(PRE, name + ".png")
        t = time.time(); bpy.ops.render.render(write_still=True); times[name] = time.time() - t
print("RENDER_TIMES", {k: round(v, 2) for k, v in times.items()})
