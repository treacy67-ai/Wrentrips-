"""Soundtrack for ep58 (kite day on the headland). Original breezy ukulele-and-whistle tune in G major at 120 bpm: plucked G-Em-C-D strumming, a bouncy bass and a tin-whistle melody over soft wind noise. s0: a whoosh as Leo throws the kite (1.1 s), a droopy slide and a soft FLOP thud (1.95 s); s1: the tune doubles to a frantic running gallop with patter footsteps, little bounce plinks as the kite drags, a hopeful rising run at 2.6 s, then a THWACK at 3.45 s and a sad 'wah-wah'; s2: climbing plinks up a scale, a snag 'boing' at 1.6 s, rustling leaf-shakes 2.0-2.7 s, a falling-leaf glissando as the kite drifts into Wren's hands (2.7-3.5 s); s3: a big wind whoosh at 0.7 s and a long rising harp glissando as the kite climbs to 60 m, then the tune returns calm and sunny; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep58")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(58)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def pluck(f, d=0.5, dec=7):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .5), (3, .25), (5, .08)))
    return s * np.exp(-t * dec) * (1 - np.exp(-t * 500))
def whistle(f, d=0.3):
    t = env(d); vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t)
    s = np.sin(2 * np.pi * f * np.cumsum(vib) / SR) + 0.1 * np.sin(4 * np.pi * f * t) + 0.03 * rng.normal(size=len(t))
    return s * np.minimum(1, t * 60) * np.minimum(1, (d - t) * 40)
def bass(f, d=0.35):
    t = env(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 6) * (1 - np.exp(-t * 300))
def whoosh(d=0.8, k=30):
    t = env(d); s = lp(rng.normal(size=len(t)), k); return s * np.sin(np.pi * t / d) * 3
def slide(f0, f1, d):
    t = env(d); f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.sin(np.pi * t / d)
def thud(f=90, d=0.35):
    t = env(d); return np.sin(2 * np.pi * f * np.exp(-t * 4) * t * 3) * np.exp(-t * 14) + lp(rng.normal(size=len(t)), 6) * np.exp(-t * 40) * 0.5
def step():
    t = env(0.06); return lp(rng.normal(size=len(t)), 3) * np.exp(-t * 90)
def rustle(d=0.25):
    t = env(d); s = rng.normal(size=len(t)); return (s - lp(s, 4)) * np.sin(np.pi * t / d)
def boing():
    t = env(0.5); f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 5); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)

S = [0.0, 3.8, 8.2, 12.6, 16.6]
G, Em, C, D = (98.0, [196.0, 246.94, 293.66]), (82.41, [164.81, 196.0, 246.94]), (65.41, [196.0, 261.63, 329.63]), (73.42, [185.0, 220.0, 293.66])
PROG = [G, Em, C, D]
MEL = [587.33, 0, 493.88, 587.33, 659.25, 0, 587.33, 493.88, 523.25, 0, 440.0, 523.25, 587.33, 0, 0, 0]
def tune(t0, t1, beat=0.5, g=1.0, mel=True, c0=0):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 4 + c0) % 4]; b = k % 4
        if b in (0, 2): add(t, bass(root * (1 if b == 0 else 1.5)), 0.4 * g)
        for j, f in enumerate(ch): add(t + j * 0.015, pluck(f, 0.4, 9), 0.06 * g)               # down-strum
        if b in (1, 3):
            for j, f in enumerate(reversed(ch)): add(t + beat * 0.5 + j * 0.012, pluck(f, 0.3, 12), 0.04 * g)   # up-strum
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 16]
                if m: add(t + h * beat * 0.5, whistle(m * 2, beat * 0.48), 0.05 * g)
        k += 1; t += beat
# soft wind bed under everything
wind = lp(rng.normal(size=n), 60); wind *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.15 * np.arange(n) / SR); out += wind * 0.6
# s0
tune(0.0, S[1], g=0.9)
add(1.1, whoosh(0.5, 20), 0.08)
add(1.55, slide(700, 250, 0.45), 0.05)
add(1.95, thud(), 0.45)
# s1: frantic gallop
tune(S[1], S[1] + 3.45, beat=0.25, g=0.8, mel=True)
for i in range(int(3.45 / 0.11)): add(S[1] + i * 0.11, step(), 0.12)
for i in range(8): add(S[1] + 0.3 + i * 0.29, pluck(880 + (i % 2) * 220, 0.15, 25), 0.08)
for i, f in enumerate((587.33, 659.25, 739.99, 783.99, 880.0, 987.77)): add(S[1] + 2.6 + i * 0.12, whistle(f * 2, 0.12), 0.07)
add(S[1] + 3.45, thud(140, 0.4), 0.6); add(S[1] + 3.45, whoosh(0.2, 4), 0.05)
add(S[1] + 3.7, slide(392, 370, 0.3), 0.06); add(S[1] + 4.0, slide(370, 330, 0.4), 0.06)
# s2: climbing, snag, shake, drift down
tune(S[2], S[2] + 1.6, g=0.6, mel=False, c0=1)
for i, f in enumerate((392.0, 440.0, 493.88, 523.25, 587.33, 659.25, 739.99, 783.99)): add(S[2] + i * 0.13, pluck(f, 0.2, 18), 0.14)
add(S[2] + 1.1, whoosh(0.45, 20), 0.06)
add(S[2] + 1.6, boing(), 0.2)
for i in range(6): add(S[2] + 2.0 + i * 0.12, rustle(0.15), 0.05)
for i, f in enumerate((1567.98, 1318.51, 1174.66, 987.77, 880.0, 783.99, 659.25)): add(S[2] + 2.7 + i * 0.11, pluck(f, 0.4, 8), 0.1)
tune(S[2] + 3.4, S[3], g=0.7, c0=0)
# s3: big wind, rising glissando, sunny tune
add(S[3] + 0.6, whoosh(1.4, 40), 0.12)
for i in range(18): add(S[3] + 0.7 + i * 0.13, pluck(392.0 * 2 ** (i / 12), 0.6, 5), 0.07)
tune(S[3] + 0.7, S[4], g=0.8, c0=0)
for f in (392.0, 493.88, 587.33, 783.99): add(S[3] + 3.1, pluck(f, 1.0, 3), 0.08)
# end card
for f in (98.0, 196.0, 246.94, 293.66, 392.0, 587.33): add(S[4], pluck(f, 2.4, 1.8), 0.12)
tune(S[4] + 0.5, T, g=0.85, c0=0)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep58.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
