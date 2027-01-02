"""Soundtrack for ep68 (ski lodge boot room, buckles first). Original cosy alpine tune in D major at 120 bpm: music-box/glockenspiel melody, squeezebox chords, oom-pah bass, sleigh bells.
s0: sleigh-bell flourish at 0.0 s, rubber SQUEAKs at 0.7, 1.5, 2.2 s, gentle two-note at 2.5 s ('Need a hand, love?');
s1: CLUNK thud on every hop landing (every 0.294 s from 0.3 to 3.6 s), sad slide at 2.5 s ('It's SHRUNK!');
s2: rising whoosh 0.9-1.4 s, big CLUNK at 1.4 s, TA-DA fanfare at 1.6 s, record-scratch + slide down at 2.5 s ('That's MY boot');
s3: four CLICKs open (0.5-1.1 s), slide-in whoosh 1.45 s, four CLICKs shut (2.0-2.45 s), triumphant chime 2.5 s, groove returns, boing 3.2 s;
warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep68")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(68)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def glock(f, d=0.6):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 10)) * np.exp(-t * 5) * (1 - np.exp(-t * 3000))
def squeeze(fs, d=0.45):
    t = env(d); s = 0
    for f in fs:
        for det in (0.997, 1.003):
            ph = 2 * np.pi * f * det * t; s = s + (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.5
    return lp(s, 8) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)
def bass(f, d=0.3):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7) * (1 - np.exp(-t * 600))
def bells():
    t = env(0.15); s = rng.normal(size=len(t)); s = s - lp(s, 3)
    return s * np.exp(-t * 35) * (1 + np.sin(2 * np.pi * 5200 * t)) * 0.5
def kick():
    t = env(0.18); return np.sin(2 * np.pi * np.cumsum(100 * np.exp(-t * 22) + 45) / SR) * np.exp(-t * 16)
def squeak(f0=1400, d=0.28):
    t = env(d); f = f0 * (1 + 0.5 * np.sin(2 * np.pi * 9 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * (1 + 0.3 * np.sign(np.sin(3 * ph))) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.04)
def thud():
    t = env(0.3); s = np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t * 18) + 55) / SR) * np.exp(-t * 14)
    return s + lp(rng.normal(size=len(t)), 12) * np.exp(-t * 40) * 0.6
def clonk():
    t = env(0.45); s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * r) for f, r in ((330, 9), (880, 14), (1500, 20)))
    th = np.zeros(len(t)); h = thud(); th[:len(h)] = h
    return s * 0.5 + th
def click():
    t = env(0.06); s = rng.normal(size=len(t)); s = s - lp(s, 3)
    return (s * 0.7 + np.sin(2 * np.pi * 3200 * t)) * np.exp(-t * 120)
def whoosh(d, up=True):
    t = env(d); s = rng.normal(size=len(t)); k = np.linspace(30, 4, len(t)) if up else np.linspace(4, 30, len(t))
    o = np.zeros(len(t)); w = 0
    for i in range(0, len(t), 512):
        kk = int(k[i]); o[i:i + 512] = lp(s[max(0, i - kk):i + 512 + kk], kk)[min(i, kk):min(i, kk) + len(o[i:i + 512])]
    return o * np.sin(np.pi * t / d)
def slide(f0, f1, d):
    t = env(d); f = np.geomspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.4 * np.sin(2 * ph)) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.06)
def scratch():
    t = env(0.35); f = 700 + 600 * np.sin(2 * np.pi * 6 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * 0.4 + rng.normal(size=len(t)) * 0.3) * np.exp(-t * 4)
def boing():
    t = env(0.45); f = 220 * (1 + 0.6 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 5)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 5)

S = [0.0, 3.8, 8.2, 12.6, 16.6]; B = 0.5
D_, G_, A_, Bm = (73.42, [293.66, 369.99, 440.0]), (98.0, [392.0, 493.88, 587.33]), (110.0, [440.0, 554.37, 659.25]), (61.74, [369.99, 493.88, 587.33])
PROG = [D_, D_, G_, D_, Bm, G_, A_, D_]
MEL = [1174.66, 0, 1108.73, 987.77, 880.0, 0, 739.99, 0, 880.0, 0, 987.77, 0, 1108.73, 0, 0, 0,
       1174.66, 0, 1318.51, 1174.66, 987.77, 0, 880.0, 739.99, 880.0, 0, 1174.66, 0, 1174.66, 0, 0, 0]
def groove(t0, t1, g=1.0, mel=True, c0=0):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 2 + c0) % len(PROG)]
        add(t, bass(root if k % 2 == 0 else root * 1.5, 0.35), 0.32 * g)
        if k % 2 == 0: add(t, kick(), 0.12 * g)
        add(t + B / 2, squeeze(ch, 0.22), 0.035 * g)
        add(t + B / 2, bells(), 0.05 * g); add(t + 3 * B / 4, bells(), 0.025 * g)
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 32]
                if m: add(t + h * B / 2, glock(m, 0.5), 0.1 * g)
        k += 1; t += B
# s0
for i in range(8): add(i * 0.04, bells(), 0.12)
for i, f in enumerate((587.33, 739.99, 880.0, 1174.66)): add(i * 0.07, glock(f, 0.7), 0.14)
groove(0.0, S[1], g=0.85)
for tt in (0.7, 1.5, 2.2): add(tt, squeak(1300 + 150 * (tt > 1)), 0.12)
for i, f in enumerate((880.0, 1174.66)): add(2.5 + i * 0.14, glock(f, 0.6), 0.16)
# s1: hopping
groove(S[1], S[2], g=0.45, mel=False, c0=2)
tt = 0.3
while tt < 3.6: add(S[1] + tt, thud(), 0.28); tt += 1 / 3.4
add(S[1] + 2.5, slide(520, 330, 0.55), 0.1)
# s2: the jump
groove(S[2], S[2] + 0.9, g=0.4, mel=False, c0=4)
add(S[2] + 0.9, whoosh(0.5), 0.5); add(S[2] + 0.9, slide(300, 900, 0.5), 0.05)
add(S[2] + 1.4, clonk(), 0.45)
for i, f in enumerate((587.33, 739.99, 880.0, 1174.66)): add(S[2] + 1.6 + i * 0.09, squeeze([f], 0.5), 0.05)
add(S[2] + 1.6, glock(1174.66, 0.9), 0.15)
add(S[2] + 2.5, scratch(), 0.2); add(S[2] + 2.75, slide(440, 220, 0.7), 0.1)
groove(S[2] + 3.0, S[3], g=0.3, mel=False, c0=6)
# s3: Wren's way
for tt in (0.5, 0.7, 0.9, 1.1): add(S[3] + tt, click(), 0.35); add(S[3] + tt, glock(1567.98 + 200 * (tt * 5 % 4), 0.2), 0.05)
add(S[3] + 1.45, whoosh(0.4, up=False), 0.35); add(S[3] + 1.45, slide(900, 400, 0.4), 0.05)
for tt in (2.0, 2.15, 2.3, 2.45): add(S[3] + tt, click(), 0.35)
for i, f in enumerate((1174.66, 1479.98, 1760.0, 2349.32)): add(S[3] + 2.55 + i * 0.08, glock(f, 0.9), 0.1)
groove(S[3] + 2.55, S[4], g=0.8)
add(S[3] + 3.2, boing(), 0.15)
# end card
for i in range(8): add(S[4] + i * 0.04, bells(), 0.1)
for f in (73.42, 146.83, 293.66, 369.99, 440.0, 587.33): add(S[4], glock(f, 1.0), 0.1)
groove(S[4] + 0.3, T, g=0.85)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep68.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
