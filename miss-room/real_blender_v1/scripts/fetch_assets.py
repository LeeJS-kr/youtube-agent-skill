# Download CC0 PBR textures (Poly Haven + ambientCG). Run: python -I -X utf8 fetch_assets.py <dest_dir>
import json, sys, os, urllib.request, zipfile, io
DEST = sys.argv[1]; os.makedirs(DEST, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (asset-fetch)"}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
PH = {  # id: resolution
    "wood_table_worn": "2k", "dark_wooden_planks": "2k", "painted_plaster_wall": "2k", "worn_plaster_wall": "2k",
    "wood_peeling_paint_weathered": "2k", "dark_wood": "2k", "metal_plate_02": "1k", "plastered_wall_03": "1k",
}
AC = {"Cardboard002": "1K-JPG", "Cardboard004": "1K-JPG", "Paper001": "1K-JPG", "Paper005": "1K-JPG"}
for aid, res in PH.items():
    out = os.path.join(DEST, aid); os.makedirs(out, exist_ok=True)
    f = json.loads(get(f"https://api.polyhaven.com/files/{aid}"))
    for key, name in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
        try: u = f[key][res]["jpg"]["url"]
        except KeyError:
            u = f[key][res]["png"]["url"]
        ext = u.rsplit(".", 1)[1]
        open(os.path.join(out, f"{name}.{ext}"), "wb").write(get(u))
    print("PH", aid, res, flush=True)
for aid, res in AC.items():
    out = os.path.join(DEST, aid); os.makedirs(out, exist_ok=True)
    z = zipfile.ZipFile(io.BytesIO(get(f"https://ambientcg.com/get?file={aid}_{res}.zip")))
    for n in z.namelist():
        if n.lower().endswith((".jpg", ".png")) and any(t in n for t in ("_Color", "_NormalGL", "_Roughness")):
            open(os.path.join(out, os.path.basename(n)), "wb").write(z.read(n))
    print("AC", aid, res, flush=True)
