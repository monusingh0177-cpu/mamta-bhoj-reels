"""Hindi voiceover with AI4Bharat Indic Parler-TTS; voice chosen per character
(cfg["voice_desc"]). Lines are placed at their start times into one track.
Usage: python gen_voice.py cfg.json OUTDIR"""
import json, sys, numpy as np, soundfile as sf, torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
MID = "ai4bharat/indic-parler-tts"
model = ParlerTTSForConditionalGeneration.from_pretrained(MID).to("cuda")
tok = AutoTokenizer.from_pretrained(MID)
dtok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
sr = model.config.sampling_rate
total = cfg["total_seconds"]
track = np.zeros(int(sr * (total + 2)), dtype=np.float32)
prev_end = 0.0
for j, ln in enumerate(cfg["voice"]):
    d = dtok(cfg["voice_desc"], return_tensors="pt").to("cuda")
    p = tok(ln["text"], return_tensors="pt").to("cuda")
    best = None
    for seed in (1, 2, 3):
        torch.manual_seed(seed)
        g = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                           prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
        a = g.cpu().numpy().squeeze().astype(np.float32)
        nz = np.where(np.abs(a) > 0.01)[0]
        a = a[max(0, nz[0] - 800): nz[-1] + 1600] if len(nz) else a
        sf.write(f"{out}/voice_line{j}_s{seed}.wav", a, sr)
        # prefer a take that fits the slot (shortest plausible one)
        if best is None or abs(len(a) / sr - ln.get("max", 4.5)) < abs(len(best) / sr - ln.get("max", 4.5)):
            best = a
    a = best / (np.abs(best).max() + 1e-6) * 0.9
    start = max(ln["at"], prev_end + 0.15)
    s0 = int(start * sr)
    track[s0:s0 + len(a)] += a[: len(track) - s0]
    prev_end = start + len(a) / sr
    print(f"line {j}: {start:.2f}-{prev_end:.2f}s", flush=True)
sf.write(f"{out}/voice.wav", track[: int(sr * total)], sr)
