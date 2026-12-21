#!/usr/bin/env python3
"""Mamta Bhoj reel finisher: takes a raw AI video take (9:16) and adds
brand badge (top-right), hook text, AI label and a branded end card.
Usage: python3 tools/finish_reel.py raw.mp4 config.json out.mp4
config: {"hook": ["line1","line2"], "hook_until": 3.0,
         "end_title": "...", "end_sub": "...", "points": ["..",".."],
         "packs": ["chakki-atta","tandoori-atta",...], "end_seconds": 3.5,
         "music_seed": 123}
"""
import json, math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOLD = os.path.join(ROOT, "fonts", "Poppins-Bold.ttf")
ITAL = os.path.join(ROOT, "fonts", "Lora-Italic-Variable.ttf")
W, H = 720, 1280
MAROON, GOLD, CREAM = (140, 22, 30), (245, 190, 40), (255, 246, 225)
PHONE = "+91 79053 77971"


def font(p, s):
    return ImageFont.truetype(p, s)


def fit(draw, text, path, size, maxw):
    while size > 18:
        f = font(path, size)
        if draw.textlength(text, font=f) <= maxw:
            return f
        size -= 2
    return font(path, size)


def wheat(d, cx, cy, h, col, sx=1):
    """simple wheat ear: stem + paired grains"""
    d.line([(cx, cy + h // 2), (cx + sx * h // 6, cy - h // 2)], fill=col, width=max(2, h // 22))
    for i in range(5):
        t = i / 5
        x = cx + sx * (h // 6) * t
        y = cy + h // 2 - h * 0.85 * t - h * 0.12
        gw, gh = h // 7, h // 4
        d.ellipse([x - gw - 2, y - gh // 2, x - 2, y + gh // 2], fill=col)
        d.ellipse([x + 2, y - gh // 2, x + gw + 2, y + gh // 2], fill=col)
    d.ellipse([cx + sx * h // 6 - h // 14, cy - h // 2 - h // 5, cx + sx * h // 6 + h // 14, cy - h // 2], fill=col)


def badge(size=190):
    """Own Mamta Bhoj badge: maroon disc, gold ring, wheat ears, bold name."""
    S = size * 3
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([12, 20, S - 4, S - 4], fill=(0, 0, 0, 90))          # shadow
    d.ellipse([0, 0, S - 16, S - 16], fill=GOLD)
    d.ellipse([22, 22, S - 38, S - 38], fill=MAROON)
    d.ellipse([40, 40, S - 56, S - 56], outline=GOLD, width=6)
    c = (S - 16) // 2
    wheat(d, c, c - 172, 120, GOLD, sx=0)
    wheat(d, c - 70, c - 160, 100, GOLD, sx=-1)
    wheat(d, c + 70, c - 160, 100, GOLD, sx=1)
    f1 = fit(d, "MAMTA", BOLD, 160, S - 150)
    d.text((c, c - 10), "MAMTA", font=f1, fill=(255, 255, 255), anchor="mm")
    d.text((c, c + 140), "BHOJ", font=f1, fill=GOLD, anchor="mm")
    f3 = font(BOLD, 34)
    d.text((c, c + 222), "KANPUR", font=f3, fill=CREAM, anchor="mm")
    return im.resize((size, size), Image.LANCZOS)


def text_panel(lines, y_center):
    """semi-dark rounded band with bold white/gold lines, fully inside frame"""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    maxw = W - 2 * 70
    fs = [fit(d, l, BOLD, 50 if i == 0 else 42, maxw) for i, l in enumerate(lines)]
    hs = [f.size + 16 for f in fs]
    total = sum(hs) + 40
    top = y_center - total // 2
    d.rounded_rectangle([40, top, W - 40, top + total], radius=28, fill=(40, 10, 10, 185))
    d.rounded_rectangle([40, top, W - 40, top + total], radius=28, outline=GOLD + (255,), width=4)
    y = top + 20
    for i, (l, f, h) in enumerate(zip(lines, fs, hs)):
        d.text((W // 2, y + h // 2), l, font=f, fill=(255, 255, 255) if i == 0 else GOLD, anchor="mm")
        y += h
    return im


def end_card(cfg, bdg):
    im = Image.new("RGB", (W, H))
    px = im.load()
    for y in range(H):
        t = y / H
        r = int(255 - 25 * t); g = int(236 - 70 * t); b = int(196 - 120 * t)
        for x in range(W):
            px[x, y] = (r, g, b)
    im = im.convert("RGBA")
    d = ImageDraw.Draw(im)
    im.alpha_composite(bdg, (W - bdg.width - 24, 24))
    ft = fit(d, cfg["end_title"], BOLD, 60, W - 80)
    d.text((W // 2, 270), cfg["end_title"], font=ft, fill=MAROON, anchor="mm")
    fsub = fit(d, cfg["end_sub"], ITAL, 38, W - 80)
    d.text((W // 2, 335), cfg["end_sub"], font=fsub, fill=(60, 30, 20), anchor="mm")
    # packs row
    packs = cfg["packs"]
    n = len(packs); slot = (W - 60) // n
    for i, p in enumerate(packs):
        pk = Image.open(os.path.join(ROOT, "packs", f"mamta-bhoj-{p}.png")).convert("RGBA")
        ph = 250 if n <= 3 else 230
        pk = pk.resize((int(pk.width * ph / pk.height), ph), Image.LANCZOS)
        if pk.width > slot - 8:
            pk = pk.resize((slot - 8, int(pk.height * (slot - 8) / pk.width)), Image.LANCZOS)
        x = 30 + i * slot + (slot - pk.width) // 2
        im.alpha_composite(pk, (x, 400 + (250 - pk.height)))
    # trust points
    y = 720
    fp = font(BOLD, 34)
    for pt in cfg["points"]:
        f = fit(d, pt, BOLD, 34, W - 170)
        d.ellipse([70, y - 20, 110, y + 20], fill=(30, 140, 60))
        d.line([(80, y), (88, y + 9), (101, y - 9)], fill=(255, 255, 255), width=6)
        d.text((128, y), pt, font=f, fill=(50, 25, 15), anchor="lm")
        y += 66
    # CTA
    top = 1010
    d.rounded_rectangle([50, top, W - 50, top + 150], radius=36, fill=(30, 140, 60))
    fc = fit(d, "Order ke liye WhatsApp karein", BOLD, 40, W - 140)
    d.text((W // 2, top + 48), "Order ke liye WhatsApp karein", font=fc, fill=(255, 255, 255), anchor="mm")
    fn = font(BOLD, 56)
    d.text((W // 2, top + 105), PHONE, font=fn, fill=(255, 255, 255), anchor="mm")
    fs = font(BOLD, 24)
    d.text((W // 2, 1215), "www.devmamflourishfoods.com  |  @mamtabhoj.official", font=fs, fill=(90, 40, 20), anchor="mm")
    return im.convert("RGB")


def logo_card(path, maxw=200, maxh=150, pad=12):
    """Original Mamta Bhoj logo (from the website) on a soft white rounded card."""
    lg = Image.open(path).convert("RGBA")
    bb = lg.getbbox()
    if bb:
        lg = lg.crop(bb)
    sc = min(maxw / lg.width, maxh / lg.height)
    lg = lg.resize((max(1, int(lg.width * sc)), max(1, int(lg.height * sc))), Image.LANCZOS)
    card = Image.new("RGBA", (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, card.width - 1, card.height - 1], radius=22, fill=(255, 255, 255, 235))
    card.alpha_composite(lg, (pad, pad))
    return card


def main(raw, cfgp, out):
    cfg = json.load(open(cfgp))
    tmp = tempfile.mkdtemp()
    if cfg.get("logo") and os.path.exists(cfg["logo"]):
        bdg = logo_card(cfg["logo"])
    else:
        bdg = badge(180)
    # overlay layers
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ov.alpha_composite(bdg, (W - bdg.width - 22, 22))
    fl = font(BOLD, 20)
    ImageDraw.Draw(ov).text((24, H - 30), "AI-generated visuals", font=fl, fill=(255, 255, 255, 170), anchor="lm")
    ov.save(f"{tmp}/badge.png")
    text_panel(cfg["hook"], cfg.get("hook_y", 1060)).save(f"{tmp}/hook.png")
    end_card(cfg, bdg).save(f"{tmp}/end.png")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", raw]).decode())
    es = cfg.get("end_seconds", 3.5)
    hu = cfg.get("hook_until", 3.0)
    total = dur + es
    subprocess.check_call([sys.executable, os.path.join(ROOT, "tools", "music.py"), str(total),
                           str(cfg.get("music_seed", 7)), f"{tmp}/music.wav"])
    fc = (
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=24[v0];"
        f"[v0][1:v]overlay=0:0[v1];"
        f"[2:v]format=rgba,fade=t=in:st=0.3:d=0.4:alpha=1,fade=t=out:st={hu-0.4}:d=0.4:alpha=1[hk];"
        f"[v1][hk]overlay=0:0:enable='between(t,0,{hu})'[v2];"
        f"[3:v]scale={W}:{H},setsar=1,fps=24,trim=duration={es},fade=t=in:st=0:d=0.4[ve];"
        f"[v2][ve]concat=n=2:v=1:a=0,format=yuv420p[v];"
        + (f"[4:a]volume=0.22[m];[5:a]aresample=48000,apad,atrim=duration={total},volume=1.0[vo];"
           f"[m][vo]amix=inputs=2:normalize=0:duration=first,afade=t=out:st={total-1}:d=1[a]"
           if cfg.get("voice") else f"[4:a]volume=0.9,afade=t=out:st={total-1}:d=1[a]")
    )
    voice_in = ["-i", cfg["voice"]] if cfg.get("voice") else []
    subprocess.check_call(["ffmpeg", "-loglevel", "error", "-y", "-i", raw,
                           "-loop", "1", "-t", str(dur), "-i", f"{tmp}/badge.png",
                           "-loop", "1", "-t", str(hu), "-i", f"{tmp}/hook.png",
                           "-loop", "1", "-t", str(es), "-i", f"{tmp}/end.png",
                           "-i", f"{tmp}/music.wav", *voice_in,
                           "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "24",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out])
    cover = out[:-4] + "_cover.jpg"
    subprocess.check_call(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(cfg.get("cover_t", 6.5)),
                           "-i", out, "-frames:v", "1", "-q:v", "2", cover])
    print(out, cover)


if __name__ == "__main__":
    main(*sys.argv[1:4])
