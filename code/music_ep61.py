"""Soundtrack for ep61 (automatic car wash, the indoor umbrella). Original bubbly funk tune in F major at 120 bpm: plucky bass, organ stabs, bubble-pop percussion and a whistled melody. s0: easy cruising groove, motor whirr as the brushes start at 2.8 s; s1: wet SPLOOSH hits at 0.5/1.1/1.7 s (+0.45 s flight), three button clicks loop from 2.1 s, tension rises; s2: hissing rinse spray throughout, splashes, panicky fast bubble pops, cartoon alarm at 1.3 s; s3: whoosh of the thrown umbrella at 0.35 s, FWUMP + ta-da at 0.95 s, the groove returns relaxed, sparkle chimes at 2.8 s; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep61")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(61)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def pluck(f, d=0.3, dec=10):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .5), (3, .25)))
    return s * np.exp(-t * dec) * (1 - np.exp(-t * 500))
def organ(f, d=0.2):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .6), (4, .3)))
    return s * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.03)
def whistle(f, d=0.3):
    t = env(d); ph = 2 * np.pi * np.cumsum(f * (1 + 0.006 * np.sin(2 * np.pi * 6 * t))) / SR
    return np.sin(ph) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.05)
def bubble(f0=600, d=0.08):
    t = env(d); f = f0 * (1 + 3 * t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)
def hat(d=0.05):
    t = env(d); s = rng.normal(size=len(t)); s = s - lp(s, 4); return s * np.exp(-t * 60)
def kick():
    t = env(0.2); return np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 20) + 45) / SR) * np.exp(-t * 14)
def splosh(d=0.6):
    t = env(d); s = lp(rng.normal(size=len(t)), 12) * np.exp(-t * 7) * 3
    return s + np.concatenate([bubble(250, 0.2), np.zeros(len(t) - int(SR * 0.2))])
def hiss(d):
    t = env(d); s = rng.normal(size=len(t)); s = s - lp(s, 3); return s * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2)
def whirr(d, f0=60, f1=110):
    t = env(d); f = np.linspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sign(np.sin(ph)) * 0.4 + np.sin(3 * ph) * 0.3) * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.2)
def click():
    t = env(0.05); return (rng.normal(size=len(t)) * 0.4 + np.sin(2 * np.pi * 2000 * t)) * np.exp(-t * 130)
def whoosh(d=0.5):
    t = env(d); s = rng.normal(size=len(t)); return (s - lp(s, 8)) * np.sin(np.pi * t / d) ** 2
def chime(f, d=0.8):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t * 4)

S = [0.0, 3.8, 8.2, 12.6, 16.6]
PROG = [(87.31, [349.23, 440.0, 523.25]), (116.54, [349.23, 466.16, 587.33]), (130.81, [392.0, 466.16, 523.25]), (87.31, [349.23, 440.0, 523.25])]
MEL = [698.46, 0, 880.0, 0, 1046.5, 880.0, 0, 783.99, 698.46, 0, 0, 0, 587.33, 698.46, 783.99, 0,
       880.0, 0, 783.99, 698.46, 0, 587.33, 0, 523.25, 587.33, 0, 698.46, 0, 0, 0, 0, 0]
def groove(t0, t1, beat=0.5, g=1.0, mel=True, c0=0):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 4 + c0) % 4]; b = k % 4
        add(t, pluck(root * (1, 2, 1.5, 2)[b], 0.3, 9), 0.4 * g)
        if b in (0, 2): add(t, kick(), 0.3 * g)
        if b in (1, 3):
            for f in ch: add(t + beat / 2, organ(f, 0.16), 0.03 * g)
        add(t, hat(), 0.05 * g); add(t + beat / 2, hat(0.03), 0.035 * g)
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 32]
                if m: add(t + h * beat / 2, whistle(m, 0.24), 0.09 * g)
        k += 1; t += beat
# s0
groove(0.0, S[1], g=0.9)
add(2.8, whirr(1.0, 50, 90), 0.08)
# s1
add(S[1], whirr(4.4, 90, 95), 0.05)
groove(S[1], S[2], g=0.75, mel=False, c0=1)
for t0 in (0.5, 1.1, 1.7): add(S[1] + t0 + 0.45, splosh(), 0.35)
for i in range(9): add(S[1] + 2.1 + i * 0.13, click(), 0.22)
for i, f in enumerate((440, 466, 494, 523)): add(S[1] + 2.6 + i * 0.4, organ(f, 0.3), 0.05)
# s2
add(S[2], hiss(4.4), 0.06)
groove(S[2], S[3], beat=0.38, g=0.6, mel=False, c0=2)
for k in range(3): add(S[2] + 0.6 + k * 0.9 + 0.5, splosh(0.5), 0.3)
for i in range(40): add(S[2] + 0.2 + i * 0.1, bubble(rng.uniform(500, 1200)), 0.06)
for i in range(4): add(S[2] + 1.3 + i * 0.25, organ(880 if i % 2 == 0 else 740, 0.2), 0.06)
# s3
add(S[3], hiss(2.6), 0.05)
add(S[3] + 0.35, whoosh(0.5), 0.15)
add(S[3] + 0.95, lp(rng.normal(size=int(SR * 0.25)), 25) * np.exp(-env(0.25) * 12) * 4, 0.3)
add(S[3] + 0.95, kick(), 0.5)
for f in (349.23, 440.0, 523.25, 698.46): add(S[3] + 1.0, chime(f * 2, 1.2), 0.06); add(S[3] + 1.0, pluck(f / 2, 1.0, 3), 0.07)
groove(S[3] + 1.5, S[4], g=0.75)
for i, f in enumerate((1396.9, 1760.0, 2093.0)): add(S[3] + 2.8 + i * 0.12, chime(f, 0.6), 0.05)
# end card
for f in (87.31, 174.61, 349.23, 440.0, 523.25, 698.46): add(S[4], pluck(f, 2.4, 1.8), 0.12)
groove(S[4] + 0.5, T, g=0.85)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep61.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
