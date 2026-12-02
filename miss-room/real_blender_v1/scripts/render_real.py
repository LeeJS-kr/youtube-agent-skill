# blender.exe -b miss_room_real_v1.blend -P render_real.py -- [outdir] [samples] [res_pct] [cams comma list] [states ON,OFF]
import bpy, os, sys, time, math, json
import numpy as np
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = args[0] if len(args) > 0 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
SAMPLES = int(args[1]) if len(args) > 1 else 256
PCT = int(args[2]) if len(args) > 2 else 100
CAMS = (args[3] if len(args) > 3 else "WIDE,DESK,HANDS").split(",")
STATES = (args[4] if len(args) > 4 else "ON,OFF").split(",")
GRAIN = float(os.environ.get("GRAIN", "0.014"))
EXPO = float(os.environ.get("EXPO", "0.0"))
LAMP_W = float(os.environ.get("LAMP_W", "300"))
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
# OptiX on the 3080
pr = bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = (d.type == 'OPTIX')
print("DEVICES", [(d.name, d.type, d.use) for d in pr.devices])
sc.cycles.device = 'GPU'; sc.cycles.samples = SAMPLES; sc.render.resolution_percentage = PCT
sc.view_settings.exposure = EXPO
CAMMAP = {"WIDE": "CAM_WIDE", "DESK": "CAM_DESK_STAND", "HANDS": "CAM_HANDS"}
lamp = bpy.data.objects["LAMP_WARM"]
shade = bpy.data.objects["lamp_shade_glass"]
bulb_em = [n for n in bpy.data.materials["bulb"].node_tree.nodes if n.type == 'EMISSION'][0]
mats = {"ON": bpy.data.materials["lamp_green_glass_on"], "OFF": bpy.data.materials["lamp_green_glass_off"]}

def set_lamp(on):
    lamp.data.energy = LAMP_W if on else 0.0
    bulb_em.inputs["Strength"].default_value = 40.0 if on else 0.0
    shade.data.materials[0] = mats["ON" if on else "OFF"]

def grain(path, seed):
    im = bpy.data.images.load(path); w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)
    rng = np.random.default_rng(seed)
    lum = a[..., :3].mean(axis=2, keepdims=True)
    g = rng.normal(0.0, 1.0, (h, w, 1)).astype(np.float32)
    # slightly soften the grain (film-like, not per-pixel digital noise) and weight toward midtones/shadows
    g2 = (g + np.roll(g, 1, 0) * 0.5 + np.roll(g, 1, 1) * 0.5) / 1.5
    amp = GRAIN * (0.45 + 0.9 * np.sqrt(np.clip(lum, 0, 1)) * (1 - 0.55 * lum))
    a[..., :3] = np.clip(a[..., :3] + g2 * amp, 0, 1)
    # mild vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a[..., :3] *= (1.0 - 0.18 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
    im.pixels.foreach_set(a.reshape(-1)); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)

times = {}
for st in STATES:
    set_lamp(st == "ON")
    for cn in CAMS:
        sc.camera = bpy.data.objects[CAMMAP[cn]]
        name = f"{cn}_lamp{st}"; path = os.path.join(OUT, name + ".png"); sc.render.filepath = path
        t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
        grain(path, hash(name) & 0xffff); times[name] = round(dt, 1); print("RENDERED", name, round(dt, 1), "s", flush=True)
json.dump(times, open(os.path.join(OUT, "render_times.json"), "w"), indent=1)
print("RENDER_TIMES", times)
