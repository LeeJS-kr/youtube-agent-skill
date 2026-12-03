# v4 checkpoint choice: miss_zit_v4_000001250.safetensors

Sheets: sheet_step1000 / 1250 / 1500 (9 prompts x seeds 11,22; the last 3 prompts have no ribbon wording).
Path: E:\claude 3d\miss-lora\output\miss_zit_v4\miss_zit_v4_000001250.safetensors

Why 1250:
- Face, mask, hair part, dress (mandarin collar, keyhole, no belt, sleeves to wrist) are consistent at 1250 and 1500; 1000 is less stable (back view with a side slit, some pose drift).
- Ribbon: with the ribbon wording it sits on the left wrist; WITHOUT ribbon wording no ribbon appears at all (x_* rows), at all three steps. So the ribbon does not leak into prompts that omit it.
- Head is level in nearly all shots (no more bowed head as in v1 1500).
- 1500 is equally consistent but looks slightly more rigid/overfit (one desk seed leaning on the desk with a short skirt); 1250 keeps more prompt-following with the same identity.
- Earring shape: small round pearl studs on close-ups; not reliably checkable in full-body shots (resolution).
- Caveat: the model still draws a dark room even when asked for no room; scenes_v4 prompts therefore say "plain dark charcoal-gray studio background".
Fallback: 1500.
