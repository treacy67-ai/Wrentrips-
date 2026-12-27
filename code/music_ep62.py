"""Soundtrack for ep62 (cruise ship deckchair). Original sunny calypso tune in C major at 120 bpm: steel-drum melody, plucky bass, shaker and claves. s0: ship-horn chord at 0.0 s, easy deck groove; s1: wooden creak 0.3-1.3 s, SNAP at 1.55 s, boing on each of Leo's hops; s2: scuffle noise 0.2-1.3 s, ta-da at 1.3 s, jump whoosh at 2.2 s, CLACK at 2.75 s, sad trombone slide after it; s3: whoosh of the flip 0.8-1.6 s, CLICK + chimes at 1.6 s, the groove comes back; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep62")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(62)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def steel(f, d=0.35):
    t = env(d); s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 8) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)
    return s * np.exp(-t * 6) * (1 - np.exp(-t * 800))
def pluck(f, d=0.3, dec=10):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .5), (3, .25)))
    return s * np.exp(-t * dec) * (1 - np.exp(-t * 500))
def shaker(d=0.06):
    t = env(d); s = rng.normal(size=len(t)); s = s - lp(s, 3); return s * np.sin(np.pi * t / d)
def clave():
    t = env(0.06); return np.sin(2 * np.pi * 2500 * t) * np.exp(-t * 90)
def kick():
    t = env(0.2); return np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 20) + 45) / SR) * np.exp(-t * 14)
def horn(d=1.3):
    t = env(d); a = np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.3)
    return sum(np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t) for f in (98.0, 123.47, 146.83)) * a
def creak(d):
    t = env(d); f = 180 + 60 * np.sin(2 * np.pi * 1.6 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    return lp(np.sign(np.sin(ph)) * (1 + 0.5 * rng.normal(size=len(t))), 6) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.1)
def snap():
    t = env(0.18); return lp(rng.normal(size=len(t)), 2) * np.exp(-t * 40) * 2 + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 50)
def boing(d=0.3):
    t = env(d); f = 220 + 160 * np.sin(2 * np.pi * 12 * t) * np.exp(-t * 6); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
def scuffle(d):
    t = env(d); s = lp(rng.normal(size=len(t)), 10) * 3 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 9 * t)))
    return s * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1)
def whoosh(d=0.5):
    t = env(d); s = rng.normal(size=len(t)); return (s - lp(s, 8)) * np.sin(np.pi * t / d) ** 2
def clack():
    t = env(0.3); s = lp(rng.normal(size=len(t)), 4) * np.exp(-t * 18) * 2; k = kick(); s[:len(k)] += k; return s
def click():
    t = env(0.05); return (rng.normal(size=len(t)) * 0.4 + np.sin(2 * np.pi * 2200 * t)) * np.exp(-t * 130)
def chime(f, d=0.8):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 3 * t)) * np.exp(-t * 4)
def trombone(f0, f1, d):
    t = env(d); f = np.linspace(f0, f1, len(t)) * (1 + 0.02 * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)

S = [0.0, 3.8, 8.2, 12.6, 16.6]
PROG = [(130.81, [261.63, 329.63, 392.0]), (174.61, [349.23, 440.0, 523.25]), (196.0, [392.0, 493.88, 587.33]), (130.81, [261.63, 329.63, 392.0])]
MEL = [659.25, 0, 783.99, 659.25, 0, 523.25, 587.33, 0, 698.46, 0, 880.0, 698.46, 0, 587.33, 523.25, 0,
       587.33, 0, 783.99, 0, 698.46, 659.25, 587.33, 0, 523.25, 0, 659.25, 0, 523.25, 0, 0, 0]
def groove(t0, t1, beat=0.5, g=1.0, mel=True, c0=0):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 4 + c0) % 4]; b = k % 4
        add(t, pluck(root * (1, 1.5, 2, 1.5)[b], 0.3, 9), 0.4 * g)
        if b in (0, 2): add(t, kick(), 0.25 * g)
        if b in (0, 3): add(t + (beat * 0.5 if b == 3 else 0), clave(), 0.08 * g)
        if b in (1, 3):
            for f in ch: add(t + beat / 2, steel(f, 0.2), 0.03 * g)
        add(t, shaker(), 0.04 * g); add(t + beat / 2, shaker(0.04), 0.03 * g)
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 32]
                if m: add(t + h * beat / 2, steel(m, 0.35), 0.12 * g)
        k += 1; t += beat
# s0: ship horn, then the groove
add(0.0, horn(1.3), 0.12)
groove(0.0, S[1], g=0.9)
# s1
groove(S[1], S[2], g=0.7, mel=False, c0=1)
add(S[1] + 0.3, creak(1.0), 0.12)
add(S[1] + 1.55, snap(), 0.6); add(S[1] + 1.55, kick(), 0.4)
for k in range(6): add(S[1] + 1.55 + 0.05 + k * 0.449, boing(), 0.14)
# s2
groove(S[2], S[3], beat=0.4, g=0.55, mel=False, c0=2)
add(S[2] + 0.2, scuffle(1.1), 0.2)
for k in range(5): add(S[2] + 0.25 + k * 0.21, snap()[:int(SR * 0.08)], 0.25)
for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)): add(S[2] + 1.3 + i * 0.07, steel(f, 0.6), 0.12)
add(S[2] + 2.2, whoosh(0.5), 0.15)
add(S[2] + 2.75, clack(), 0.6)
for i, (f0, f1, dd) in enumerate(((293.66, 277.18, 0.3), (277.18, 261.63, 0.3), (261.63, 246.94, 0.3), (246.94, 220.0, 0.9))):
    add(S[2] + 3.0 + i * 0.32, trombone(f0, f1, dd), 0.09)
# s3
add(S[3] + 0.8, whoosh(0.8), 0.18)
add(S[3] + 1.6, click(), 0.5); add(S[3] + 1.6, kick(), 0.3)
for i, f in enumerate((1046.5, 1318.5, 1568.0, 2093.0)): add(S[3] + 1.65 + i * 0.1, chime(f, 0.7), 0.05)
groove(S[3] + 1.9, S[4], g=0.8)
# end card
for f in (65.41, 130.81, 261.63, 329.63, 392.0, 523.25): add(S[4], pluck(f, 2.4, 1.8), 0.12)
add(S[4], steel(1046.5, 1.0), 0.1)
groove(S[4] + 0.5, T, g=0.85)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep62.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
