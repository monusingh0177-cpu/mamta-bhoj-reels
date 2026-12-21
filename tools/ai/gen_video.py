"""Animate each start frame with Wan 2.2 TI2V-5B (image-to-video, 24 fps, ~5 s, vertical).
Usage: python gen_video.py cfg.json OUTDIR"""
import json, sys, torch
from PIL import Image
from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
from diffusers.utils import export_to_video

cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
MID = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
vae = AutoencoderKLWan.from_pretrained(MID, subfolder="vae", torch_dtype=torch.float32)
pipe = WanImageToVideoPipeline.from_pretrained(MID, vae=vae, torch_dtype=torch.bfloat16).to("cuda")
W, H = 704, 1280
neg = ("static, frozen, blurry, deformed hands, extra fingers, morphing face, distorted text on bag, "
       "changing logo, subtitles, watermark, low quality, jpeg artifacts, crowd, walking backwards")
for i, sh in enumerate(cfg["shots"]):
    img = Image.open(f"{out}/shot{i}_frame.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    frames = pipe(image=img, prompt=cfg["style"] + " " + sh["motion_prompt"], negative_prompt=neg,
                  height=H, width=W, num_frames=121, guidance_scale=5.0, num_inference_steps=40,
                  generator=torch.Generator("cuda").manual_seed(sh.get("video_seed", 7))).frames[0]
    export_to_video(frames, f"{out}/shot{i}.mp4", fps=24)
    print("clip", i, "done", flush=True)
