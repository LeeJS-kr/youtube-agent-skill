# Photoreal build of the locked Miss archive room (Cycles). Layout/cameras/window/desk/light come from
# miss_room_previz_v2.blend (build_previz_v2.py) + light_v3.py; placeholders are replaced by real props + PBR materials.
# blender.exe -b -P build_real.py
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler

ROOT = r"E:\claude 3d\miss-room"
HERE = os.path.dirname(os.path.abspath(__file__))
R1 = os.path.dirname(HERE)                                  # real_blender_v1
TEX = os.path.join(R1, "textures")
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "miss_room_previz_v2.blend"))
sc = bpy.context.scene
rnd = random.Random(7)

# ------------------------------------------------------------------ constants from the locked layout
X0, X1, Y0, Y1, H = -1.6, 1.6, -1.0, 22.0, 3.0
WYC, WW, sill, top = 1.4, 1.2, 1.12, 2.7; zc = (sill + top) / 2
DW, DL = 0.75, 2.1; DX, DY, DZ = X0 + DW / 2, 1.4, 0.76
LX, LY = X0 + 0.2, DY + 0.45
MX, MY = -0.48, DY - 0.1
MOON = (1.0, 0.84, 0.62); LAMPC = (1.0, 0.62, 0.30)
FADE_NEAR, FADE_FAR = 1.5, 11.0

# ------------------------------------------------------------------ strip the placeholders
KILL_PREFIX = ("lamp_base", "lamp_stem", "lamp_shade", "case_box", "case_lid", "folder", "ribbon_", "stamp_", "chair_", "LBL_",
               "torso", "bust_", "hips", "neck", "head", "arm_", "leg", "thigh", "shin")
for o in list(bpy.data.objects):
    n = o.name
    kill = n.startswith(KILL_PREFIX) or n.startswith("MISS_")
    kill = kill or (o.type == 'MESH' and (n.endswith("_boxes") or n.endswith("_frame")))
    if kill: bpy.data.objects.remove(o, do_unlink=True)
for cn in ("STAND", "SIT"):
    c = bpy.data.collections.get(cn)
    if c: bpy.data.collections.remove(c)
ROOMC = bpy.data.collections["ROOM"]
PROPS = bpy.data.collections.new("PROPS"); sc.collection.children.link(PROPS)
SHELF = bpy.data.collections.new("SHELVES"); sc.collection.children.link(SHELF)
ITEMS = bpy.data.collections.new("SHELF_ITEMS"); sc.collection.children.link(ITEMS)

# ------------------------------------------------------------------ mesh helpers
def add_box(bm, c, s, mi=0, bev=0.0):
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((s[0], s[1], s[2], 1)))
    vs = r['verts']; fs = {f for v in vs for f in v.link_faces}
    for f in fs: f.material_index = mi
    if bev > 0 and min(s) > bev * 3.5:
        es = list({e for v in vs for e in v.link_edges})
        bmesh.ops.bevel(bm, geom=es, offset=bev, segments=2, affect='EDGES')
    return vs
def add_cyl(bm, c, r, h, mi=0, seg=24, r2=None, axis='Z', smooth=True):
    m = Matrix.Translation(c)
    if axis == 'X': m = m @ Matrix.Rotation(math.radians(90), 4, 'Y')
    if axis == 'Y': m = m @ Matrix.Rotation(math.radians(90), 4, 'X')
    rr = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h, matrix=m)
    for f in {f for v in rr['verts'] for f in v.link_faces}: f.material_index = mi; f.smooth = smooth
def add_sph(bm, c, r, mi=0, sc3=(1, 1, 1), seg=16):
    m = Matrix.Translation(c) @ Matrix.Diagonal((sc3[0], sc3[1], sc3[2], 1))
    rr = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r, matrix=m)
    for f in {f for v in rr['verts'] for f in v.link_faces}: f.material_index = mi; f.smooth = True
def make_obj(name, bm, mats, col, loc=(0, 0, 0), rot=(0, 0, 0), uv_world=False, link=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    if link: col.objects.link(o)
    uv_project(o, world=uv_world)
    return o
def uv_project(o, world=False, scale=1.0):
    me = o.data
    if not me.uv_layers: me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers.active.data
    M = o.matrix_world if world else Matrix.Identity(4)
    if world: o.update_tag(); bpy.context.view_layer.update(); M = o.matrix_world
    for p in me.polygons:
        n = (M.to_3x3() @ p.normal)
        ax = max(range(3), key=lambda i: abs(n[i])); sg = 1 if n[ax] >= 0 else -1
        for li in p.loop_indices:
            v = M @ me.vertices[me.loops[li].vertex_index].co
            if ax == 0: uv = (sg * v.y, v.z)
            elif ax == 1: uv = (-sg * v.x, v.z)
            else: uv = (v.x, sg * v.y)
            uvl[li].uv = (uv[0] * scale, uv[1] * scale)

# ------------------------------------------------------------------ materials
def img(path, cs):
    i = bpy.data.images.load(path, check_existing=True); i.colorspace_settings.name = cs; return i
def texset(folder):
    d = os.path.join(TEX, folder)
    fs = os.listdir(d)
    pick = lambda keys: next(os.path.join(d, f) for f in fs if any(k in f for k in keys))
    return pick(("diff", "_Color")), pick(("nor", "_NormalGL")), pick(("rough", "_Roughness"))

class MB:
    """Material builder: UV -> mapping -> (diffuse, rough, normal) with optional world-Y fade to black (as light_v3)."""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True
        self.nt = self.m.node_tree; self.N = self.nt.nodes; self.L = self.nt.links; self.N.clear()
        self.out = self.N.new("ShaderNodeOutputMaterial"); self.b = self.N.new("ShaderNodeBsdfPrincipled")
        self.L.new(self.b.outputs[0], self.out.inputs[0]); self.x = -1400; self.y = 0
    def n(self, t, **kw):
        nd = self.N.new(t)
        for k, v in kw.items(): setattr(nd, k, v)
        return nd
    def lk(self, a, b): self.L.new(a, b)
    def fadeval(self):
        g = self.n("ShaderNodeNewGeometry"); sp = self.n("ShaderNodeSeparateXYZ"); self.lk(g.outputs["Position"], sp.inputs[0])
        mr = self.n("ShaderNodeMapRange", clamp=True, interpolation_type='SMOOTHSTEP')
        mr.inputs[1].default_value = FADE_NEAR; mr.inputs[2].default_value = FADE_FAR
        mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.0; self.lk(sp.outputs["Y"], mr.inputs[0]); return mr.outputs[0]
    def mapping(self, scale, rot=0.0, rand=0.0):
        uv = self.n("ShaderNodeTexCoord"); mp = self.n("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale); mp.inputs["Rotation"].default_value = (0, 0, rot)
        self.lk(uv.outputs["UV"], mp.inputs["Vector"])
        if rand:
            oi = self.n("ShaderNodeObjectInfo"); cb = self.n("ShaderNodeCombineXYZ")
            for i, k in enumerate((11.7, 5.3, 0)):
                mt = self.n("ShaderNodeMath", operation='MULTIPLY'); mt.inputs[1].default_value = k
                self.lk(oi.outputs["Random"], mt.inputs[0]); self.lk(mt.outputs[0], cb.inputs[i])
            self.lk(cb.outputs[0], mp.inputs["Location"])
        return mp
    def image(self, path, cs, mp):
        t = self.n("ShaderNodeTexImage"); t.image = img(path, cs); t.interpolation = 'Smart'; self.lk(mp.outputs[0], t.inputs[0]); return t
    def finish(self, color_socket, rough_socket=None, normal_socket=None, fade=True, metal=0.0, spec=0.5, rough_val=None):
        b = self.b
        if fade:
            f = self.fadeval(); mix = self.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY')
            mix.inputs[0].default_value = 1.0; self.lk(color_socket, mix.inputs[6])
            fc = self.n("ShaderNodeCombineColor")
            for i in range(3): self.lk(f, fc.inputs[i])
            self.lk(fc.outputs[0], mix.inputs[7]); color_socket = mix.outputs[2]
            sm = self.n("ShaderNodeMath", operation='MULTIPLY'); sm.inputs[1].default_value = spec; self.lk(f, sm.inputs[0])
            self.lk(sm.outputs[0], b.inputs["Specular IOR Level"])
        else: b.inputs["Specular IOR Level"].default_value = spec
        self.lk(color_socket, b.inputs["Base Color"])
        if rough_socket is not None: self.lk(rough_socket, b.inputs["Roughness"])
        elif rough_val is not None: b.inputs["Roughness"].default_value = rough_val
        if normal_socket is not None: self.lk(normal_socket, b.inputs["Normal"])
        b.inputs["Metallic"].default_value = metal
        return self.m

def pbr(name, folder, scale=1.0, tint=(1, 1, 1), rough_mul=1.0, nstr=1.0, rot=0.0, rand=False, fade=True, metal=0.0, spec=0.5,
        grime=0.0, grime_scale=3.0, grime_col=(0.25, 0.2, 0.15), bright_rand=0.0, rough_min=0.0):
    mb = MB(name); d, nr, ro = texset(folder); mp = mb.mapping(scale, rot, rand)
    td = mb.image(d, "sRGB", mp); tr = mb.image(ro, "Non-Color", mp); tn = mb.image(nr, "Non-Color", mp)
    col = td.outputs[0]
    tm = mb.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); tm.inputs[0].default_value = 1.0
    mb.lk(col, tm.inputs[6]); tm.inputs[7].default_value = (*tint, 1); col = tm.outputs[2]
    if bright_rand:
        oi = mb.n("ShaderNodeObjectInfo"); mr = mb.n("ShaderNodeMapRange"); mr.inputs[3].default_value = 1.0 - bright_rand; mr.inputs[4].default_value = 1.0 + bright_rand * 0.4
        mb.lk(oi.outputs["Random"], mr.inputs[0]); bm_ = mb.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); bm_.inputs[0].default_value = 1.0
        mb.lk(col, bm_.inputs[6]); cc = mb.n("ShaderNodeCombineColor")
        for i in range(3): mb.lk(mr.outputs[0], cc.inputs[i])
        mb.lk(cc.outputs[0], bm_.inputs[7]); col = bm_.outputs[2]
    if grime:
        tc = mb.n("ShaderNodeTexCoord"); ns = mb.n("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = grime_scale; ns.inputs["Detail"].default_value = 6
        mb.lk(tc.outputs["UV"], ns.inputs["Vector"]); cr = mb.n("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.7; mb.lk(ns.outputs["Fac"], cr.inputs[0])
        gm = mb.n("ShaderNodeMix", data_type='RGBA', blend_type='MIX'); gm.inputs[7].default_value = (*grime_col, 1)
        gf = mb.n("ShaderNodeMath", operation='MULTIPLY'); gf.inputs[1].default_value = grime; mb.lk(cr.outputs[0], gf.inputs[0]); mb.lk(gf.outputs[0], gm.inputs[0])
        mb.lk(col, gm.inputs[6]); col = gm.outputs[2]
    rg = mb.n("ShaderNodeMath", operation='MULTIPLY'); rg.inputs[1].default_value = rough_mul; mb.lk(tr.outputs[0], rg.inputs[0])
    rs = rg.outputs[0]
    if rough_min:
        mx = mb.n("ShaderNodeMath", operation='MAXIMUM'); mx.inputs[1].default_value = rough_min; mb.lk(rs, mx.inputs[0]); rs = mx.outputs[0]
    nm = mb.n("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nstr; mb.lk(tn.outputs[0], nm.inputs["Color"])
    return mb.finish(col, rs, nm.outputs[0], fade, metal, spec)

def flat(name, color, rough=0.6, metal=0.0, spec=0.5, fade=True, noise_rough=0.0, extra=None):
    mb = MB(name); col = mb.n("ShaderNodeRGB"); col.outputs[0].default_value = (*color, 1)
    rs = None
    if noise_rough:
        tc = mb.n("ShaderNodeTexCoord"); ns = mb.n("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 25; ns.inputs["Detail"].default_value = 8
        mb.lk(tc.outputs["Object"], ns.inputs["Vector"]); mr = mb.n("ShaderNodeMapRange")
        mr.inputs[3].default_value = max(0.02, rough - noise_rough); mr.inputs[4].default_value = rough + noise_rough
        mb.lk(ns.outputs["Fac"], mr.inputs[0]); rs = mr.outputs[0]
    m = mb.finish(col.outputs[0], rs, None, fade, metal, spec, rough_val=rough)
    return m, mb

# --- room / furniture materials
M = {}
M["wall"] = None
def wall_material():
    mb = MB("wall_plaster"); mp = mb.mapping(0.55)
    d1, n1, r1 = texset("painted_plaster_wall"); d2, n2, r2 = texset("worn_plaster_wall")
    t1 = mb.image(d1, "sRGB", mp); t2 = mb.image(d2, "sRGB", mp); rr1 = mb.image(r1, "Non-Color", mp); rr2 = mb.image(r2, "Non-Color", mp)
    nn1 = mb.image(n1, "Non-Color", mp); nn2 = mb.image(n2, "Non-Color", mp)
    # patchy aging mask (world-space noise) + vertical soot/damp gradient
    tc = mb.n("ShaderNodeTexCoord"); ns = mb.n("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.3; ns.inputs["Detail"].default_value = 7
    mb.lk(tc.outputs["Object"], ns.inputs["Vector"])
    sp = mb.n("ShaderNodeSeparateXYZ"); gp = mb.n("ShaderNodeNewGeometry"); mb.lk(gp.outputs["Position"], sp.inputs[0])
    ns2 = mb.n("ShaderNodeTexNoise"); ns2.inputs["Scale"].default_value = 1.1; ns2.inputs["Detail"].default_value = 7; mb.lk(gp.outputs["Position"], ns2.inputs["Vector"])
    cr = mb.n("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[1].position = 0.62; mb.lk(ns2.outputs["Fac"], cr.inputs[0])
    cm = mb.n("ShaderNodeMix", data_type='RGBA'); mb.lk(cr.outputs[0], cm.inputs[0]); mb.lk(t1.outputs[0], cm.inputs[6]); mb.lk(t2.outputs[0], cm.inputs[7])
    rm = mb.n("ShaderNodeMix", data_type='RGBA'); mb.lk(cr.outputs[0], rm.inputs[0]); mb.lk(rr1.outputs[0], rm.inputs[6]); mb.lk(rr2.outputs[0], rm.inputs[7])
    nmix = mb.n("ShaderNodeMix", data_type='RGBA'); mb.lk(cr.outputs[0], nmix.inputs[0]); mb.lk(nn1.outputs[0], nmix.inputs[6]); mb.lk(nn2.outputs[0], nmix.inputs[7])
    tint = mb.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); tint.inputs[0].default_value = 1.0; mb.lk(cm.outputs[2], tint.inputs[6])
    tint.inputs[7].default_value = (0.78, 0.74, 0.62, 1)      # aged cream/olive wash
    # height gradient: darker/dirtier near the floor and the ceiling
    hz = mb.n("ShaderNodeMapRange", clamp=True); hz.inputs[1].default_value = 0.0; hz.inputs[2].default_value = 1.0
    hz.inputs[3].default_value = 0.55; hz.inputs[4].default_value = 1.0; mb.lk(sp.outputs["Z"], hz.inputs[0])
    hz2 = mb.n("ShaderNodeMapRange", clamp=True); hz2.inputs[1].default_value = 2.2; hz2.inputs[2].default_value = 3.0
    hz2.inputs[3].default_value = 1.0; hz2.inputs[4].default_value = 0.65; mb.lk(sp.outputs["Z"], hz2.inputs[0])
    hm = mb.n("ShaderNodeMath", operation='MULTIPLY'); mb.lk(hz.outputs[0], hm.inputs[0]); mb.lk(hz2.outputs[0], hm.inputs[1])
    hc = mb.n("ShaderNodeCombineColor")
    for i in range(3): mb.lk(hm.outputs[0], hc.inputs[i])
    hmx = mb.n("ShaderNodeMix", data_type='RGBA', blend_type='MULTIPLY'); hmx.inputs[0].default_value = 1.0; mb.lk(tint.outputs[2], hmx.inputs[6]); mb.lk(hc.outputs[0], hmx.inputs[7])
    nm = mb.n("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.0; mb.lk(nmix.outputs[2], nm.inputs["Color"])
    sepr = mb.n("ShaderNodeSeparateColor"); mb.lk(rm.outputs[2], sepr.inputs[0])
    return mb.finish(hmx.outputs[2], sepr.outputs[0], nm.outputs[0], True, 0.0, 0.35)
M["wall"] = wall_material()
M["ceil"] = pbr("ceiling", "plastered_wall_03", 0.5, tint=(0.55, 0.52, 0.46), rough_mul=1.0, spec=0.3, grime=0.5, grime_scale=1.5, grime_col=(0.05, 0.045, 0.04))
M["floor"] = pbr("floor_wood", "dark_wooden_planks", 0.5, tint=(0.8, 0.72, 0.62), rough_mul=0.9, nstr=1.0, rot=math.radians(90), spec=0.5, grime=0.5, grime_scale=2.5, grime_col=(0.02, 0.018, 0.015))
M["desk"] = pbr("desk_wood", "wood_table_worn", 0.8, tint=(0.42, 0.34, 0.28), rough_mul=0.85, nstr=0.9, rot=math.radians(90), spec=0.5, grime=0.35, grime_scale=4.0, grime_col=(0.05, 0.035, 0.025))
M["deskleg"] = pbr("desk_leg", "dark_wood", 0.9, tint=(0.55, 0.47, 0.42), rough_mul=1.0)
M["frame"] = pbr("window_frame_paint", "wood_peeling_paint_weathered", 0.7, tint=(0.85, 0.82, 0.72), rough_mul=1.0, nstr=1.2, rot=math.radians(90), spec=0.4, grime=0.35, grime_scale=6.0, grime_col=(0.08, 0.07, 0.05))
M["chair_wood"] = pbr("chair_wood", "dark_wood", 0.9, tint=(0.3, 0.25, 0.22), rough_mul=0.95, spec=0.5)
M["steel"] = pbr("shelf_metal", "metal_plate_02", 0.7, tint=(0.18, 0.19, 0.2), rough_mul=1.1, metal=0.8, nstr=0.8, spec=0.5, grime=0.5, grime_scale=5.0, grime_col=(0.02, 0.018, 0.015))
M["cardboard_desk"] = pbr("cardboard_desk", "Cardboard004", 0.6, tint=(0.42, 0.27, 0.14), rough_mul=1.0, spec=0.2, grime=0.25, grime_scale=6.0, grime_col=(0.1, 0.07, 0.04))
M["cardboard_lid"] = pbr("cardboard_lid", "Cardboard002", 0.6, tint=(0.4, 0.26, 0.14), rough_mul=1.0, spec=0.2, grime=0.3, grime_scale=5.0, grime_col=(0.1, 0.07, 0.04))
M["manila"] = pbr("manila_folder", "Paper001", 0.8, tint=(0.5, 0.3, 0.12), rough_mul=1.0, spec=0.2, grime=0.2, grime_scale=8.0, grime_col=(0.12, 0.08, 0.04))
M["label"], _ = flat("label_paper", (0.65, 0.6, 0.48), rough=0.8, spec=0.2)
M["dark"], _ = flat("hand_hole", (0.012, 0.01, 0.008), rough=0.9, spec=0.1)
M["ribbon"], _mb = flat("ribbon_silk", (0.1, 0.0, 0.004), rough=0.5, spec=0.1)
# silk sheen on the ribbon
_mb.b.inputs["Sheen Weight"].default_value = 0.1; _mb.b.inputs["Sheen Roughness"].default_value = 0.3; _mb.b.inputs["Sheen Tint"].default_value = (0.8, 0.12, 0.15, 1)
M["wood_stamp"] = pbr("stamp_wood", "dark_wood", 1.8, tint=(0.8, 0.66, 0.55), rough_mul=0.8, spec=0.6)
M["brass"], _bm = flat("brass", (0.72, 0.5, 0.2), rough=0.3, metal=1.0, spec=0.7, noise_rough=0.1)
M["bead"], _ = flat("brass_bead", (0.75, 0.55, 0.24), rough=0.22, metal=1.0, spec=0.8)

# lamp glass (shade): glass for camera rays, transparent for shadow rays (light passes), faint emission when lamp ON
def lamp_shade_mat(on):
    mb = MB("lamp_green_glass_" + ("on" if on else "off")); mb.N.clear()
    out = mb.n("ShaderNodeOutputMaterial")
    lp = mb.n("ShaderNodeLightPath"); gl = mb.n("ShaderNodeBsdfGlass"); gl.inputs["Color"].default_value = (0.01, 0.22, 0.08, 1); gl.inputs["Roughness"].default_value = 0.02; gl.inputs["IOR"].default_value = 1.5
    gd = mb.n("ShaderNodeBsdfDiffuse"); gd.inputs["Color"].default_value = (0.012, 0.16, 0.05, 1)
    gmx = mb.n("ShaderNodeMixShader"); gmx.inputs[0].default_value = 0.3; mb.lk(gl.outputs[0], gmx.inputs[1]); mb.lk(gd.outputs[0], gmx.inputs[2])
    tr = mb.n("ShaderNodeBsdfTransparent"); mx = mb.n("ShaderNodeMixShader"); mb.lk(lp.outputs["Is Shadow Ray"], mx.inputs[0]); mb.lk(gmx.outputs[0], mx.inputs[1]); mb.lk(tr.outputs[0], mx.inputs[2])
    last = mx.outputs[0]
    if on:
        em = mb.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.04, 0.7, 0.2, 1); em.inputs["Strength"].default_value = 0.6
        ad = mb.n("ShaderNodeAddShader"); lc = mb.n("ShaderNodeLightPath"); camray = lc.outputs["Is Camera Ray"]
        mm = mb.n("ShaderNodeMath", operation='MULTIPLY'); mm.inputs[1].default_value = 1.0; mb.lk(camray, mm.inputs[0])
        sh = mb.n("ShaderNodeMixShader"); mb.lk(mm.outputs[0], sh.inputs[0]); tr2 = mb.n("ShaderNodeBsdfTransparent"); mb.lk(tr2.outputs[0], sh.inputs[1]); mb.lk(em.outputs[0], sh.inputs[2])
        mb.lk(mx.outputs[0], ad.inputs[0]); mb.lk(sh.outputs[0], ad.inputs[1]); last = ad.outputs[0]
    mb.lk(last, out.inputs[0]); return mb.m
M["shade_off"] = lamp_shade_mat(False); M["shade_on"] = lamp_shade_mat(True); M["shade_on"].use_fake_user = True; M["shade_off"].use_fake_user = True
bulb_mb = MB("bulb"); bulb_mb.N.clear(); bo = bulb_mb.n("ShaderNodeOutputMaterial"); be = bulb_mb.n("ShaderNodeEmission")
be.inputs["Color"].default_value = (1.0, 0.72, 0.38, 1); be.inputs["Strength"].default_value = 0.0; bulb_mb.lk(be.outputs[0], bo.inputs[0]); M["bulb"] = bulb_mb.m
BULB_STRENGTH = be.inputs["Strength"]

# window glass: slightly dirty, shadow rays pass so the moon-light area light (outside) still enters
def window_glass():
    mb = MB("window_glass_dirty"); mb.N.clear(); out = mb.n("ShaderNodeOutputMaterial")
    lp = mb.n("ShaderNodeLightPath"); tc = mb.n("ShaderNodeTexCoord"); ns = mb.n("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 14; ns.inputs["Detail"].default_value = 9
    mb.lk(tc.outputs["Object"], ns.inputs["Vector"])
    cr = mb.n("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.4; cr.color_ramp.elements[1].position = 0.75; mb.lk(ns.outputs["Fac"], cr.inputs[0])
    rr = mb.n("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.03; rr.inputs[4].default_value = 0.12; mb.lk(cr.outputs[0], rr.inputs[0])
    gl = mb.n("ShaderNodeBsdfGlass"); gl.inputs["Color"].default_value = (1.0, 0.95, 0.84, 1); gl.inputs["IOR"].default_value = 1.45; mb.lk(rr.outputs[0], gl.inputs["Roughness"])
    dif = mb.n("ShaderNodeBsdfDiffuse"); dif.inputs["Color"].default_value = (0.3, 0.26, 0.2, 1)   # grime film
    gm = mb.n("ShaderNodeMath", operation='MULTIPLY'); gm.inputs[1].default_value = 0.07; mb.lk(cr.outputs[0], gm.inputs[0])
    mg = mb.n("ShaderNodeMixShader"); mb.lk(gm.outputs[0], mg.inputs[0]); mb.lk(gl.outputs[0], mg.inputs[1]); mb.lk(dif.outputs[0], mg.inputs[2])
    tr = mb.n("ShaderNodeBsdfTransparent"); mx = mb.n("ShaderNodeMixShader"); mb.lk(lp.outputs["Is Shadow Ray"], mx.inputs[0]); mb.lk(mg.outputs[0], mx.inputs[1]); mb.lk(tr.outputs[0], mx.inputs[2])
    mb.lk(mx.outputs[0], out.inputs[0]); return mb.m
M["glass"] = window_glass()
# exterior moon glow seen through the window (as light_v3: emission 3.0 MOON), now with a subtle sky gradient
def outside_mat():
    m = bpy.data.materials.new("window_outside"); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); L = m.node_tree.links
    e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*MOON, 1); e.inputs[1].default_value = 1.7
    out = n.new("ShaderNodeOutputMaterial"); L.new(e.outputs[0], out.inputs[0]); return m
M["outside"] = outside_mat()

# --- shelf-item materials (object-random variation)
M["cb_a"] = pbr("shelf_cardboard_a", "Cardboard004", 0.7, tint=(0.5, 0.36, 0.22), rand=True, bright_rand=0.35, spec=0.2, grime=0.45, grime_scale=7.0, grime_col=(0.06, 0.045, 0.03))
M["cb_b"] = pbr("shelf_cardboard_b", "Cardboard002", 0.7, tint=(0.46, 0.33, 0.21), rand=True, bright_rand=0.35, spec=0.2, grime=0.45, grime_scale=7.0, grime_col=(0.06, 0.045, 0.03))
M["manila_s"] = pbr("shelf_manila", "Paper001", 0.9, tint=(0.7, 0.5, 0.26), rand=True, bright_rand=0.4, spec=0.2, grime=0.3, grime_scale=9.0, grime_col=(0.08, 0.06, 0.03))
M["paper_s"] = pbr("shelf_paper", "Paper005", 0.9, tint=(0.6, 0.55, 0.43), rand=True, bright_rand=0.35, spec=0.15, grime=0.5, grime_scale=9.0, grime_col=(0.1, 0.07, 0.04))
M["string"], _ = flat("twine", (0.12, 0.09, 0.06), rough=0.95, spec=0.1)
def book_mat(name, col):
    m, mb = flat(name, col, rough=0.55, spec=0.35, noise_rough=0.2); return m
M["book1"] = book_mat("book_oxblood", (0.14, 0.03, 0.025)); M["book2"] = book_mat("book_green", (0.03, 0.07, 0.04)); M["book3"] = book_mat("book_brown", (0.1, 0.055, 0.03)); M["book4"] = book_mat("book_navy", (0.025, 0.035, 0.07))
M["dust"], _ = flat("dust_speck", (0.9, 0.85, 0.7), rough=0.9, spec=0.1, fade=False)

# ------------------------------------------------------------------ re-material the locked room geometry
def room_mat(o):
    n = o.name
    if o.type != 'MESH': return None
    if n.startswith(("wall_", "room_end")): return M["wall"]
    if n.startswith("floor"): return M["floor"]
    if n.startswith("ceil"): return M["ceil"]
    if n.startswith("win_daylight"): return M["outside"]
    if n.startswith("win_"): return M["frame"]
    if n == "desk_top" or n == "desk_apron": return M["desk"]
    if n.startswith("desk_leg"): return M["deskleg"]
    return None
for o in list(bpy.data.objects):
    mt = room_mat(o)
    if mt is None: continue
    o.data.materials.clear(); o.data.materials.append(mt); uv_project(o, world=True)
    o.hide_render = False
# nicer wood: bevel the desk (visual edge, no size change)
for nm in ("desk_top", "desk_apron") + tuple(f"desk_leg{i}" for i in range(4)):
    o = bpy.data.objects[nm]; bv = o.modifiers.new("bevel", 'BEVEL'); bv.width = 0.003; bv.segments = 2
for nm in ("win_frame_a", "win_frame_b", "win_frame_t", "win_frame_s", "win_mullion"):
    o = bpy.data.objects[nm]; bv = o.modifiers.new("bevel", 'BEVEL'); bv.width = 0.004; bv.segments = 2
# glass hides the daylight plane from shadows (as light_v3)
bpy.data.objects["win_daylight"].visible_shadow = False
bpy.data.objects["win_daylight"].scale = (1.0, 1.7, 1.7)
# horizontal muntin (does not change the opening) + dirty glass panes
bm = bmesh.new(); add_box(bm, (0, 0, 0), (0.05, WW, 0.035), 0, 0.004)
make_obj("win_muntin_h", bm, [M["frame"]], ROOMC, (X0, WYC, zc), uv_world=True)
bm = bmesh.new(); add_box(bm, (0, 0, 0), (0.008, WW, top - sill), 0)
gl = make_obj("window_glass", bm, [M["glass"]], ROOMC, (X0 + 0.01, WYC, zc)); gl.visible_shadow = True

# ------------------------------------------------------------------ DESK PROPS (exact placeholder positions)
def box_set(name, w, d, h, lid_h, col, loc, body_mat, lid_mat, label=True, rot_z=0.0, lid_sep=True):
    """Archive box: open body + separate lift-off lid squarely on top (separate objects). Local x=depth, y=width."""
    bm = bmesh.new(); t = 0.004
    add_box(bm, (0, 0, (h - lid_h * 0.5) / 2), (d, w, h - lid_h * 0.5), 0, 0.003)
    if label:
        add_box(bm, (-d / 2 - 0.0007, 0, h * 0.55), (0.0015, min(w * 0.55, 0.11), 0.05), 1)
        add_box(bm, (-d / 2 - 0.0003, 0, h * 0.3), (0.0012, min(w * 0.4, 0.09), 0.026), 2, 0)
    body = make_obj(name, bm, [body_mat, M["label"], M["dark"]], col, loc, (0, 0, rot_z))
    bm = bmesh.new(); lw, ld = w + 0.012, d + 0.012
    add_box(bm, (0, 0, lid_h - t / 2), (ld, lw, t), 0, 0.002)
    for sx, sy, sx2, sy2 in ((1, 0, t, lw), (-1, 0, t, lw), (0, 1, ld, t), (0, -1, ld, t)):
        add_box(bm, (sx * (ld - t) / 2, sy * (lw - t) / 2, lid_h / 2), (sx2, sy2, lid_h), 0, 0.002)
    lid = make_obj(name + "_lid", bm, [lid_mat], col, (loc[0], loc[1], loc[2] + h - lid_h * 0.5), (0, 0, rot_z))
    return body, lid
bx_, by_ = DX + 0.05, DY + 1.1
# archive box 0.30 (x) x 0.40 (y) x 0.28 high, label on the camera-facing short end (-Y); lid is a separate object resting squarely on top
case_body, case_lid = box_set("case_box", 0.30, 0.40, 0.28, 0.07, PROPS, (bx_, by_, DZ), M["cardboard_desk"], M["cardboard_lid"], rot_z=math.radians(90))
# folder: closed manila, 0.23 x 0.30 x 0.012 with a tab
bm = bmesh.new(); add_box(bm, (0, 0, 0), (0.23, 0.30, 0.012), 0, 0.0025); add_box(bm, (-0.05, -0.15 - 0.011, -0.002), (0.075, 0.024, 0.006), 0, 0.001)
add_box(bm, (0.108, 0, 0.0), (0.012, 0.298, 0.0125), 0, 0.002)         # spine fold
folder = make_obj("folder", bm, [M["manila"]], PROPS, (DX + 0.02, DY - 0.1, DZ + 0.006))
# square wooden rubber stamp: square base + turned round knob handle
bm = bmesh.new(); add_box(bm, (0, 0, 0.02), (0.06, 0.06, 0.04), 0, 0.003)
add_cyl(bm, (0, 0, 0.0525), 0.011, 0.025, 0, 20); add_cyl(bm, (0, 0, 0.0625), 0.021, 0.02, 0, 24, r2=0.019); add_sph(bm, (0, 0, 0.0725), 0.0195, 0, (1, 1, 0.55), 20)
add_box(bm, (0, 0, 0.0008), (0.062, 0.062, 0.0016), 0, 0)
stamp = make_obj("stamp", bm, [M["wood_stamp"]], PROPS, (DX + 0.22, DY - 0.32, DZ), (0, 0, math.radians(8)))
# ribbon: thin crimson ribbon lying loose and flat (gentle S-curve in plan)
pts = []; Nr = 40; Lr = 0.34
for i in range(Nr + 1):
    s = i / Nr; x = (s - 0.5) * Lr; y = 0.018 * math.sin(s * math.pi * 2.0) + 0.006 * math.sin(s * 9.0); pts.append((x, y))
bm = bmesh.new(); wr = 0.0105; rows = []
for i, (x, y) in enumerate(pts):
    j = min(i + 1, Nr); k = max(i - 1, 0); tx, ty = pts[j][0] - pts[k][0], pts[j][1] - pts[k][1]; l = math.hypot(tx, ty); nx, ny = -ty / l, tx / l
    z = 0.0005
    rows.append((bm.verts.new((x + nx * wr, y + ny * wr, z)), bm.verts.new((x - nx * wr, y - ny * wr, z))))
for i in range(Nr):
    bm.faces.new((rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]))
ribbon = make_obj("ribbon", bm, [M["ribbon"]], PROPS, (DX, DY - 0.55, DZ + 0.0005), (0, 0, math.radians(4)))
sd = ribbon.modifiers.new("solid", 'SOLIDIFY'); sd.thickness = 0.0006; sd.offset = -1

# ------------------------------------------------------------------ BANKER'S LAMP: brass base+stem, half-cylinder green glass shade, pull-chain
LZ = DZ
bm = bmesh.new()
add_cyl(bm, (LX, LY, LZ + 0.012), 0.085, 0.024, 0, 40, r2=0.075); add_cyl(bm, (LX, LY, LZ + 0.032), 0.06, 0.016, 0, 40, r2=0.045)
add_cyl(bm, (LX, LY, LZ + 0.15), 0.011, 0.25, 0, 20); add_cyl(bm, (LX, LY, LZ + 0.052), 0.02, 0.025, 0, 20, r2=0.012)
add_sph(bm, (LX, LY, LZ + 0.1), 0.017, 0, (1, 1, 0.8), 16); add_sph(bm, (LX, LY, LZ + 0.2), 0.014, 0, (1, 1, 0.8), 16)
# yoke from stem top to the shade saddle
SZ = DZ + 0.31; SY = LY - 0.03
add_cyl(bm, (LX, LY, LZ + 0.285), 0.016, 0.02, 0, 20); add_box(bm, (LX, (LY + SY) / 2, SZ - 0.038), (0.022, abs(LY - SY) + 0.022, 0.016), 0, 0.003)
# socket under shade + pull chain socket
add_cyl(bm, (LX, SY + 0.07, SZ - 0.05), 0.014, 0.022, 0, 16)
lamp_brass = make_obj("lamp_brass", bm, [M["brass"]], PROPS)
# shade: half cylinder along Y (length .34, radius .065 -> width .13, height .065) opening down
bm = bmesh.new(); Lh, Rr, Ns = 0.34, 0.065, 28
v = []
for i in range(Ns + 1):
    a = math.pi * i / Ns; x, z = Rr * math.cos(a), Rr * math.sin(a)
    v.append((bm.verts.new((x, -Lh / 2, z)), bm.verts.new((x, Lh / 2, z))))
for i in range(Ns): bm.faces.new((v[i][0], v[i + 1][0], v[i + 1][1], v[i][1]))
# end caps: flat arched ends (closing the half-cylinder like a real banker's shade)
sh = make_obj("lamp_shade_glass", bm, [M["shade_off"]], PROPS, (LX, SY, SZ - 0.03))
sd = sh.modifiers.new("solid", 'SOLIDIFY'); sd.thickness = 0.004; sd.offset = -1
for p in sh.data.polygons: p.use_smooth = True
# brass rim strips along the two lower edges + end rims
bm = bmesh.new()
for sx in (-1, 1): add_box(bm, (sx * Rr, 0, 0.0), (0.008, Lh + 0.004, 0.008), 0, 0.002)
lamp_rim = make_obj("lamp_shade_rim", bm, [M["brass"]], PROPS, (LX, SY, SZ - 0.03))
# bulb
bm = bmesh.new(); add_sph(bm, (0, 0, 0), 0.024, 0, (1, 1.15, 1.1), 16)
bulb = make_obj("lamp_bulb", bm, [M["bulb"]], PROPS, (LX, SY, SZ - 0.02)); bulb.visible_shadow = False
# pull chain: beads hanging from the socket (camera-facing side) ending in a brass pull
bm = bmesh.new(); cx, cy, cz = LX, SY + 0.07, SZ - 0.062; nb = 15
for i in range(nb):
    t = i / (nb - 1); add_sph(bm, (cx + 0.004 * math.sin(t * 3), cy + 0.004 * t, cz - 0.0065 * i), 0.0024, 0, seg=8)
add_cyl(bm, (cx + 0.0045, cy + 0.004, cz - 0.0065 * nb - 0.008), 0.0045, 0.016, 0, 12, r2=0.0028); add_sph(bm, (cx + 0.0045, cy + 0.004, cz - 0.0065 * nb - 0.018), 0.0048, 0, seg=10)
chain = make_obj("lamp_pull_chain", bm, [M["bead"]], PROPS)

# ------------------------------------------------------------------ CHAIR: dark wood, two horizontal back slats (world pose of the STAND placeholder)
def make_chair():
    bm = bmesh.new(); lg = 0.036
    zs = 0.46
    add_box(bm, (0, 0, zs), (0.45, 0.43, 0.04), 0, 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            if sy < 0: add_box(bm, (sx * 0.195, sy * 0.185, (zs - 0.02) / 2), (lg, lg, zs - 0.02), 0, 0.004)
            else: add_box(bm, (sx * 0.195, sy * 0.195, 0.52), (0.034, 0.034, 1.04), 0, 0.004)
    # stretchers
    for z in (0.17, 0.27):
        for sx in (-1, 1): add_box(bm, (sx * 0.195, 0, z), (0.022, 0.37, 0.022), 0, 0.002)
        add_box(bm, (0, 0.195, z), (0.37, 0.022, 0.022), 0, 0.002); add_box(bm, (0, -0.185, z), (0.37, 0.022, 0.022), 0, 0.002)
    # two horizontal back slats + top rail
    add_box(bm, (0, 0.195, 0.72), (0.36, 0.02, 0.085), 0, 0.003); add_box(bm, (0, 0.195, 0.88), (0.36, 0.02, 0.085), 0, 0.003)
    add_box(bm, (0, 0.195, 1.025), (0.40, 0.026, 0.045), 0, 0.004)
    # seat apron
    add_box(bm, (0, 0.18, zs - 0.045), (0.39, 0.02, 0.05), 0, 0.002); add_box(bm, (0, -0.18, zs - 0.045), (0.39, 0.02, 0.05), 0, 0.002)
    for sx in (-1, 1): add_box(bm, (sx * 0.185, 0, zs - 0.045), (0.02, 0.36, 0.05), 0, 0.002)
    o = make_obj("chair", bm, [M["chair_wood"]], PROPS)
    return o
chair = make_chair()
cw = Matrix.Translation((MX, MY, 0)) @ Matrix.Rotation(math.radians(-60), 4, 'Z') @ Matrix.Translation((0, 0.7, 0))
chair.matrix_world = cw
uv_project(chair, world=False)

# ------------------------------------------------------------------ SHELF FRAMES + CONTENT VARIANTS
def frame_mesh(length, depth=0.45, h=2.4, n=5):
    bm = bmesh.new(); sx, sy = depth, length
    for i in range(n):
        z = 0.06 + i * (h - 0.06) / (n - 1) if i < n - 1 else h
        add_box(bm, (0, 0, z), (sx, sy, 0.025), 0, 0.003); add_box(bm, (-sx / 2 + 0.006, 0, z - 0.02), (0.012, sy, 0.04), 0, 0.002)   # board + front lip
    for ix in (-1, 1):
        for iy in (-1, 1): add_box(bm, (ix * (sx / 2 - 0.02), iy * (sy / 2 - 0.02), h / 2), (0.04, 0.04, h), 0, 0.003)
    for iy in (-1, 1):                                                                                 # back cross braces
        pass
    return bm
frame_cache = {}
def build_frame(name, cx, cy, length):
    key = round(length, 2)
    if key not in frame_cache:
        bm = frame_mesh(length); me = bpy.data.meshes.new(f"shelfframe_{key}"); bm.to_mesh(me); bm.free(); me.materials.append(M["steel"])
        frame_cache[key] = me
    o = bpy.data.objects.new(name, frame_cache[key]); o.location = (cx, cy, 0); SHELF.objects.link(o)
    if not o.data.uv_layers: uv_project(o, world=False)
    return o

def variant_box(w, d, h):
    bm = bmesh.new(); lh = 0.06
    add_box(bm, (0, 0, (h - lh * 0.3) / 2), (d, w, h - lh * 0.3), 0, 0.003)
    add_box(bm, (0, 0, h - lh / 2), (d + 0.012, w + 0.012, lh), 1, 0.002)
    add_box(bm, (-d / 2 - 0.0008, 0, h * 0.62), (0.002, min(w * 0.6, 0.1), 0.045), 3)
    add_box(bm, (-d / 2 - 0.0008, 0, h * 0.28), (0.002, min(w * 0.5, 0.1), 0.028), 4)
    return bm, [M["cb_a"], M["cb_b"], M["dark"], M["label"], M["dark"]]
def variant_folders(n, h, d):
    bm = bmesh.new(); y = -0.0; ys = []; tot = 0
    for i in range(n):
        th = rnd.uniform(0.005, 0.014); tot += th + 0.0015; ys.append((th, tot))
    for i, (th, y) in enumerate(ys):
        lean = rnd.uniform(-0.01, 0.01); hh = h * rnd.uniform(0.92, 1.0)
        add_box(bm, (lean, y - tot / 2, hh / 2 + 0.002), (d, th, hh), 0, 0)
        if rnd.random() < 0.7: add_box(bm, (-d / 2 - 0.002, y - tot / 2, hh - 0.012), (0.012, th * 0.9, 0.04 + rnd.uniform(0, 0.01)), 0)
    return bm, [M["manila_s"]], tot
def variant_books(n, hmax, d):
    bm = bmesh.new(); items = []; tot = 0
    for i in range(n):
        th = rnd.uniform(0.022, 0.05); hh = rnd.uniform(hmax * 0.65, hmax); items.append((th, hh, rnd.randint(0, 3), rnd.random() < 0.6)); tot += th
    y = -tot / 2
    for th, hh, mi, lab in items:
        add_box(bm, (0, y + th / 2, hh / 2), (d, th, hh), 3 + mi, 0.0015)
        if lab: add_box(bm, (-d / 2 - 0.0006, y + th / 2, hh * 0.72), (0.0012, th * 0.7, 0.035), 1)
        y += th
    return bm, [M["dark"], M["label"], M["paper_s"], M["book1"], M["book2"], M["book3"], M["book4"]], tot
def variant_bundle(w, d, h):
    bm = bmesh.new(); add_box(bm, (0, 0, h / 2), (d, w, h), 0, 0.002)
    for sx in (-0.28, 0.28): add_box(bm, (sx * d, 0, h / 2), (0.004, w + 0.003, h + 0.003), 1, 0)
    for sy in (-0.28, 0.28): add_box(bm, (0, sy * w, h / 2), (d + 0.003, 0.004, h + 0.003), 1, 0)
    return bm, [M["paper_s"], M["string"]]
VARS = {"box": [], "folders": [], "books": [], "bundle": []}
def mk_var(kind, name, bm, mats, w, h, d):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new("tmp", me); uv_project(o, world=False); bpy.data.objects.remove(o)
    VARS[kind].append((me, w, h, d))
for i, (w, d, h) in enumerate([(0.10, 0.34, 0.26), (0.13, 0.35, 0.30), (0.16, 0.35, 0.34), (0.20, 0.36, 0.28), (0.09, 0.31, 0.22), (0.12, 0.34, 0.40), (0.15, 0.36, 0.24), (0.11, 0.33, 0.36), (0.18, 0.36, 0.42)]):
    bm, mats = variant_box(w, d, h); mk_var("box", f"v_box{i}", bm, mats, w + 0.012, h, d)
for i in range(5):
    n = rnd.randint(5, 12); hh = rnd.uniform(0.24, 0.31); dd = rnd.uniform(0.2, 0.28)
    bm, mats, tot = variant_folders(n, hh, dd); mk_var("folders", f"v_fold{i}", bm, mats, tot, hh, dd)
for i in range(5):
    n = rnd.randint(3, 8); hm = rnd.uniform(0.24, 0.36); dd = rnd.uniform(0.18, 0.24)
    bm, mats, tot = variant_books(n, hm, dd); mk_var("books", f"v_books{i}", bm, mats, tot, hm, dd)
for i, (w, d, h) in enumerate([(0.26, 0.32, 0.10), (0.24, 0.30, 0.16), (0.28, 0.34, 0.22), (0.22, 0.30, 0.13)]):
    bm, mats = variant_bundle(w, d, h); mk_var("bundle", f"v_bund{i}", bm, mats, w, h, d)

def populate(unit_cx, unit_cy, length, facing, f_seed, max_y=99, depth=0.45, h=2.4, n=5):
    r = random.Random(f_seed); gap = (h - 0.06) / (n - 1); rz = 0.0 if facing < 0 else math.pi   # facing<0: aisle on -x side (right wall)
    for i in range(n - 1):
        zb = 0.06 + i * gap + 0.0125; maxh = gap - 0.07; t = -length / 2 + 0.035
        while t < length / 2 - 0.05:
            if r.random() < 0.08: t += r.uniform(0.04, 0.12); continue
            kind = r.choices(["box", "folders", "books", "bundle"], [0.52, 0.17, 0.15, 0.16])[0]
            cand = [v for v in VARS[kind] if v[2] < maxh]
            if not cand: continue
            me, w, hh, dd = r.choice(cand); s = r.uniform(0.94, 1.06)
            if t + w * s > length / 2 - 0.03: break
            u = t + w * s / 2; z = zb
            o = bpy.data.objects.new("item", me); ITEMS.objects.link(o)
            xoff = r.uniform(-0.015, 0.03) if kind != "bundle" else r.uniform(-0.02, 0.02)
            o.location = (unit_cx - facing * (depth / 2 - 0.035 - dd / 2 - xoff), unit_cy + u, z)
            o.rotation_euler = (0, 0, rz + r.uniform(-0.06, 0.06) + (r.choice([0, 0, 0, 0.18, -0.2]) if kind == "box" and r.random() < 0.08 else 0))
            o.scale = (s, s, s * r.uniform(0.97, 1.03)); o.rotation_mode = 'XYZ'
            t += w * s + r.uniform(0.003, 0.02)
SH0 = 3.2; SD = 0.45
OPS_MAX_Y = 12.8
# right wall behind Miss (FR units) + side aisles
k = 0
for j, (yc, L) in enumerate([(0.0, 1.0), (1.0, 1.0), (2.0, 1.0), (2.85, 0.7)]):
    cx = X1 - SD / 2; build_frame(f"FR{j}", cx, yc, L); populate(cx, yc, L, -1, 500 + j)
y = SH0
while y < OPS_MAX_Y:
    for sgn in (-1, 1):
        cx = sgn * (1.6 - SD / 2); build_frame(f"S{k}{'L' if sgn < 0 else 'R'}", cx, y + 0.5, 1.0)
        populate(cx, y + 0.5, 1.0, 1 if sgn < 0 else -1, 100 + 2 * k + (sgn > 0))
    k += 1; y += 1.0
# frames further than the fade distance (pure black) are not populated; keep the old thin frames out of the way

# ------------------------------------------------------------------ dust specks in the moonbeam + haze volume
rs = random.Random(3)
bm = bmesh.new()
for i in range(70):
    c = (rs.uniform(-1.5, -0.6), rs.uniform(0.9, 2.1), rs.uniform(1.15, 2.5)); add_sph(bm, c, rs.uniform(0.0004, 0.0009), 0, seg=6)
dust = make_obj("dust_specks", bm, [M["dust"]], PROPS); dust.visible_shadow = False
bm = bmesh.new(); add_box(bm, (0.0, 4.0, 1.5), (3.2, 10.0, 3.0), 0)
vol = make_obj("haze_volume", bm, [], PROPS, (0, 0, 0)); vol.visible_shadow = False
vm = bpy.data.materials.new("haze"); vm.use_nodes = True; vn = vm.node_tree.nodes; vl = vm.node_tree.links; vn.clear()
vo = vn.new("ShaderNodeOutputMaterial"); pv = vn.new("ShaderNodeVolumeScatter"); pv.inputs["Anisotropy"].default_value = 0.55; vl.new(pv.outputs[0], vo.inputs["Volume"])
g = vn.new("ShaderNodeNewGeometry"); ns = vn.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.2; ns.inputs["Detail"].default_value = 4; vl.new(g.outputs["Position"], ns.inputs["Vector"])
mr = vn.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.35; mr.inputs[4].default_value = 1.3; vl.new(ns.outputs["Fac"], mr.inputs[0])
sp = vn.new("ShaderNodeSeparateXYZ"); vl.new(g.outputs["Position"], sp.inputs[0])
fm = vn.new("ShaderNodeMapRange"); fm.clamp = True; fm.inputs[1].default_value = FADE_NEAR; fm.inputs[2].default_value = 8.0; fm.inputs[3].default_value = 1.0; fm.inputs[4].default_value = 0.0; vl.new(sp.outputs["Y"], fm.inputs[0])
m1 = vn.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; vl.new(mr.outputs[0], m1.inputs[0]); vl.new(fm.outputs[0], m1.inputs[1])
m2 = vn.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 0.013; vl.new(m1.outputs[0], m2.inputs[0]); vl.new(m2.outputs[0], pv.inputs["Density"])
pv.inputs["Color"].default_value = (1.0, 0.9, 0.75, 1)
vol.data.materials.append(vm)
vol.display_type = 'WIRE'

# ------------------------------------------------------------------ lights: identical to light_v3 (moon area + lamp point), lamp brighter
moon = bpy.data.objects["WINDOW_SUN"]; moon.data.type = 'AREA'; moon.data.color = MOON
moon.data.energy = 150; moon.data.size = 1.2; moon.data.size_y = 1.58
moon.location = (-2.2, 1.4, 1.9); moon.rotation_euler = (0, -1.5708, 0)
lamp = bpy.data.objects["LAMP_WARM"]; lamp.data.color = LAMPC; lamp.data.shadow_soft_size = 0.05
shade = Vector((LX, SY, DZ + 0.31)); lamp.location = (shade.x, shade.y, shade.z - 0.06)
# banker's shade throws the light down: same position as light_v3's lamp, but a wide downward spot (shade-shaped pool) instead of an omni point
lamp.data.type = 'SPOT'; lamp.data.spot_size = math.radians(170); lamp.data.spot_blend = 1.0; lamp.rotation_euler = (0, 0, 0)
# world
w = sc.world; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.006, 0.0055, 0.0045, 1); bg.inputs[1].default_value = 0.6

# ------------------------------------------------------------------ cameras: DoF (positions untouched)
dof = {"CAM_WIDE": ((-0.4, -1.9, 1.5), (-1.2, 1.6, 0.9), 8.0), "CAM_DESK_STAND": (None, (-1.1, 1.3, 0.85), 3.2), "CAM_HANDS": (None, (-1.15, 1.2, 0.78), 3.2)}
for cn, (_, tgt, fs) in dof.items():
    c = bpy.data.objects[cn]; c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector(tgt) - c.location).length; c.data.dof.aperture_fstop = fs
    c.data.sensor_width = 36.0; c.data.clip_start = 0.05
for o in bpy.data.objects:
    if o.name.startswith("ceil"): o.hide_render = False
bpy.data.objects["TOP"].hide_render = True
for o in bpy.data.objects:
    if o.type == 'FONT': o.hide_render = True

# ------------------------------------------------------------------ render settings (Cycles / OptiX)
sc.render.engine = 'CYCLES'
cy = sc.cycles; cy.device = 'GPU'; cy.samples = 256; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.008
cy.use_denoising = True; cy.denoiser = 'OPTIX'; cy.max_bounces = 10; cy.diffuse_bounces = 6; cy.glossy_bounces = 4; cy.transmission_bounces = 8; cy.transparent_max_bounces = 16; cy.volume_bounces = 1
cy.sample_clamp_indirect = 8.0; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.blur_glossy = 0.5
cy.volume_step_rate = 1.0; cy.volume_max_steps = 512
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'None'
except Exception as e: print("look", e)
sc.view_settings.exposure = 0.0
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16'
sc.render.film_transparent = False

sc.collection.children  # keep
os.makedirs(R1, exist_ok=True)
# store the lamp-related handles via names for the render script
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(R1, "miss_room_real_v1.blend"))
print("BUILD_DONE", len(ITEMS.objects), "shelf items")
