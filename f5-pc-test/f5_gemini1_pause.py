# F5-TTS-ko with ref_gemini1, generating per sentence / per clause and inserting silence between pieces.
# Run with the same venv as f5_pc_test.py. Reuses work/model.safetensors and work/vocab.txt (created by f5_pc_test.py).
import os, re, time, unicodedata, torch, numpy as np, soundfile as sf
from f5_tts.api import F5TTS
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "work")
ck = os.path.join(W, "model.safetensors"); vp = os.path.join(W, "vocab.txt")
N = lambda s: unicodedata.normalize("NFD", s)
ref = os.path.join(H, "ref_gemini1.wav")
reft = open(os.path.join(H, "ref_gemini1.txt"), encoding="utf8").read().strip()
text = open(os.path.join(H, "gojong_script.txt"), encoding="utf8").read().strip()
dev = "cuda" if torch.cuda.is_available() else "cpu"; print("device", dev, torch.cuda.get_device_name(0) if dev == "cuda" else "")
f = F5TTS(model="F5TTS_v1_Base", ckpt_file=ck, vocab_file=vp, device=dev)

SENT_GAP = 0.6    # seconds of silence after . ? !
COMMA_GAP = 0.3   # seconds of silence after a comma (clause version only)
SR = 24000

def trim(a, thr=0.01, keep=0.04):
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0: return a
    k = int(keep * SR)
    return a[max(idx[0] - k, 0): min(idx[-1] + k + 1, len(a))]

def synth(piece, seed):
    w, sr, _ = f.infer(ref_file=ref, ref_text=N(reft), gen_text=N(piece), file_wave=None,
                       nfe_step=32, seed=seed, speed=1.0, remove_silence=False)
    assert sr == SR
    return trim(np.asarray(w, dtype=np.float32))

sentences = re.split(r"(?<=[.?!])\s+", text)
def build(clause_split):
    out = []
    for si, s in enumerate(sentences):
        pieces = [p for p in re.split(r"(?<=,)\s+", s) if p] if clause_split else [s]
        for pi, p in enumerate(pieces):
            out.append(synth(p, 7))
            last = pi == len(pieces) - 1
            gap = SENT_GAP if last else COMMA_GAP
            out.append(np.zeros(int(gap * SR), dtype=np.float32))
    return np.concatenate(out[:-1])

for name, cs in (("sent", False), ("clause", True)):
    t = time.time(); a = build(cs)
    p = os.path.join(H, f"f5_gemini1_pause_{name}.wav"); sf.write(p, a, SR)
    print(name, "seconds", round(time.time() - t, 1), "duration", round(len(a) / SR, 1), flush=True)
