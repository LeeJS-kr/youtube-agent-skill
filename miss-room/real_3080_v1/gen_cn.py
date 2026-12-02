import os,sys,time,json,torch
os.environ["HF_HOME"]="E:/claude 3d/imgcache"
from PIL import Image
from diffusers import ZImageControlNetPipeline, ZImageControlNetModel
from diffusers.hooks import apply_group_offloading
from huggingface_hub import hf_hub_download
SCALE=float(os.environ.get("CN_SCALE","0.75"))
cnp=hf_hub_download("alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1","Z-Image-Turbo-Fun-Controlnet-Union-2.1-2602-8steps.safetensors")
cn=ZImageControlNetModel.from_single_file(cnp,torch_dtype=torch.bfloat16)
pipe=ZImageControlNetPipeline.from_pretrained("Tongyi-MAI/Z-Image-Turbo",controlnet=cn,torch_dtype=torch.bfloat16)
dev=torch.device("cuda")
for n in ["transformer","text_encoder","controlnet"]:
    m=getattr(pipe,n,None)
    if m is not None: apply_group_offloading(m,onload_device=dev,offload_device=torch.device("cpu"),offload_type="block_level",num_blocks_per_group=2 if n!="text_encoder" else 4,use_stream=False,low_cpu_mem_usage=True)
pipe.vae.to(dev); pipe.vae.enable_tiling()
BASE=("photorealistic cinematic film still, small old records archive at night; left wall old wooden-framed window with WARM pale amber moonlight (NOT blue); long dark worn wooden desk against that wall under the window; small vintage brass desk lamp with dark shade; aged brown cardboard document box with lift-off lid; thick manila case file, round rubber stamp, thin crimson ribbon; right wall and endless aisle behind: tall old archive shelves packed with aged cardboard boxes, folders and bound papers fading into total darkness; slim elegant Korean woman in a fully covered modest fitted black satin dress with high closed neckline, long sleeves and hem below the knee, no bare shoulders, no cleavage, long black wavy hair, standing still, face mostly in shadow; dust, film grain, muted noir palette with warm amber tones; no text")
OFF=" Desk lamp is switched off, scene lit only by warm amber moonlight, darker but still warm, never blue."
jobs=json.loads(sys.argv[1])
outd=os.environ.get("OUTD","E:/claude 3d/miss-talk-repo/miss-room/real_3080_v1"); os.makedirs(outd,exist_ok=True)
W,H=1344,768
times=[]
for j in jobs:
    depth=Image.open(f"E:/claude 3d/miss-room/work/depth_{j['depth']}.png").convert("RGB").resize((W,H),Image.LANCZOS)
    prompt=BASE+(OFF if j["off"] else "")
    for seed in j["seeds"]:
        t=time.time()
        img=pipe(prompt=prompt,control_image=depth,controlnet_conditioning_scale=SCALE,height=H,width=W,num_inference_steps=9,guidance_scale=0.0,generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        dt=time.time()-t; times.append(dt)
        name=f"{j['name']}_s{seed}.png"; img.save(f"{outd}/{name}"); print(name,round(dt,1),flush=True)
print("AVG",sum(times)/len(times),"PEAKGB",torch.cuda.max_memory_allocated()/1e9)
