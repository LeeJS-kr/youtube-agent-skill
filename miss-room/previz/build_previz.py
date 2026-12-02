# Gray-shape previz of the host's archive room. Run:
# blender.exe -b -P build_previz.py   (Workbench renders, Z up, camera side = -Y)
import bpy, math, time, os
from mathutils import Vector

OUT = r"E:\claude 3d\miss-room"
PRE = os.path.join(OUT, "previz")
os.makedirs(PRE, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = bpy.data.collections.new("ROOM"); sc.collection.children.link(col)

def reg(o, c):
    col.objects.link(o); o.color = (c, c, c, 1); return o

def box(name, loc, size, c=0.5):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.context.collection.objects.unlink(o); return reg(o, c)

def cyl(name, loc, r, h, c=0.5, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object; o.name = name
    bpy.context.collection.objects.unlink(o); return reg(o, c)

def sph(name, loc, r, c=0.5, sc_=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
    o = bpy.context.active_object; o.name = name; o.scale = sc_
    bpy.context.collection.objects.unlink(o); return reg(o, c)

def capsule(name, a, b, r, c=0.6):
    a, b = Vector(a), Vector(b); mid = (a + b) / 2; d = b - a
    cy = cyl(name, mid, r, d.length, c)
    cy.rotation_mode = 'QUATERNION'
    cy.rotation_quaternion = d.to_track_quat('Z', 'Y')
    sph(name + "_a", a, r, c); sph(name + "_b", b, r, c)

# ---------- room (front wall -Y omitted so camera can see in) ----------
W0, W1, Y0, Y1, H = -3, 3, -2, 5, 3.2
box("floor", (0, 1.5, -0.05), (6, 7, 0.1), 0.10)
ceil = box("ceiling", (0, 1.5, H + 0.05), (6, 7, 0.1), 0.14)
box("wall_back", (0, Y1 + 0.05, H / 2), (6.2, 0.1, H), 0.16)
box("wall_right", (3.05, 1.5, H / 2), (0.1, 7, H), 0.15)
# left wall with window opening y 0.5..1.5, z 0.9..3.1
wy0, wy1, sill, top = 0.5, 1.5, 0.9, 3.1
box("wall_left_a", (-3.05, (Y0 + wy0) / 2, H / 2), (0.1, wy0 - Y0, H), 0.15)
box("wall_left_b", (-3.05, (wy1 + Y1) / 2, H / 2), (0.1, Y1 - wy1, H), 0.15)
box("wall_left_below", (-3.05, 1.0, sill / 2), (0.1, 1.0, sill), 0.15)
box("wall_left_above", (-3.05, 1.0, (top + H) / 2), (0.1, 1.0, H - top), 0.15)
fc = 0.55
box("win_frame_l", (-3.0, wy0, (sill + top) / 2), (0.12, 0.06, top - sill), fc)
box("win_frame_r", (-3.0, wy1, (sill + top) / 2), (0.12, 0.06, top - sill), fc)
box("win_frame_t", (-3.0, 1.0, top), (0.12, 1.06, 0.06), fc)
box("win_frame_b", (-3.0, 1.0, sill), (0.16, 1.1, 0.05), fc)
box("win_mullion", (-3.0, 1.0, (sill + top) / 2), (0.08, 0.04, top - sill), fc)
box("win_daylight", (-3.3, 1.0, (sill + top) / 2), (0.02, 1.0, top - sill), 0.95)

# ---------- desk ----------
DZ = 0.76
box("desk_top", (0, 0.6, DZ - 0.02), (1.6, 0.8, 0.04), 0.42)
for i, (x, y) in enumerate([(-0.75, 0.25), (0.75, 0.25), (-0.75, 0.95), (0.75, 0.95)]):
    box(f"desk_leg{i}", (x, y, (DZ - 0.04) / 2), (0.05, 0.05, DZ - 0.04), 0.38)
box("desk_apron_front", (0, 0.22, DZ - 0.1), (1.5, 0.02, 0.12), 0.38)
# chair behind desk
box("chair_seat", (0.15, 1.75, 0.46), (0.45, 0.45, 0.06), 0.3)
box("chair_back", (0.15, 1.98, 0.8), (0.45, 0.05, 0.6), 0.3)
cyl("chair_post", (0.15, 1.75, 0.22), 0.03, 0.4, 0.3)
box("chair_base", (0.15, 1.75, 0.03), (0.5, 0.5, 0.04), 0.3)

# lamp (left corner): base cylinder + angled shade box
LX, LY = -0.65, 0.75
cyl("lamp_base", (LX, LY, DZ + 0.015), 0.08, 0.03, 0.2)
cyl("lamp_stem", (LX, LY, DZ + 0.15), 0.012, 0.28, 0.2)
shade = box("lamp_shade", (LX + 0.03, LY, DZ + 0.31), (0.34, 0.12, 0.07), 0.25)
shade.rotation_euler = (0, math.radians(-12), 0)

# case box (shoebox) + separate lid ajar, folder
box("case_box", (-0.35, 0.55, DZ + 0.14), (0.4, 0.3, 0.28), 0.62)
lid = box("case_lid", (-0.35, 0.55, DZ + 0.28 + 0.03 + 0.04), (0.42, 0.32, 0.06), 0.72)
lid.rotation_euler = (0, math.radians(-4), 0); lid.location.x += 0.02
box("folder", (0.05, 0.45, DZ + 0.006), (0.3, 0.23, 0.012), 0.8)

# ---------- shelving ----------
def shelf_unit(name, cx, cy, along, length=1.0, depth=0.45, h=2.4, n=5, seed=0):
    # along: 'y' => length runs along Y; 'x' => along X
    import random
    rnd = random.Random(seed)
    sx, sy = (depth, length) if along == 'y' else (length, depth)
    for i in range(n):
        z = 0.06 + i * (h - 0.06) / (n - 1) if i < n - 1 else h
        box(f"{name}_board{i}", (cx, cy, z), (sx, sy, 0.03), 0.38)
    for ix in (-1, 1):
        for iy in (-1, 1):
            box(f"{name}_post", (cx + ix * (sx / 2 - 0.02), cy + iy * (sy / 2 - 0.02), h / 2), (0.04, 0.04, h), 0.34)
    # filler blocks
    gap = (h - 0.06) / (n - 1)
    for i in range(n - 1):
        zb = 0.06 + i * gap + 0.015
        t = -length / 2 + 0.06
        while t < length / 2 - 0.1:
            w = rnd.uniform(0.08, 0.2); bh = rnd.uniform(0.18, gap - 0.08); d = rnd.uniform(0.28, depth - 0.07)
            if t + w > length / 2 - 0.05: break
            if rnd.random() < 0.88:
                u = t + w / 2
                if along == 'y':
                    box(f"{name}_b", (cx, cy + u, zb + bh / 2), (d, w, bh), rnd.uniform(0.5, 0.72))
                else:
                    box(f"{name}_b", (cx + u, cy, zb + bh / 2), (w, d, bh), rnd.uniform(0.5, 0.72))
            t += w + 0.02

# left wall y 2..5 (x -3..-2.55), right wall y -1..5, two free rows y 2.5..5
for k in range(3): shelf_unit(f"shL{k}", -2.775, 2.5 + k * 1.0, 'y', seed=k)
for k in range(6): shelf_unit(f"shR{k}", 2.775, -0.5 + k * 1.0, 'y', seed=10 + k)
for k in range(3): shelf_unit(f"shFL{k}", -1.3, 3.0 + k * 1.0, 'y', seed=20 + k)
for k in range(3): shelf_unit(f"shFR{k}", 1.3, 3.0 + k * 1.0, 'y', seed=30 + k)

# ---------- mannequin ~1.68 m at (0.15,1.15) ----------
mx, my = 0.15, 1.15; mc = 0.82
capsule("leg_L", (mx - 0.09, my, 0.05), (mx - 0.09, my, 0.88), 0.065, mc)
capsule("leg_R", (mx + 0.09, my, 0.05), (mx + 0.09, my, 0.88), 0.065, mc)
capsule("torso", (mx, my, 0.98), (mx, my, 1.38), 0.15, mc)
# bust: modest C-D proportion, front = -Y
sph("bust_L", (mx - 0.07, my - 0.105, 1.25), 0.072, mc, (1, 0.8, 0.95))
sph("bust_R", (mx + 0.07, my - 0.105, 1.25), 0.072, mc, (1, 0.8, 0.95))
capsule("hips", (mx - 0.07, my, 0.95), (mx + 0.07, my, 0.95), 0.12, mc)
capsule("neck", (mx, my, 1.44), (mx, my, 1.51), 0.04, mc)
sph("head", (mx, my, 1.585), 0.09, mc, (0.9, 1, 1.18))
capsule("arm_L", (mx - 0.20, my, 1.40), (mx - 0.24, my - 0.12, 1.05), 0.04, mc)
capsule("arm_R", (mx + 0.20, my, 1.40), (mx + 0.25, my - 0.20, 1.02), 0.04, mc)

# ---------- labels for top view ----------
def label(txt, loc, size=0.35, c=1.0):
    bpy.ops.object.text_add(location=loc)
    o = bpy.context.active_object; o.data.body = txt; o.data.size = size
    o.data.align_x = 'CENTER'; o.name = "LBL_" + txt
    bpy.context.collection.objects.unlink(o); reg(o, c); o["is_label"] = True; o.hide_render = True
    return o
labels = [label("DESK", (0, 0.6, 0.85), 0.3), label("WINDOW (L)", (-2.3, 1.0, 0.1), 0.28),
          label("HOST", (0.15, 1.9, 1.8), 0.25), label("SHELVES", (-2.2, 3.8, 2.5), 0.25),
          label("SHELVES", (2.2, 2.2, 2.5), 0.25), label("AISLE", (0, 3.8, 0.1), 0.3),
          label("CAMERA SIDE (-Y)", (0, -1.6, 0.1), 0.3)]

# ---------- lights (Workbench ignores; for later Eevee/Cycles) ----------
def light(name, typ, loc, energy, color=(1, 1, 1), rot=(0, 0, 0), size=None):
    ld = bpy.data.lights.new(name, typ); ld.energy = energy; ld.color = color
    if size and typ == 'AREA': ld.size = size
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot
    sc.collection.objects.link(o)
light("LAMP_WARM", 'POINT', (LX + 0.1, LY, DZ + 0.27), 60, (1.0, 0.7, 0.4))
light("WINDOW_SUN", 'AREA', (-2.8, 1.0, 2.0), 800, (0.75, 0.85, 1.0), (0, math.radians(90), 0), 1.8)

# ---------- cameras ----------
def cam(name, loc, target, lens, ortho=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    o = bpy.data.objects.new(name, cd); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(o); return o
cams = {
 "wide":  cam("CAM_WIDE", (0, -5.2, 1.5), (0, 1.6, 1.4), 35),
 "desk":  cam("CAM_DESK", (0.3, -2.0, 1.35), (0.1, 0.8, 1.2), 50),
 "hands": cam("CAM_HANDS", (0.2, -0.45, 1.35), (0.0, 0.5, 0.76), 40),
 "top":   cam("TOP", (0, 1.5, 12), (0, 1.5, 0), 50, ortho=12.6),
}
cams["top"].rotation_euler = (0, 0, 0)

# ---------- render setup ----------
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.image_settings.file_format = 'PNG'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True
sh.show_shadows = True; sh.show_object_outline = True
sc.display.render_aa = '8'
sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.02, 0.02, 0.025)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "miss_room_previz.blend"))

times = {}
for key, c in cams.items():
    sc.camera = c
    ceil.hide_render = (key == "top"); sh.show_shadows = (key != "top")
    for l in labels: l.hide_render = (key != "top")
    sc.render.filepath = os.path.join(PRE, key + ".png")
    t = time.time(); bpy.ops.render.render(write_still=True); times[key] = time.time() - t
print("RENDER_TIMES", {k: round(v, 2) for k, v in times.items()})
