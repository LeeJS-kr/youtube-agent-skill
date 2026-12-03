# Miss LoRA set (Z-Image Turbo, 3080)
train/: 26 images + .txt captions (trigger word 'mfmiss'). Excluded (hair part reversed: w02,w07) and for suspect wrist-ribbon side: f05,w03 (ribbon on RIGHT wrist, confirmed wrong) (raw/ keeps all 24).
Plan: ostris/ai-toolkit, Z-Image Turbo + training adapter, rank 16-32, ~1500 steps, lr 1e-4, bf16, res 768/1024, save every 250; venv E:\claude 3d\imgvenv; weights E:\claude 3d\imgcache (re-download ~26GB if missing).
Check after training: ribbon left wrist only, hair over mask outer tip, same face across seeds.

## v2 recaption (제승 12-03)
Model read the wrist ribbon as a SLEEVE ORNAMENT and put it on both arms. Captions now say: plain sleeves with no decoration; a separate loose crimson ribbon tied around the LEFT wrist only; right wrist/sleeve plain. Retrain v2 (continue from miss_zit_v1 checkpoint or fresh, ~600-1000 steps, same settings); test prompts should also say 'plain sleeves, right wrist bare'.

## v3 (제승 12-03): v1-1500 had better OUTFIT consistency, v2 better RIBBON. Captions now describe both explicitly (outfit: long sleeves to wrist, no belt/sash, pencil skirt no slit; ribbon: separate loose ribbon on LEFT wrist only, plain sleeves). Train miss_zit_v3, 1500 steps, same low-VRAM settings as v2 (res 640 + offload), save every 250, test on 1000/1250/1500.
