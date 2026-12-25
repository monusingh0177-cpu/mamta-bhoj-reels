import math, subprocess, os, sys, json
CFG = json.load(open(sys.argv[1])); OUT = os.path.abspath(sys.argv[2])
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)  # repo root: characters/, packs/, tools/
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 720, 1280, 25
B = '/usr/share/fonts/truetype/google-fonts/'
if not os.path.exists(B + 'Poppins-Bold.ttf'): B = os.path.join(ROOT, 'fonts') + '/'
FB = ImageFont.truetype(B + 'Poppins-Bold.ttf', 64)
FB2 = ImageFont.truetype(B + 'Poppins-Bold.ttf', 34)
FS = ImageFont.truetype(B + 'Poppins-Bold.ttf', 26)
try:
    FI = ImageFont.truetype(B + 'Lora-Italic-Variable.ttf', 40); FI.set_variation_by_name('Bold Italic')
except Exception:
    FI = FB2
NAVY = (29, 38, 89); GOLD = (243, 200, 98)

def L(p): return Image.open(p).convert('RGBA')
CH = lambda n: L(f'characters/{n}.png')
PK = {k: L(f'packs/mamta-bhoj-{k}.png') for k in ['chakki-atta', 'tandoori-atta', 'maida', 'sooji-rava', 'besan']}
# owner's real 50 kg B2B bags (private: copy from the kit artifact into bags/): pack keys bag-maida, bag-atta, bag-suji, bag-rawa
PK.update({f'bag-{k}': L(f'bags/{k}-50kg.png') for k in ['maida', 'atta', 'suji', 'rawa'] if os.path.exists(f'bags/{k}-50kg.png')})

SCENES = [(c['character'], c['l1'], c['l2'], c['pack'], tuple(c['light']), tuple(c['dark'])) for c in CFG['scenes']]
SD = float(CFG.get('seconds', 2.2))  # seconds per scene
INTRO, OUTRO = 2.0, 3.6

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3

def bg(light, dark):
    im = Image.new('RGB', (W, H), dark)
    d = ImageDraw.Draw(im)
    for r in range(900, 0, -12):
        f = r / 900
        c = tuple(int(light[i] * (1 - f) + dark[i] * f) for i in range(3))
        d.ellipse([W*0.6 - r, H*0.35 - r, W*0.6 + r, H*0.35 + r], fill=c)
    return im

def fit(im, h):
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)

def badge(im):
    d = ImageDraw.Draw(im)
    d.ellipse([28, 28, 138, 138], fill='white', outline=GOLD, width=5)
    d.text((83, 72), 'Mamta', font=ImageFont.truetype(B + 'Poppins-Bold.ttf', 24), fill=(194,84,26), anchor='mm')
    d.text((83, 100), 'BHOJ', font=ImageFont.truetype(B + 'Poppins-Bold.ttf', 16), fill=NAVY, anchor='mm')

def cta(im):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, H - 120, W - 24, H - 30], 24, fill=NAVY)
    d.text((48, H - 104), 'Dealer & Bulk Enquiry', font=FS, fill=GOLD)
    d.text((48, H - 70), 'devmamflourishfoods.com', font=ImageFont.truetype(B + 'Poppins-Bold.ttf', 20), fill='white')
    d.rounded_rectangle([W - 290, H - 110, W - 38, H - 40], 16, fill=(194,84,26))
    d.text((W - 164, H - 75), '79053 77971', font=FB2, fill='white', anchor='mm')

def shadowed(base, img, xy):
    sh = Image.new('RGBA', img.size, (40,15,0,0)); a = img.split()[3].point(lambda v: v * 0.45)
    sh.putalpha(a); sh = sh.filter(ImageFilter.GaussianBlur(14))
    base.alpha_composite(sh, (xy[0], xy[1] + 18)); base.alpha_composite(img, xy)

def fitfont(s, path, size, maxw=W - 64, d=ImageDraw.Draw(Image.new('L', (1, 1)))):
    while size > 20 and d.textlength(s, font=ImageFont.truetype(path, size)) > maxw: size -= 2
    return ImageFont.truetype(path, size)

def fitvar(s, size, maxw=W - 64, d=ImageDraw.Draw(Image.new('L', (1, 1)))):
    while True:
        f = ImageFont.truetype(B + 'Lora-Italic-Variable.ttf', size)
        try: f.set_variation_by_name('Bold Italic')
        except Exception: pass
        if size <= 20 or d.textlength(s, font=f) <= maxw: return f
        size -= 2

def text_center(d, y, s, f, fill, alpha=255):
    d.text((W // 2, y), s, font=f, fill=fill + (alpha,), anchor='mm')

CACHE = {}
def scene_frame(i, t):
    n, l1, l2, pk, light, dark = SCENES[i]
    key = i
    if key not in CACHE:
        c0 = fit(CH(n), 700)
        if c0.width > W - 32: c0 = c0.resize((W - 32, int(c0.height * (W - 32) / c0.width)), Image.LANCZOS)
        CACHE[key] = (bg(light, dark), c0, fit(PK[pk], 500 if pk.startswith('bag-') else 330), (c0.getbbox() or (0, 0, 0, 0))[0])
    b, ch, pack, bx = CACHE[key]
    im = b.convert('RGBA').copy()
    # table
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1000, W, H], fill=tuple(int(c * 0.55) for c in dark) + (255,))
    # character: slide from left + slow zoom
    z = 1 + 0.05 * t / SD
    c2 = ch.resize((int(ch.width * z), int(ch.height * z)), Image.BILINEAR)
    x0 = 16 - int(bx * z) - (c2.width - ch.width) // 2
    x = int(x0 - 300 * (1 - ease(t / 0.45)))
    im.alpha_composite(c2, (x, 1060 - c2.height))
    # pack pop
    s = ease((t - 0.35) / 0.4)
    if s > 0:
        p2 = pack.resize((max(1, int(pack.width * (0.6 + 0.4 * s))), max(1, int(pack.height * (0.6 + 0.4 * s)))), Image.BILINEAR)
        shadowed(im, p2, (W - 30 - p2.width, 1060 - p2.height))
    # text
    d = ImageDraw.Draw(im)
    a1 = int(255 * ease((t - 0.15) / 0.35)); a2 = int(255 * ease((t - 0.4) / 0.35))
    head = (255,255,255) if sum(dark) < 330 else (150,20,40)
    tl = Image.new('RGBA', (W, H)); td = ImageDraw.Draw(tl)
    f1 = fitfont(l1, B + 'Poppins-Bold.ttf', 64)
    fi = fitvar(l2, 40, W - 124)
    td.text((W // 2 + 3, 183), l1, font=f1, fill=(0,0,0,int(a1*0.25)), anchor='mm')
    td.text((W // 2, 180), l1, font=f1, fill=(255,255,255,a1) if sum(dark) < 330 else (130,20,40,a1), anchor='mm')
    yy = 262 + int(20 * (1 - ease((t - 0.4) / 0.35)))
    pw = td.textlength(l2, font=fi) + 60
    td.rounded_rectangle([W//2 - pw/2, yy - 38, W//2 + pw/2, yy + 38], 38, fill=NAVY + (a2,))
    td.text((W // 2, yy), l2, font=fi, fill=GOLD + (a2,), anchor='mm')
    im.alpha_composite(tl)
    badge(im); cta(im)
    return im.convert('RGB')

def intro_frame(t):
    im = bg((255,244,214), (201,122,28)).convert('RGBA'); d = ImageDraw.Draw(im)
    a = int(255 * ease(t / 0.6))
    text_center(d, 470, CFG['intro'][0], fitfont(CFG['intro'][0], B + 'Poppins-Bold.ttf', int(80 + 10 * ease(t / 0.6))), (150,20,40), a)
    text_center(d, 560, CFG['intro'][1], fitvar(CFG['intro'][1], 40), NAVY, int(255 * ease((t - 0.5) / 0.5)))
    text_center(d, 660, CFG['intro'][2], fitfont(CFG['intro'][2], B + 'Poppins-Bold.ttf', 34), (90,40,10), int(255 * ease((t - 0.9) / 0.5)))
    # all characters peeking in a row
    names = [s[0] for s in SCENES]
    for k, n in enumerate(names):
        if k not in CACHE.setdefault('mini', {}): CACHE['mini'][k] = fit(CH(n), 300 if len(names) > 6 else 420)
        c = CACHE['mini'][k]
        s = ease((t - 0.2 - k * 0.07) / 0.4)
        if s > 0:
            x = int(16 + k * (W - 32 - c.width) / (len(names) - 1)) if len(names) > 1 else (W - c.width) // 2
            im.alpha_composite(c, (x, int(H - 130 - c.height + (1 - s) * 300)))
    badge(im); cta(im)
    return im.convert('RGB')

def outro_frame(t):
    im = bg((80,100,190), NAVY).convert('RGBA'); d = ImageDraw.Draw(im)
    a = int(255 * ease(t / 0.5))
    text_center(d, 230, CFG['outro'][0], fitfont(CFG['outro'][0], B + 'Poppins-Bold.ttf', 64), (255,255,255), a)
    text_center(d, 310, CFG['outro'][1], fitvar(CFG['outro'][1], 40), GOLD, int(255 * ease((t - 0.3) / 0.5)))
    keys = ['chakki-atta', 'tandoori-atta', 'maida', 'sooji-rava', 'besan']
    pos = [(20, 430), (250, 400), (480, 430), (130, 640), (370, 640)]
    used = [sc[3] for sc in SCENES]; b2b = any(u.startswith('bag-') for u in used); ph = 240
    if b2b:  # B2B reel: only the 50 kg bags
        keys = [q for q in ['bag-maida', 'bag-atta', 'bag-suji', 'bag-rawa'] if q in PK]; pos = [(110, 410), (370, 410), (110, 670), (370, 670)]; ph = 250
    elif 'besan' not in used:  # besan pack only on besan days (owner, 25 Dec 2026)
        keys.remove('besan'); pos = [(110, 400), (370, 400), (110, 650), (370, 650)]
    for k, (key, (x, y)) in enumerate(zip(keys, pos)):
        s = ease((t - 0.3 - k * 0.15) / 0.4)
        if s > 0:
            p = fit(PK[key], int(ph * (0.6 + 0.4 * s)))
            shadowed(im, p, (x + (240 - p.width) // 2, y + (ph - p.height)))
    d = ImageDraw.Draw(im)
    text_center(d, 960, 'ISO 9001:2015  |  FSSAI licensed', FS, (255,255,255), int(255 * ease((t - 1.2) / 0.5)))
    text_center(d, 1020, ('50 kg bulk packs' if b2b else '500 g · 1 kg · 2 kg · 5 kg  |  26 kg · 50 kg bulk'), ImageFont.truetype(B + 'Poppins-Bold.ttf', 22), GOLD, int(255 * ease((t - 1.5) / 0.5)))
    badge(im); cta(im)
    return im.convert('RGB')

import tempfile; TMP = tempfile.mkdtemp(prefix='reel_')
os.makedirs(os.path.join(TMP, 'frames'), exist_ok=True)
ff = subprocess.Popen(['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
    '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest', '-an',
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(TMP, '_v.mp4')],
    stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
def emit(fr): ff.stdin.write(fr.tobytes())
for f in range(int(INTRO * FPS)): emit(intro_frame(f / FPS))
for i in range(len(SCENES)):
    for f in range(int(SD * FPS)):
        fr = scene_frame(i, f / FPS); emit(fr)
        if f == int(SD * FPS) - 1: fr.save(os.path.join(TMP, f'frames/s{i:02d}.jpg'))
for f in range(int(OUTRO * FPS)):
    fr = outro_frame(f / FPS); emit(fr)
fr.save(os.path.join(TMP, 'frames/outro.jpg'))
ff.stdin.close(); ff.wait()
total = INTRO + SD * len(SCENES) + OUTRO
subprocess.run(['python3', os.path.join(ROOT, 'tools', 'music.py'), str(total), str(CFG.get('music_seed', 1)), os.path.join(TMP, '_m.wav')], check=True)
subprocess.run(['ffmpeg', '-y', '-i', os.path.join(TMP, '_v.mp4'), '-i', os.path.join(TMP, '_m.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], check=True, stderr=subprocess.DEVNULL)
intro_frame(1.9).save(OUT.rsplit('.', 1)[0] + '_cover.jpg', quality=90)
print('done', OUT, round(total, 1), 's')
