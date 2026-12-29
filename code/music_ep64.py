"""Soundtrack for ep64 (reef lagoon snorkelling). Original sunny calypso-style tune in F major at 120 bpm: pizzicato bass, steel-drum style lead, shaker ticks.
s0: bright steel-drum flourish at 0.0 s, cocky two-note 'ta-da' at 2.0 s ('Turtle, here I come!'); s1 (mask POV): muffled underwater groove, a rubbery squeak on each wipe (0.3, 1.5, 2.7 s), a foggy whoosh as the mask clouds over, a curious bell at 3.1 s as the turtle passes; s2: bloop dive at 0.3 s, SALT sting at 0.75 s, wave whoosh from 1.9 s, low GLUG gurgles at 2.4 s, spout burst at 2.95 s, wobbly 'totally pro' slide; s3: boat horn toot at 0.4 s, harp-like turtle sparkle from 1.2 s, fanfare at 2.0 s (7 turtles), record-stop at 2.95 s ('THAT'S CHEATING!'); warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep64")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(64)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def pizz(f, d=0.25):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .4), (3, .2), (4, .1)))
    return s * np.exp(-t * 14) * (1 - np.exp(-t * 900))
def mbox(f, d=0.6):
    t = env(d); s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 10)
    return s * np.exp(-t * 5) * (1 - np.exp(-t * 1500))
def kick():
    t = env(0.18); return np.sin(2 * np.pi * np.cumsum(110 * np.exp(-t * 22) + 50) / SR) * np.exp(-t * 16)
def tick():
    t = env(0.04); s = rng.normal(size=len(t)); return (s - lp(s, 4)) * np.exp(-t * 120)
def chirp(f0=2800, d=0.12):
    t = env(d); f = f0 + 1200 * np.sin(np.pi * t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d)
def bell(f=1318.5, d=1.0):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 4)
def slide(f0, f1, d, wob=0.0):
    t = env(d); f = np.geomspace(f0, f1, len(t)) * (1 + wob * np.sin(2 * np.pi * 7 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.06)
def boing(f=200, d=0.4):
    t = env(d); fr = f + 220 * t / d + 60 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 6); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
def crunch(d=0.6):
    t = env(d); s = rng.normal(size=len(t)) * (rng.random(len(t)) < 0.25)
    return lp(s, 3) * 3 * np.exp(-t * 6) + lp(rng.normal(size=len(t)), 12) * np.exp(-t * 9)
def flip():
    t = env(0.18); s = rng.normal(size=len(t)); return (s - lp(s, 6)) * np.sin(np.pi * t / 0.18) ** 2
def stop(d=0.5):
    return slide(520, 70, d) * np.linspace(1, 0.3, int(SR * d))

def steel(f, d=0.5):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .5), (3.02, .25), (4.1, .12)))
    return s * np.exp(-t * 6) * (1 - np.exp(-t * 600))
def squeak(d=0.3):
    t = env(d); f = 1300 + 500 * np.sin(2 * np.pi * 9 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.8
def whoosh(d=0.7, k=10):
    t = env(d); return lp(rng.normal(size=len(t)), k) * np.sin(np.pi * t / d) ** 2
def bloop(f=300):
    t = env(0.25); return np.sin(2 * np.pi * np.cumsum(f + 900 * t) / SR) * np.exp(-t * 14)
def glug():
    s = np.zeros(int(SR * 0.7))
    for i in range(5):
        b = bloop(140 + 40 * i); j = int(SR * 0.12 * i); s[j:j + len(b)] += b[:len(s) - j]
    return s
def horn(d=0.5):
    t = env(d); ph = 2 * np.pi * 220 * t; return (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)

S = [0.0, 3.8, 8.2, 12.6, 16.6]; B = 0.5
F, Bb, C, Dm = (87.31, [349.23, 440.0, 523.25]), (116.54, [466.16, 587.33, 698.46]), (130.81, [523.25, 659.25, 783.99]), (146.83, [587.33, 698.46, 880.0])
PROG = [F, Bb, C, F, Dm, Bb, C, C]
MEL = [698.46, 0, 880.0, 698.46, 783.99, 0, 698.46, 0, 587.33, 698.46, 0, 523.25, 587.33, 0, 0, 0,
       523.25, 0, 587.33, 698.46, 880.0, 0, 1046.5, 0, 932.33, 880.0, 783.99, 0, 698.46, 0, 0, 0]
def groove(t0, t1, g=1.0, mel=True, c0=0, beat=B, muffle=False):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 4 + c0) % len(PROG)]; b = k % 4
        add(t, pizz(root * (1, 1.5, 2, 1.5)[b], 0.3), 0.35 * g)
        if b in (0, 2): add(t, kick(), 0.2 * g)
        if not muffle: add(t + beat / 2, tick(), 0.05 * g); add(t + 3 * beat / 4, tick(), 0.03 * g)
        if b in (1, 3):
            for f in ch: add(t + beat / 2, pizz(f, 0.15), 0.05 * g)
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 32]
                if m: add(t + h * beat / 2, steel(m, 0.45), 0.1 * g)
        k += 1; t += beat
# s0
for i, f in enumerate((698.46, 880.0, 1046.5, 1396.9)): add(i * 0.06, steel(f, 0.8), 0.12)
groove(0.0, S[1], g=0.9)
for i, f in enumerate((523.25, 698.46)): add(2.0 + i * 0.12, steel(f, 0.4), 0.2)
# s1: muffled groove, squeaks, fog whooshes, turtle bell
groove(S[1], S[2], g=0.7, mel=False, c0=2, muffle=True)
for a in (0.3, 1.5, 2.7):
    add(S[1] + a, squeak(), 0.12); add(S[1] + a + 0.55, whoosh(0.7, 30), 0.12)
add(S[1] + 3.1, bell(1046.5, 1.2), 0.12); add(S[1] + 3.75, slide(500, 760, 0.35), 0.07)
# s2: dive, salt sting, wave, glug, spout
groove(S[2], S[2] + 1.9, g=0.6, mel=False, c0=4)
add(S[2] + 0.3, bloop(250), 0.3); add(S[2] + 0.75, slide(900, 1200, 0.25), 0.07); add(S[2] + 0.75, kick(), 0.3)
add(S[2] + 1.9, whoosh(0.9, 6), 0.35)
add(S[2] + 2.4, glug(), 0.35)
add(S[2] + 2.95, whoosh(0.6, 3), 0.4); add(S[2] + 2.95, slide(300, 1200, 0.4), 0.06)
groove(S[2] + 3.4, S[3], g=0.5, mel=False, c0=6)
add(S[2] + 3.9, slide(260, 190, 0.45, 0.05), 0.09)
# s3: horn, sparkles, fanfare, record stop
groove(S[3], S[3] + 2.9, g=0.7, c0=0)
add(S[3] + 0.4, horn(), 0.12); add(S[3] + 0.65, horn(0.3), 0.1)
for i in range(7): add(S[3] + 1.2 + i * 0.12, steel(1046.5 * 2 ** (i / 12 * 2), 0.4), 0.06)
for i, f in enumerate((349.23, 440.0, 523.25, 698.46)): add(S[3] + 2.0 + i * 0.09, slide(f, f, 0.5 if i < 3 else 0.8), 0.08)
add(S[3] + 2.95, stop(), 0.22); add(S[3] + 2.95, kick(), 0.3)
# end card
for f in (43.65, 87.31, 174.61, 349.23, 440.0, 523.25): add(S[4], pizz(f, 0.8), 0.15)
for i, f in enumerate((698.46, 880.0, 1046.5, 1396.9)): add(S[4] + i * 0.08, steel(f, 1.0), 0.1)
groove(S[4] + 0.4, T, g=0.85)
# muffle the mask-POV scene (underwater feel)
i0, i1 = int(S[1] * SR), int(S[2] * SR); out[i0:i1] = lp(out[i0:i1], 9) * 1.3
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep64.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
