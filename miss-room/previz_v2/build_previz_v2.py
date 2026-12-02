# previz v2 (rectangular room): window on LEFT wall, desk's long side against that wall (Miss seen in profile),
# shelves only BEHIND the desk (y>3.2) along both side walls, receding to darkness. Poses STAND / SIT.
# blender.exe -b -P build_previz_v2.py   (Workbench, Z up, camera side = -Y)
import bpy, bmesh, math, time, os, random
from mathutils import Vector, Matrix
OUT = r"E:\claude 3d\miss-room"; PRE = os.path.join(OUT, "previz_v2"); os.makedirs(PRE, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def newcol(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
ROOM = newcol("ROOM"); STAND = newcol("STAND"); SIT = newcol("SIT"); CUR = [ROOM]; PAR = [None]

def link(o, c):
    CUR[0].objects.link(o); o.color = (c, c, c, 1)
    if PAR[0] is not None: o.parent = PAR[0]
    return o
def mkobj(name, bm, c):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me), c)
def addcube(bm, loc, size):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((size[0], size[1], size[2], 1)))
def box(name, loc, size, c=0.5, roty=0):
    bm = bmesh.new(); addcube(bm, (0, 0, 0), size)
    o = mkobj(name, bm, c); o.location = loc; o.rotation_euler = (0, math.radians(roty), 0); return o
def _un(o):
    for k in list(o.users_collection): k.objects.unlink(o)
def cyl(name, loc, r, h, c=0.5):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=24); o = bpy.context.active_object
    o.name = name; _un(o); return link(o, c)
def sph(name, loc, r, c=0.5, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12); o = bpy.context.active_object
    o.name = name; o.scale = s; _un(o); return link(o, c)
def capsule(name, a, b, r, c=0.6):
    a, b = Vector(a), Vector(b); d = b - a
    cy = cyl(name, (a + b) / 2, r, d.length, c); cy.rotation_mode = 'QUATERNION'
    cy.rotation_quaternion = d.to_track_quat('Z', 'Y'); sph(name + "_a", a, r, c); sph(name + "_b", b, r, c)

SH0 = 3.2                                  # shelves start here (behind the desk)
def fade(y): return max(0.04, min(1.0, 1.0 - (y - SH0) / 20.0))

# ---------------- rectangular room X -1.6..1.6, Y -1..22, H 3.0 (front wall omitted) ----------------
X0, X1, Y0, Y1, H = -1.6, 1.6, -1.0, 22.0, 3.0
WYC, WW, sill, top = 1.4, 1.2, 1.12, 2.7; zc = (sill + top) / 2          # window on left wall, y 0.8..2.0
wy0, wy1 = WYC - WW / 2, WYC + WW / 2
box("wall_left_a", (X0 - 0.05, (Y0 + wy0) / 2, H / 2), (0.1, wy0 - Y0, H), 0.15)
box("wall_left_below", (X0 - 0.05, WYC, sill / 2), (0.1, WW, sill), 0.15)
box("wall_left_above", (X0 - 0.05, WYC, (top + H) / 2), (0.1, WW, H - top), 0.15)
fc = 0.55
box("win_frame_a", (X0, wy0, zc), (0.12, 0.06, top - sill), fc); box("win_frame_b", (X0, wy1, zc), (0.12, 0.06, top - sill), fc)
box("win_frame_t", (X0, WYC, top), (0.12, WW + 0.06, 0.06), fc); box("win_frame_s", (X0, WYC, sill), (0.16, WW + 0.1, 0.05), fc)
box("win_mullion", (X0, WYC, zc), (0.08, 0.04, top - sill), fc); box("win_daylight", (X0 - 0.3, WYC, zc), (0.02, WW, top - sill), 0.95)
ceils = []; seg = 2.0; yy = Y0
while yy < Y1:
    L = min(seg, Y1 - yy); ym = yy + L / 2; f = fade(ym) if ym > SH0 else 1.0
    box(f"floor{yy:.0f}", (0, ym, -0.05), (3.2, L, 0.1), 0.10 * f + 0.01)
    ceils.append(box(f"ceil{yy:.0f}", (0, ym, H + 0.05), (3.4, L, 0.1), 0.14 * f + 0.01))
    box(f"wall_right{yy:.0f}", (X1 + 0.05, ym, H / 2), (0.1, L, H), 0.15 * f + 0.01)
    if yy >= wy1 - 1e-6 or yy + L > wy1:                       # left wall behind the window
        a = max(yy, wy1); b = yy + L
        if b > a: box(f"wall_left_b{yy:.0f}", (X0 - 0.05, (a + b) / 2, H / 2), (0.1, b - a, H), 0.15 * f + 0.01)
    yy += seg
box("room_end", (0, Y1 + 0.05, H / 2), (3.4, 0.1, H), 0.0)

# ---------------- shelving, only behind the desk ----------------
def shelf_unit(name, cx, cy, along, length=1.0, depth=0.45, h=2.4, n=5, seed=0, f=1.0):
    rnd = random.Random(seed); sx, sy = (depth, length) if along == 'y' else (length, depth)
    fr = bmesh.new(); bx = bmesh.new()
    for i in range(n):
        z = 0.06 + i * (h - 0.06) / (n - 1) if i < n - 1 else h
        addcube(fr, (0, 0, z), (sx, sy, 0.03))
    for ix in (-1, 1):
        for iy in (-1, 1): addcube(fr, (ix * (sx / 2 - 0.02), iy * (sy / 2 - 0.02), h / 2), (0.04, 0.04, h))
    gap = (h - 0.06) / (n - 1)
    for i in range(n - 1):
        zb = 0.06 + i * gap + 0.015; t = -length / 2 + 0.06
        while t < length / 2 - 0.1:
            w = rnd.uniform(0.08, 0.2); bh = rnd.uniform(0.18, gap - 0.08); d = rnd.uniform(0.28, depth - 0.07)
            if t + w > length / 2 - 0.05: break
            if rnd.random() < 0.88:
                u = t + w / 2; addcube(bx, (0, u, zb + bh / 2), (d, w, bh))
            t += w + 0.02
    o1 = mkobj(name + "_frame", fr, 0.36 * f); o1.location = (cx, cy, 0)
    o2 = mkobj(name + "_boxes", bx, 0.62 * f); o2.location = (cx, cy, 0)
SD = 0.45; k = 0; y = SH0
while y < Y1 - 0.5:
    for sgn in (-1, 1):
        shelf_unit(f"S{k}{'L' if sgn < 0 else 'R'}", sgn * (1.6 - SD / 2), y + 0.5, 'y', 1.0, seed=100 + 2 * k + (sgn > 0), f=fade(y + 0.5))
    k += 1; y += 1.0

# ---------------- desk: long side against the window wall ----------------
for j, (yc, L) in enumerate([(0.0, 1.0), (1.0, 1.0), (2.0, 1.0), (2.85, 0.7)]):   # right wall, behind Miss
    shelf_unit(f"FR{j}", X1 - SD / 2, yc, 'y', L, seed=500 + j)
DW, DL = 0.75, 2.1                              # depth (X) and length (Y): extended only on the box (+Y) side
DX, DY, DZ = X0 + DW / 2, 1.4, 0.76
box("desk_top", (DX, DY + 0.3, DZ - 0.02), (DW, DL, 0.04), 0.42)
for i, (x, yv) in enumerate([(-0.33, -0.7), (0.33, -0.7), (-0.33, 1.25), (0.33, 1.25)]):
    box(f"desk_leg{i}", (DX + x, DY + yv, (DZ - 0.04) / 2), (0.05, 0.05, DZ - 0.04), 0.38)
box("desk_apron", (DX + DW / 2 - 0.02, DY + 0.3, DZ - 0.1), (0.02, 2.0, 0.12), 0.38)
# Miss faces -X (toward the wall); her RIGHT = +Y.  Lamp: desk right end on window side; box: her right.
LX, LY = X0 + 0.2, DY + 0.45
cyl("lamp_base", (LX, LY, DZ + 0.015), 0.08, 0.03, 0.2); cyl("lamp_stem", (LX, LY, DZ + 0.15), 0.012, 0.28, 0.2)
box("lamp_shade", (LX, LY - 0.03, DZ + 0.31), (0.12, 0.34, 0.07), 0.25)
bx_, by_ = DX + 0.05, DY + 1.1
box("case_box", (bx_, by_, DZ + 0.14), (0.3, 0.4, 0.28), 0.62)
box("case_lid", (bx_, by_ + 0.02, DZ + 0.35), (0.32, 0.42, 0.06), 0.72)
box("folder", (DX + 0.02, DY - 0.1, DZ + 0.006), (0.23, 0.3, 0.012), 0.8)
box("ribbon_strip", (DX + 0.0, DY - 0.55, DZ + 0.004), (0.3, 0.04, 0.008), 0.9)
cyl("ribbon_spool", (DX - 0.22, DY - 0.55, DZ + 0.015), 0.035, 0.03, 0.55)
box("stamp_base", (DX + 0.22, DY - 0.32, DZ + 0.02), (0.05, 0.08, 0.04), 0.3); cyl("stamp_handle", (DX + 0.22, DY - 0.32, DZ + 0.06), 0.02, 0.05, 0.3)

# ---------------- Miss (local frame: faces -Y; group rotated -90 deg so she faces -X) ----------------
mc = 0.82
def torso(dz):
    capsule("torso", (0, 0, 0.98 + dz), (0, 0, 1.38 + dz), 0.15, mc)
    sph("bust_L", (-0.07, -0.105, 1.25 + dz), 0.072, mc, (1, 0.8, 0.95)); sph("bust_R", (0.07, -0.105, 1.25 + dz), 0.072, mc, (1, 0.8, 0.95))
    capsule("hips", (-0.07, 0, 0.95 + dz), (0.07, 0, 0.95 + dz), 0.12, mc)
    capsule("neck", (0, 0, 1.44 + dz), (0, 0, 1.51 + dz), 0.04, mc); sph("head", (0, 0, 1.585 + dz), 0.09, mc, (0.9, 1, 1.18))
def chair(lx, ly):
    box("chair_seat", (lx, ly, 0.46), (0.45, 0.45, 0.06), 0.3); box("chair_back", (lx, ly + 0.22, 0.8), (0.45, 0.05, 0.6), 0.3)
    cyl("chair_post", (lx, ly, 0.22), 0.03, 0.4, 0.3); box("chair_base", (lx, ly, 0.03), (0.5, 0.5, 0.04), 0.3)
MX, MY = -0.48, DY - 0.1
def group(col, name):
    e = bpy.data.objects.new(name, None); e.location = (MX if col is STAND else MX - 0.07, MY, 0); e.rotation_euler = (0, 0, math.radians(-60)); col.objects.link(e); return e
CUR[0] = STAND; PAR[0] = group(STAND, "MISS_STAND"); torso(0)
for s in (-1, 1): capsule("leg", (s * 0.09, 0, 0.05), (s * 0.09, 0, 0.88), 0.065, mc)
capsule("arm_L", (-0.20, 0, 1.40), (-0.24, -0.12, 1.05), 0.04, mc); capsule("arm_R", (0.20, 0, 1.40), (0.25, -0.20, 1.02), 0.04, mc)
chair(0.0, 0.7)                                   # pushed back behind her (toward +X)
CUR[0] = SIT; PAR[0] = group(SIT, "MISS_SIT"); torso(-0.37); chair(0, 0.0 + 0.0)
for s in (-1, 1):
    capsule("thigh", (s * 0.09, 0, 0.56), (s * 0.09, -0.42, 0.56), 0.065, mc); capsule("shin", (s * 0.09, -0.42, 0.56), (s * 0.09, -0.42, 0.06), 0.055, mc)
capsule("arm_L", (-0.20, 0, 1.03), (-0.45, -0.25, 0.80), 0.04, mc); capsule("arm_R", (0.20, 0, 1.03), (0.14, -0.30, 0.70), 0.04, mc)
CUR[0] = ROOM; PAR[0] = None

# ---------------- labels (top view only) ----------------
def label(txt, loc, size=0.3):
    bpy.ops.object.text_add(location=loc); o = bpy.context.active_object
    o.data.body = txt; o.data.size = size; o.data.align_x = 'CENTER'; o.name = "LBL_" + txt
    _un(o); link(o, 1.0); o.hide_render = True; return o
labels = [label("DESK", (DX + 0.1, DY - 0.2, 0.9), 0.2), label("WINDOW (L wall)", (-0.2, WYC + 0.9, 0.1), 0.25),
          label("MISS", (MX + 0.35, MY, 1.8), 0.2), label("BOX", (DX + 0.5, DY + 1.1, 1.2), 0.15),
          label("LAMP", (X0 + 0.6, DY + 0.45, 1.2), 0.15), label("SHELVES (behind desk only)", (0, 5.0, 3.3), 0.3),
          label("-> continues to y=22", (0, 7.8, 3.3), 0.3), label("CAMERA SIDE (-Y)", (0, -0.7, 0.1), 0.25)]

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
C = {"WIDE": cam("CAM_WIDE", (-0.4, -1.9, 1.5), (-0.7, 3.5, 1.4), 28),
     "DESK_STAND": cam("CAM_DESK_STAND", (-0.8, -1.2, 1.35), (-0.7, 1.5, 1.15), 40),
     "DESK_SIT": cam("CAM_DESK_SIT", (-0.8, -0.9, 1.25), (-0.7, 1.5, 0.98), 40),
     "HANDS": cam("CAM_HANDS", (-0.75, -0.2, 1.6), (-1.15, 1.35, 0.8), 40),
     "TOP": cam("TOP", (0, 3.5, 40), (0, 3.5, 0), 50, ortho=16.0)}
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
