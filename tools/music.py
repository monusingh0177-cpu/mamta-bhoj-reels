# Original procedural "desi kitchen" background music — no samples, no copyright.
# python3 music.py <seconds> <seed> out.wav
import sys, wave, numpy as np
SR = 44100
dur = float(sys.argv[1]); seed = int(sys.argv[2]); out = sys.argv[3]
rng = np.random.default_rng(seed)
bpm = float(rng.choice([96, 104, 112, 120]))
beat = 60 / bpm
root = 220 * 2 ** (int(rng.choice([0, 2, 3, 5, 7])) / 12)   # A, B, C, D, E
SCALE = [0, 2, 4, 7, 9, 12, 14, 16]                           # major pentatonic (Bhupali feel)
N = int(dur * SR) + SR
mix = np.zeros(N)
t_all = np.arange(N) / SR

def add(sig, start):
    i = int(start * SR); j = min(N, i + len(sig))
    if i < N: mix[i:j] += sig[: j - i]

def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)

# tanpura-ish drone (Sa + Pa)
for f, g in [(root / 2, .05), (root * 3 / 4, .035), (root, .03)]:
    mix += g * np.sin(2 * np.pi * f * t_all + .3 * np.sin(2 * np.pi * .2 * t_all)) * (1 + .3 * np.sin(2 * np.pi * .5 * t_all))

# dholak: dha (low, pitch drop) + na (high slap) + shaker
def dha():
    n = int(.35 * SR); t = np.arange(n) / SR
    f = 90 + 70 * np.exp(-t * 25)
    return .55 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .12)
def na():
    n = int(.15 * SR); t = np.arange(n) / SR
    return .22 * (np.sin(2 * np.pi * 520 * t) * .6 + rng.standard_normal(n) * .4) * env(n, .001, .04)
def shk():
    n = int(.06 * SR)
    return .06 * rng.standard_normal(n) * env(n, .001, .015)
PAT = rng.choice([
    'D.n.D.nnD.n.D.n.', 'D..nD.n.D..nD.nn', 'D.nnD.n.D.nnDnn.'])
step = beat / 4
nsteps = int(dur / step)
for s in range(nsteps):
    c = PAT[s % 16]
    if c == 'D': add(dha(), s * step)
    if c == 'n': add(na(), s * step)
    add(shk() * (1.4 if s % 2 else .7), s * step)

# bansuri-like lead: sine + breath noise + vibrato, phrases of 2 bars, rests between
def flute(freq, length):
    n = int(length * SR); t = np.arange(n) / SR
    vib = 1 + .006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / .25)
    ph = 2 * np.pi * np.cumsum(freq * vib) / SR
    s = np.sin(ph) + .25 * np.sin(2 * ph) + .08 * np.sin(3 * ph)
    breath = rng.standard_normal(n) * .05
    a = np.minimum(1, t / .05) * np.minimum(1, (length - t) / .08).clip(0)
    return .16 * (s + breath) * a
motif = [int(x) for x in rng.integers(0, len(SCALE), 8)]
tpos = 2 * beat * 4 / 4  # start after 2 beats
bar = beat * 4
p = 0
while tpos < dur - bar:
    RH = [[1, .5, .5, 1, 1], [.5, .5, 1, .5, .5, 1], [1.5, .5, 1, 1], [.5, .5, .5, .5, 2]]; rhythm = RH[int(rng.integers(0, len(RH)))]
    for k, r in enumerate(rhythm):
        deg = motif[(k + p) % len(motif)] if rng.random() < .75 else int(rng.integers(0, len(SCALE)))
        f = root * 2 ** (SCALE[deg] / 12)
        add(flute(f, r * beat * .95), tpos)
        tpos += r * beat
    tpos += beat * float(rng.choice([0, 1, 2]))
    p += 1
    if p % 4 == 0: motif = [int(x) for x in rng.integers(0, len(SCALE), 8)]

# simple room echo
d = int(.18 * SR); mix[d:] += .25 * mix[:-d]
mix = mix[: int(dur * SR)]
fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
mix[: int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR))
mix = mix / (np.abs(mix).max() + 1e-9) * .85
st = np.stack([mix, np.roll(mix, 220)], 1)
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('music', out, 'bpm', bpm)
