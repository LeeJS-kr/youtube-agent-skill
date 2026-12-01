# Lengthen the natural pauses of a one-pass F5 take (no re-generation, no chopping of the speech).
# Input: f5_gemini1_1.wav (made by f5_gemini1_test.py). Existing near-silent gaps are found and extra silence
# is inserted at the middle of each gap, so intonation across sentences stays exactly as F5 produced it.
import os, sys, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(H, "f5_gemini1_1.wav")
DST = os.path.join(H, "f5_gemini1_stretch.wav")
THR = 0.008        # frame RMS below this = silence
MIN_COMMA = 0.12   # gaps shorter than this are left alone (inside words)
MIN_SENT = 0.50    # gaps at least this long are treated as sentence ends
ADD_COMMA = 0.20   # extra seconds added to comma-length gaps
ADD_SENT = 0.35    # extra seconds added to sentence-length gaps
if len(sys.argv) >= 3:   # usage: python f5_gemini1_stretch.py ADD_COMMA ADD_SENT [SRC_WAV_NAME]
    ADD_COMMA, ADD_SENT = float(sys.argv[1]), float(sys.argv[2])
    tag = ""
    if len(sys.argv) == 5: MIN_SENT = float(sys.argv[4])   # natural sentence gaps get shorter at faster speed
    if len(sys.argv) >= 4:
        SRC = os.path.join(H, sys.argv[3]); tag = "_" + os.path.splitext(sys.argv[3])[0].replace("f5_gemini1_", "")
    DST = os.path.join(H, f"f5_gemini1_stretch{tag}_{int(round(ADD_COMMA*100))}_{int(round(ADD_SENT*100))}.wav")
a, sr = sf.read(SRC, dtype="float32"); fr = int(0.01 * sr); n = len(a) // fr
rms = np.sqrt((a[: n * fr].reshape(n, fr) ** 2).mean(1)); sil = rms < THR
gaps = []; i = 0
while i < n:
    if sil[i]:
        j = i
        while j < n and sil[j]: j += 1
        gaps.append((i, j)); i = j
    else: i += 1
out = []; pos = 0; nc = ns = 0
for s, e in gaps:
    if s == 0 or e >= n: continue          # leave leading / trailing silence alone
    dur = (e - s) * 0.01
    add = ADD_SENT if dur >= MIN_SENT else ADD_COMMA if dur >= MIN_COMMA else 0
    if not add: continue
    mid = ((s + e) // 2) * fr
    out.append(a[pos:mid]); out.append(np.zeros(int(add * sr), dtype=np.float32)); pos = mid
    if add == ADD_SENT: ns += 1
    else: nc += 1
out.append(a[pos:]); r = np.concatenate(out); sf.write(DST, r, sr)
print("comma gaps", nc, "sentence gaps", ns, "duration", round(len(a) / sr, 1), "->", round(len(r) / sr, 1))
