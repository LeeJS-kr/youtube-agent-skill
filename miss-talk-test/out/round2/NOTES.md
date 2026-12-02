# Round 2 (A1_noveil.jpg + miss_line.wav, 480p int8, 4-step LoRA, seed 42, 848x480, 265 frames)
Prompt: "A calm elegant woman in a bronze lace mask speaks very softly, barely moving her lips, head and body completely still, no gestures, no smiling, neutral calm expression, dim archive at night"
- Yesterday's audio_guidance_scale was already 1 (guidance off; guidance_scale 1 too). Wan2GP rejects audio CFG < 1 ("Audio Guidance must be at least 1"), so CFG could not be lowered. v1/v2 therefore change prompt (and gain) only.
- A1_v1_lowcfg.mp4: new calm prompt, audio_guidance_scale 1, original audio.
- A1_v2_lowcfg_quiet.mp4: new prompt, audio_guidance_scale 1, driving audio = miss_line.wav at -6 dB (ffmpeg volume=-6dB); original audio muxed into final mp4.
- v3 v2v: skipped - this Wan2GP build (v20.30) InfiniteTalk only offers image-start / continue-video; no video-dubbing mode.
- Time: both clips 13m29s total in one queue (model load incl.). Settings in settings/, log in logs/.
