# Seedream kit — Miss cuts 1–7

Prop / room layout is FIXED by the 3D layers. Seedream should only add Miss (and her hands) and keep everything else.

## Files
- `ref_cutN.jpg` — 3D composite of the cut (room + lamp + box + lid + file + stamp, with shadows and lamp light). Upload this as the main reference image.
- `plate_*.jpg` — empty room plate for the camera (use only if you need the background alone).
- `../layers/props_static_cutN.png`, `props_dyn_cutN.png`, `shadow_cutN.png`, `lamp_light_cutN.png` (1920x1080, RGBA) — used at the END to re-paste props exactly.
- `../final/lamp_v4s_full_sheet.jpg` — the approved simple lamp (green half-cylinder shade, S-neck, round base, brass bead knob on the base front, no cord).

## Workflow (iterative edit)
1. Upload `ref_cutN.jpg`, send the **FIRST** prompt of the cut (prompts.md).
2. Keep editing the result with ONE small change per message (the EDIT lines). Always repeat: "Do not change the room, desk, box, lid, lamp, file or stamp."
3. When Miss and hands are right, paste `props_static` then `props_dyn` (then optionally shadow/lamp_light) over it so the props are identical to the 3D.
4. Approved cut -> upload it as an extra reference for the next cut so Miss stays the same.

## Fixed layout facts (do not let the model change them)
- Desk along the window wall. Miss sits/stands facing the window side; her right hand side is toward the lamp and box.
- Lamp: back-left on desk, her right of the file. Box: beside the lamp, against the wall; its lid lies flat in FRONT of the box, upside down, and never moves once placed.
- Portrait (vertical) file directly in front of Miss. Rectangular wooden stamp rests in front of the lamp, level with the file's top edge.
- Only ONE box, ONE lid, ONE lamp switch (bead knob on the lamp base, no chain/cord), NO ribbon roll / thread spool on the desk.
- The case file has NO ribbon/tie (2026-12-07); there are no tying or untying cuts. ref_cut2-7 images are older renders that may still show a ribbon: re-render before use.
- Gaze rule: Miss looks at what she is working on.
