"""Soundtrack for ep60 (Christmas morning, batteries not included). Original bouncy toy-box tune in G major at 128 bpm: music-box celesta melody, sleigh-bell shaker and a plucked bass. s0: cheerful intro, dead 'click... click' at 0.9 s and a deflating slide; s1: one 'shhk-CLICK' plus rising chime per stolen battery (0.5, 1.5, 2.5 s), the clock tick stops at 1.5 s; s2: battery click at 0.4 s, record-scratch as the Santa music dies, revving VROOM at 1.3 s, wind-down and 'pfft' at 2.0 s, sad three-note trombone; s3: zip at 0.3 s, ta-da chord at 1.05 s, four quick clicks from 1.4 s, ZOOM engine and the tune back at full tilt from 2.0 s; warm sleigh-bell reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep60")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(60)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def celesta(f, d=0.5):
    t = env(d); s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 15)
    return s * np.exp(-t * 6) * (1 - np.exp(-t * 900))
def pluck(f, d=0.3, dec=10):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .45), (3, .2)))
    return s * np.exp(-t * dec) * (1 - np.exp(-t * 500))
def shaker(d=0.08):
    t = env(d); s = rng.normal(size=len(t)); s = s - lp(s, 4); return s * np.exp(-t * 45)
def click():
    t = env(0.06); return (rng.normal(size=len(t)) * 0.5 + np.sin(2 * np.pi * 2400 * t)) * np.exp(-t * 120)
def slide(f0, f1, d, h=0.3):
    t = env(d); f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + h * np.sin(2 * ph)) * np.sin(np.pi * t / d)
def engine(d, f0, f1):
    t = env(d); f = np.linspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph) * 0.3 + lp(rng.normal(size=len(t)), 5) * 0.3
    return s * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1)
def scratch():
    t = env(0.35); f = 300 + 900 * np.abs(np.sin(2 * np.pi * 6 * t)); return lp(rng.normal(size=len(t)), 3) * 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4)
def trombone(f, d=0.45):
    t = env(d); fm = f * (1 - 0.03 * np.sin(2 * np.pi * 5 * t)); ph = 2 * np.pi * np.cumsum(fm) / SR
    return (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.minimum(1, t / 0.04) * np.exp(-t * 1.5)
def tick(): t = env(0.03); return np.sin(2 * np.pi * 3000 * t) * np.exp(-t * 200)

S = [0.0, 3.8, 8.2, 12.6, 16.6]
G, Em, Cm, D = 98.0, 82.41, 65.41, 73.42
PROG = [(G, [392.0, 493.88, 587.33]), (Em, [329.63, 392.0, 493.88]), (Cm, [329.63, 392.0, 523.25]), (D, [369.99, 440.0, 587.33])]
MEL = [783.99, 0, 987.77, 0, 880.0, 783.99, 659.25, 0, 739.99, 0, 880.0, 0, 783.99, 0, 0, 0,
       659.25, 739.99, 783.99, 0, 987.77, 0, 1174.66, 0, 1046.5, 987.77, 880.0, 0, 783.99, 0, 0, 0]
def tune(t0, t1, beat=0.46875, g=1.0, mel=True, c0=0):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 4 + c0) % 4]; b = k % 4
        add(t, pluck(root * (1, 2, 1.5, 2)[b], 0.35, 9), 0.35 * g)
        if b in (1, 3):
            for j, f in enumerate(ch): add(t + j * 0.012, pluck(f, 0.25, 14), 0.05 * g)
        add(t, shaker(), 0.05 * g); add(t + beat / 2, shaker(0.05), 0.035 * g)
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 32]
                if m: add(t + h * beat / 2, celesta(m, 0.45), 0.1 * g)
        k += 1; t += beat
# s0
tune(0.0, 0.9, g=0.9)
for i in range(4): add(0.9 + i * 0.28, click(), 0.25)
add(1.3, slide(440, 260, 0.6), 0.07)
tune(2.0, S[1], g=0.5, mel=False, c0=1)
for i in range(5): add(0.0 + i * 0.5, tick(), 0.05)
# s1: battery raids
tune(S[1], S[2], g=0.6, mel=False)
for i in range(3): add(S[1] + i * 0.5, tick(), 0.05)
for i, (tt, f) in enumerate(((0.5, 587.33), (1.5, 783.99), (2.5, 987.77))):
    add(S[1] + tt, slide(300, 1200, 0.25), 0.04); add(S[1] + tt + 0.5, click(), 0.35); add(S[1] + tt + 0.5, celesta(f * 2, 0.5), 0.14)
add(S[1] + 3.1, celesta(1174.66, 0.4), 0.06); add(S[1] + 3.25, celesta(1567.98, 0.6), 0.07)
# s2: santa dies, vroom, pfft
tune(S[2], S[2] + 0.45, g=0.6, mel=True)
add(S[2] + 0.45, scratch(), 0.4)
add(S[2] + 0.9, click(), 0.35); add(S[2] + 0.9, celesta(1567.98, 0.4), 0.12)
add(S[2] + 1.3, engine(0.7, 70, 160), 0.12)
add(S[2] + 2.0, engine(0.4, 120, 30), 0.1)
add(S[2] + 2.05, lp(rng.normal(size=int(SR * 0.4)), 20) * np.exp(-env(0.4) * 8) * 2, 0.15)
for i, f in enumerate((233.08, 220.0, 207.65)): add(S[2] + 2.6 + i * 0.4, trombone(f, 0.45 if i < 2 else 0.9), 0.12)
# s3: handbag fix
add(S[3] + 0.3, lp(rng.normal(size=int(SR * 0.3)), 2) * np.abs(np.sin(2 * np.pi * 40 * env(0.3))), 0.08)
for f in (392.0, 493.88, 587.33, 783.99): add(S[3] + 1.05, celesta(f * 2, 1.0), 0.07); add(S[3] + 1.05, pluck(f / 2, 1.0, 3), 0.06)
for i in range(4): add(S[3] + 1.85 + i * 0.12, click(), 0.25)
add(S[3] + 2.0, engine(2.0, 140, 190), 0.06)
tune(S[3] + 2.0, S[4], beat=0.36, g=0.85)
# end card
for f in (98.0, 196.0, 392.0, 493.88, 587.33, 783.99): add(S[4], pluck(f, 2.4, 1.8), 0.12)
tune(S[4] + 0.47, T, g=0.85)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep60.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
