# real_3080_v1 - Z-Image-Turbo + Union ControlNet 2.1 (2602-8steps), RTX 3080 10GB
Method: depth ControlNet (scale 0.55), 9 steps, cfg 0, 1344x768, block-level group offload
(use_stream=False, low_cpu_mem_usage=True - pinned memory fails with "resource already mapped" on this box).
Speed: ~103 s/img avg (97-120). Peak VRAM allocated 2.7 GB.
Outputs: out/ (8 images: WIDE_STAND on/off, DESK_SIT on, HANDS_STAND on, seeds 1,2). tune/ = scale tests (0.75 = just tinted depth map, useless; 0.4 = best look but layout drifts).
Known issues: lamp still appears lit in lampOFF shots (prompt negation weak - need to remove lamp glow via
different wording or inpaint); DESK_SIT has translucent chair/plane artifacts around the figure; dress sometimes
gets a keyhole/open shoulder despite "fully covered" wording; hem often above knee.
