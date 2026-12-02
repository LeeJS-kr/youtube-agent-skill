# real_blender_v1 - photoreal Cycles renders of the locked Miss archive room (all in Blender)

Base: `previz_v2/build_previz_v2.py` layout + cameras (c7b5b0d) and `previz_v3_light/light_v3.py` lighting (3abebb6), both **unchanged**:
room, window (1.2 m, sill 1.12 m - the wall strip between sill and desk top is visible), desk position/angle, cameras
(WIDE / DESK_STAND / HANDS), moon area light (warm amber (1.0,0.84,0.62), identical ON/OFF), world, aisle albedo fade to black along Y.
Only the lamp changes between `lampON` / `lampOFF`. Mannequin removed (empty plates).

## Files
- `out/{WIDE,DESK,HANDS}_lamp{ON,OFF}.png` - 6 renders, 1920x1080, Cycles/OptiX, 256 spp (adaptive) + OptiX denoise, AgX, DoF, film grain + mild vignette (numpy, in `render_real.py`).
- `miss_room_real_v1.blend` - the finished scene (textures are external, see below).
- `scripts/fetch_assets.py` - downloads the CC0 textures into `textures/` (git-ignored, ~60 MB). `scripts/build_real.py` - builds the scene from `miss-room/miss_room_previz_v2.blend`. `scripts/render_real.py` - renders (`blender -b miss_room_real_v1.blend -P render_real.py -- <outdir> 256 100 WIDE,DESK,HANDS ON,OFF`).
- `out/render_times.json` - render time per image.

## Props (all instanced/identical across cameras)
No CC0 banker's lamp, two-slat chair, archive box with lift-off lid, SQUARE wooden stamp or loose ribbon exists on Poly Haven
(checked all 522 models), so these were **modelled procedurally in `build_real.py`** at the exact placeholder positions/sizes:
green-glass brass banker's lamp (brass base + stem, half-cylinder green glass shade, bead pull-chain; shade is glass for camera rays and
transparent for shadow rays so the light passes), dark wooden chair with two horizontal back slats, aged cardboard archive box with a separate
lid resting squarely on it, closed manila folder with tab, square wooden stamp with round turned knob, thin crimson ribbon lying loose and flat.
Shelving: dark metal frames (same footprint as the previz) filled with ~455 instanced variants (9 archive boxes, 5 folder rows, 5 book rows,
4 paper bundles) with random scale/rotation/offset and per-object shader aging (Object Info random). Haze: low-density anisotropic volume (+ ~70 dust specks) in the moonbeam.
Lamp: same position as light_v3, now a wide downward spot (shade-shaped pool) at 300 W (v3: 120 W omni point), amber (1.0,0.62,0.30).

## Texture sources (all CC0)
Poly Haven (https://polyhaven.com, CC0): wood_table_worn (desk), dark_wooden_planks (floor), painted_plaster_wall + worn_plaster_wall (aged walls, blended by noise),
plastered_wall_03 (ceiling), wood_peeling_paint_weathered (window frame), dark_wood (chair, desk legs, stamp), metal_plate_02 (shelf metal).
ambientCG (https://ambientcg.com, CC0 1.0): Cardboard002, Cardboard004 (boxes), Paper001, Paper005 (folders, bundles).
No Poly Haven 3D models were used (nothing suitable); brass/glass/ribbon/labels are procedural materials.
