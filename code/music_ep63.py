"""Soundtrack for ep63 (garden hedge maze). Original bouncy pizzicato-and-music-box tune in G major at 132 bpm (beat 0.4545 s).
s0: bright music-box flourish at 0.0 s, birdsong chirps, a cocky 'ta-da' as Leo says 'Two minutes'; s1: quick tiptoe pizzicato, a bell ding on each gnome pass (0.67, 1.67, 2.67 s), a confused descending slide at 3.4 s; s2: rising boing on jumps at 0.3 and 1.1 s, a whistle-up and leafy CRUNCH at 2.7 s, wobbly bassoon-ish 'I'm fine' slide; s3: fanfare at 1.0 s (the centre!), paper flip at 2.0 s, record-stop sting at 3.15 s ('TWO HOURS?!'); warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep63")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(63)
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

S = [0.0, 3.8, 8.2, 12.6, 16.6]; B = 60 / 132
G, C, D, Em = (98.0, [392.0, 493.88, 587.33]), (130.81, [523.25, 659.25, 783.99]), (146.83, [587.33, 739.99, 880.0]), (82.41, [493.88, 659.25, 783.99])
PROG = [G, C, D, G, Em, C, D, D]
MEL = [783.99, 0, 739.99, 783.99, 880.0, 0, 783.99, 0, 659.25, 0, 783.99, 659.25, 587.33, 0, 0, 0,
       587.33, 0, 659.25, 739.99, 783.99, 0, 987.77, 0, 880.0, 783.99, 739.99, 0, 880.0, 0, 0, 0]
def groove(t0, t1, g=1.0, mel=True, c0=0, beat=B):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 4 + c0) % len(PROG)]; b = k % 4
        add(t, pizz(root * (1, 1.5, 2, 1.5)[b], 0.3), 0.35 * g)
        if b in (0, 2): add(t, kick(), 0.2 * g)
        add(t + beat / 2, tick(), 0.05 * g)
        if b in (1, 3):
            for f in ch: add(t, pizz(f, 0.15), 0.05 * g)
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 32]
                if m: add(t + h * beat / 2, mbox(m, 0.5), 0.11 * g)
        k += 1; t += beat
# s0
for i, f in enumerate((783.99, 987.77, 1174.66, 1567.98)): add(0.0 + i * 0.06, mbox(f, 0.8), 0.12)
groove(0.0, S[1], g=0.9)
for tt in (0.5, 0.75, 1.6, 2.9): add(tt, chirp(2600 + 300 * (tt % 1)), 0.05)
for i, f in enumerate((587.33, 783.99)): add(2.0 + i * 0.12, pizz(f, 0.3), 0.2)
# s1: tiptoe, dings on gnome passes, confused slide
groove(S[1], S[2], g=0.75, mel=False, c0=2, beat=B / 2)
for tc in (0.2 + 0.9 * 0.70, 1.2 + 0.9 * 0.70, 2.2 + 0.8 * 0.70):
    add(S[1] + tc, bell(1318.5 if tc < 2 else 1567.98), 0.12)
add(S[1] + 3.4, slide(700, 380, 0.7, 0.02), 0.1)
# s2: jumps, dive, crunch, wobbly "I'm fine"
groove(S[2], S[2] + 2.6, g=0.6, mel=False, c0=4)
add(S[2] + 0.3, boing(220), 0.18); add(S[2] + 1.1, boing(260, 0.5), 0.2)
add(S[2] + 2.1, slide(400, 1400, 0.55), 0.07)
add(S[2] + 2.7, crunch(), 0.5); add(S[2] + 2.7, kick(), 0.4)
add(S[2] + 3.2, slide(220, 160, 0.9, 0.05), 0.1)
# s3: fanfare at the centre, ticket flip, record stop
groove(S[3], S[3] + 3.1, g=0.7, c0=0)
for i, f in enumerate((392.0, 493.88, 587.33, 783.99)): add(S[3] + 1.0 + i * 0.09, slide(f, f, 0.5 if i < 3 else 0.9), 0.08)
add(S[3] + 2.0, flip(), 0.25); add(S[3] + 2.15, flip(), 0.2)
add(S[3] + 3.15, stop(), 0.22); add(S[3] + 3.15, kick(), 0.3)
# end card
for f in (49.0, 98.0, 196.0, 392.0, 493.88, 587.33): add(S[4], pizz(f, 0.8), 0.15)
for i, f in enumerate((783.99, 987.77, 1174.66, 1567.98)): add(S[4] + i * 0.08, mbox(f, 1.0), 0.1)
groove(S[4] + 0.4, T, g=0.85)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep63.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
