"""Start frame per shot with Qwen-Image-Edit-2509, keeping the REAL Mamta Bhoj pack.
The real pack PNG is placed on a plain canvas where it should appear; the model builds
the scene and the person around it.  Usage: python gen_frames.py cfg.json OUTDIR"""
import json, os, sys, torch
from PIL import Image
from diffusers import QwenImageEditPlusPipeline

cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CW, CH = 768, 1344
pipe = QwenImageEditPlusPipeline.from_pretrained("Qwen/Qwen-Image-Edit-2509", torch_dtype=torch.bfloat16).to("cuda")
neg = ("blurry, deformed hands, extra fingers, distorted text, changed logo, wrong label, watermark, "
       "other brand names, price tags, cartoon, illustration")
for i, sh in enumerate(cfg["shots"]):
    pack = Image.open(os.path.join(ROOT, "packs", f"mamta-bhoj-{sh['pack']}.png")).convert("RGBA")
    x, y, w = sh["pack_box"]
    pk = pack.resize((w, int(pack.height * w / pack.width)), Image.LANCZOS)
    canvas = Image.new("RGBA", (CW, CH), (215, 205, 190, 255))
    canvas.alpha_composite(pk, (x, y))
    canvas = canvas.convert("RGB"); canvas.save(f"{out}/shot{i}_input.jpg")
    prompt = (cfg["style"] + " " + sh["frame_prompt"] +
              " Keep the flour bag exactly as in the input image: same design, colours, logo, text and size; "
              "it must stay fully visible and sharp.")
    best = None
    for seed in sh.get("seeds", [11]):
        img = pipe(image=[canvas], prompt=prompt, negative_prompt=neg, true_cfg_scale=4.0,
                   num_inference_steps=40, height=CH, width=CW,
                   generator=torch.Generator("cuda").manual_seed(seed)).images[0]
        img.save(f"{out}/shot{i}_frame_s{seed}.jpg", quality=92)
        best = best or img
    best.save(f"{out}/shot{i}_frame.jpg", quality=92)
    print("frame", i, "done", flush=True)
