# Batch F5 for Day 29: one continuous take per text in day29/*.txt -> day29/<slug>.wav (model loaded once)
import os,sys,json,time,unicodedata,glob,torch
from huggingface_hub import hf_hub_download
from safetensors.torch import save_file
from f5_tts.api import F5TTS
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(H,"work"); os.makedirs(W,exist_ok=True)
ck=os.path.join(W,"model.safetensors"); vp=os.path.join(W,"vocab.txt")
if not os.path.exists(ck):
    b=hf_hub_download("team-lucid/F5-TTS-ko","pytorch_model.bin"); v=hf_hub_download("team-lucid/F5-TTS-ko","vocab.json")
    sd=torch.load(b,map_location="cpu",weights_only=True); save_file({k:t.contiguous() for k,t in sd.items()},ck)
    vv=json.load(open(v,encoding="utf8")); inv=sorted(vv.items(),key=lambda x:x[1]); open(vp,"w",encoding="utf8").write("\n".join(k for k,_ in inv)+"\n")
N=lambda s:unicodedata.normalize("NFD",s)
ref=os.path.join(H,"ref_gemini1.wav"); reft=open(os.path.join(H,"ref_gemini1.txt"),encoding="utf8").read().strip()
dev="cuda" if torch.cuda.is_available() else "cpu"; print("device",dev)
f=F5TTS(model="F5TTS_v1_Base",ckpt_file=ck,vocab_file=vp,device=dev)
for p in sorted(glob.glob(os.path.join(H,"pausetest","*.txt"))):
    out=p[:-4]+".wav"
    if os.path.exists(out): continue
    t=time.time(); text=open(p,encoding="utf8").read().strip()
    f.infer(ref_file=ref,ref_text=N(reft),gen_text=N(text),file_wave=out,nfe_step=32,seed=7,speed=1.0,remove_silence=False)
    print(os.path.basename(out),round(time.time()-t,1),"s",flush=True)
