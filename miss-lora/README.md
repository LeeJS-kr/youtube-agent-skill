# Miss LoRA set (Z-Image Turbo, 3080)
train/: 26 images + .txt captions (trigger word 'mfmiss'). Excluded (hair part reversed: w02,w07) and for suspect wrist-ribbon side: f05,w03 (ribbon on RIGHT wrist, confirmed wrong) (raw/ keeps all 24).
Plan: ostris/ai-toolkit, Z-Image Turbo + training adapter, rank 16-32, ~1500 steps, lr 1e-4, bf16, res 768/1024, save every 250; venv E:\claude 3d\imgvenv; weights E:\claude 3d\imgcache (re-download ~26GB if missing).
Check after training: ribbon left wrist only, hair over mask outer tip, same face across seeds.
