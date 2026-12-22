"""Paste the REAL pack PNG over the AI-drawn pack in every frame.
Pass 1 tracks the red bag per frame; pass 2 smooths the track per shot (no jitter) and pastes.
Usage: python3 tools/ai/pack_overlay.py raw.mp4 out.mp4 packs/<pack>.png  (init boxes/shot starts set for the ai-demo config)"""
import sys, subprocess, numpy as np
from PIL import Image
from scipy import ndimage
raw, out, packp = sys.argv[1:4]
W, H, fps = 720, 1280, 24
s = 0.9375
init = [(457*s, 405*s, 710*s, 706*s), (258*s, 748*s, 562*s, 1072*s), (273*s, 748*s, 563*s, 1053*s)]
lims = [(0.9, 1.3), (0.85, 1.4), (0.85, 1.4)]
starts = [0, int(6.2*fps+0.5), int(12.4*fps+0.5)]

def frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", raw, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W*H*3)
        if len(b) < W*H*3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)

# pass 1: detect
boxes, shot = [], []
n = 0; bb = None; K = 0
for a in frames():
    for k, st in enumerate(starts):
        if n == st: bb = np.array(init[k], float); ib = bb.copy(); K = k
    m = 35 if K == 0 else 60
    X0, Y0 = int(max(0, bb[0]-m)), int(max(0, bb[1]-m)); X1, Y1 = int(min(W, bb[2]+m)), int(min(H, bb[3]+m))
    sub = a[Y0:Y1, X0:X1].astype(int)
    r = (sub[..., 0] > 140) & (sub[..., 1] < 95) & (sub[..., 2] < 95) & (sub[..., 0]-sub[..., 1] > 70)
    lab, nl = ndimage.label(ndimage.binary_closing(r, iterations=4))
    if nl:
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, nl+1)); r = lab == (int(np.argmax(sz))+1)
    ys, xs = np.where(r)
    if len(xs) > 500:
        nb = np.array([np.percentile(xs, .3)+X0, np.percentile(ys, .3)+Y0, np.percentile(xs, 99.7)+X0, np.percentile(ys, 99.7)+Y0])
        lo, hi = lims[K]; iw, ih = ib[2]-ib[0], ib[3]-ib[1]
        w1 = np.clip(nb[2]-nb[0], iw*lo, iw*hi); h1 = np.clip(nb[3]-nb[1], ih*lo, ih*hi)
        cx, cy = (nb[0]+nb[2])/2, (nb[1]+nb[3])/2
        bb = np.array([cx-w1/2, cy-h1/2, cx+w1/2, cy+h1/2])
    boxes.append([(bb[0]+bb[2])/2, (bb[1]+bb[3])/2, bb[2]-bb[0], bb[3]-bb[1]]); shot.append(K); n += 1
boxes = np.array(boxes); shot = np.array(shot)

# smooth per shot: centre with a wide gaussian, size even smoother (bag size barely changes)
sm = boxes.copy()
for k in range(len(starts)):
    idx = np.where(shot == k)[0]
    for c, sig in ((0, 6), (1, 6), (2, 14), (3, 14)):
        sm[idx, c] = ndimage.gaussian_filter1d(boxes[idx, c], sig, mode="nearest")

# pass 2: paste
pack = Image.open(packp).convert("RGBA")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                        "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for i, a in enumerate(frames()):
    cx, cy, w, h = sm[i]
    hw, hh = w*0.55, h*0.58; cy -= h*0.05
    x0, y0, x1, y1 = [int(round(v)) for v in (cx-hw, cy-hh, cx+hw, cy+hh)]
    im = Image.fromarray(a).convert("RGBA")
    im.alpha_composite(pack.resize((x1-x0, y1-y0), Image.LANCZOS), (x0, y0))
    enc.stdin.write(np.asarray(im.convert("RGB")).tobytes())
enc.stdin.close(); enc.wait()
jit = np.abs(np.diff(sm[:, :2], axis=0)); jit[np.diff(shot) != 0] = 0
print("frames", len(sm), "max in-shot step px/frame", round(float(jit.max()), 2))
