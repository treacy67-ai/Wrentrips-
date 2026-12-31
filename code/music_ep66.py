"""Soundtrack for ep66 (resort hammock). Original breezy island tune in F major at 112 bpm: plucked 'ukulele' strums, marimba lead, shaker.
s0: marimba flourish at 0.0 s, lazy slide-whistle yawn at 0.6 s (Leo stretches), cocky 'ta-da' at 2.0 s ('Nah. I'm a natural.');
s1: run-up footsteps 0.4-0.95 s, BOING at 0.95 s (the jump), whooshes on every half-flip 1.3-2.9 s, FLOMP thud at 2.7 s, sad slide at 3.3 s ('Still a natural, love?');
s2: tiptoe pizzicato 0.15-1.1 s ('Slowly... slowly...'), big whoosh at 1.1 s, ratchet twisting clicks slowing down 1.3-2.6 s, tiny 'help?' bloop at 3.05 s;
s3: warm chord at 0.0 s, hammock creak + boing at 0.85 s (SIT), swoosh at 1.6 s (SWING), sparkle 'ting' at 2.5 s (SIP), cheeky two-note at 3.4 s ('Show-off.');
warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep66")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(66)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def pluck(f, d=0.3):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .5), (3, .25), (4, .1)))
    return s * np.exp(-t * 9) * (1 - np.exp(-t * 1200))
def marimba(f, d=0.5):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)) * np.exp(-t * 7) * (1 - np.exp(-t * 2000))
def shaker():
    t = env(0.08); s = rng.normal(size=len(t)); return (s - lp(s, 4)) * np.exp(-t * 60) * np.minimum(1, t / 0.01)
def kick():
    t = env(0.18); return np.sin(2 * np.pi * np.cumsum(100 * np.exp(-t * 22) + 45) / SR) * np.exp(-t * 16)
def slide(f0, f1, d, wob=0.0):
    t = env(d); f = np.geomspace(f0, f1, len(t)) * (1 + wob * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.06)
def whistle(f0, f1, d):
    t = env(d); f = np.geomspace(f0, f1, len(t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d)
def boing(d=0.45):
    t = env(d); f = 180 + 120 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 6) + 200 * t; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
def whoosh(d=0.35):
    t = env(d); s = rng.normal(size=len(t)); s = lp(s, 4) - lp(s, 30); return s * np.sin(np.pi * t / d) ** 2 * 1.6
def thud():
    t = env(0.5); return np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 10) + 40) / SR) * np.exp(-t * 9) + lp(rng.normal(size=len(t)), 25) * np.exp(-t * 12) * 1.5
def click():
    t = env(0.025); s = rng.normal(size=len(t)); return (s - lp(s, 3)) * np.exp(-t * 220)
def step():
    t = env(0.07); return lp(rng.normal(size=len(t)), 10) * np.exp(-t * 50) * 1.5
def creak(d=0.4):
    t = env(d); f = 140 + 30 * np.sin(2 * np.pi * 3 * t); s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (rng.random(len(t)) < 0.5)
    return lp(s, 6) * np.sin(np.pi * t / d) * 0.6

S = [0.0, 3.8, 8.2, 12.6, 16.6]; B = 60 / 112
F_, Bb, C_, Dm = (87.31, [349.23, 440.0, 523.25]), (116.54, [466.16, 587.33, 698.46]), (130.81, [523.25, 659.25, 783.99]), (146.83, [587.33, 698.46, 880.0])
PROG = [F_, Bb, C_, F_, Dm, Bb, C_, C_]
MEL = [698.46, 0, 880.0, 0, 1046.5, 880.0, 0, 783.99, 698.46, 0, 587.33, 0, 698.46, 0, 0, 0,
       587.33, 0, 698.46, 783.99, 880.0, 0, 783.99, 0, 698.46, 659.25, 0, 523.25, 698.46, 0, 0, 0]
def groove(t0, t1, g=1.0, mel=True, c0=0):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 2 + c0) % len(PROG)]; b = k % 4
        add(t, pluck(root, 0.4), 0.33 * g)
        if b == 0: add(t, kick(), 0.18 * g)
        for h in (0, 1): add(t + h * B / 2, shaker(), (0.05 if h else 0.03) * g)
        for i, f in enumerate(ch): add(t + B / 2 + i * 0.012, pluck(f, 0.25), 0.05 * g)       # off-beat strum
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 32]
                if m: add(t + h * B / 2, marimba(m, 0.5), 0.12 * g)
        k += 1; t += B
# s0
for i, f in enumerate((698.46, 880.0, 1046.5, 1396.9)): add(i * 0.07, marimba(f, 0.7), 0.16)
groove(0.0, S[1], g=0.9)
add(0.6, whistle(500, 300, 0.9), 0.05)
for i, f in enumerate((523.25, 698.46)): add(2.0 + i * 0.13, marimba(f, 0.5), 0.25)
# s1: dive + flips
groove(S[1], S[1] + 1.3, g=0.6, mel=False, c0=2)
for k in range(6): add(S[1] + 0.4 + k * 0.1, step(), 0.25)
add(S[1] + 0.95, boing(), 0.25)
for t0 in (1.3, 1.62, 1.94, 2.26, 2.6): add(S[1] + t0, whoosh(), 0.35)
add(S[1] + 2.7, thud(), 0.5)
groove(S[1] + 2.9, S[2], g=0.4, mel=False, c0=4)
add(S[1] + 3.3, slide(330, 220, 0.7, 0.04), 0.13)
# s2: tiptoe, whoosh, twist
for k in range(7): add(S[2] + 0.15 + k * 0.14, pluck((523.25, 587.33)[k % 2] * 2, 0.12), 0.12)
add(S[2] + 1.1, whoosh(0.5), 0.5); add(S[2] + 1.15, boing(0.35), 0.12)
tt = 1.3
for k in range(30):
    add(S[2] + tt, click(), 0.35); tt += 0.025 + 0.0022 * k * k / 8
    if tt > 2.7: break
groove(S[2] + 2.6, S[3], g=0.45, mel=False, c0=6)
add(S[2] + 3.05, slide(500, 700, 0.25), 0.08); add(S[2] + 3.3, slide(560, 420, 0.3), 0.08)
# s3: Wren's way
for f in (87.31, 174.61, 349.23, 440.0, 523.25): add(S[3], pluck(f, 1.0), 0.12)
groove(S[3] + 0.1, S[4], g=0.75, c0=0)
add(S[3] + 0.85, creak(), 0.12); add(S[3] + 0.9, boing(0.3), 0.08)
add(S[3] + 1.6, whoosh(0.45), 0.25)
for i in range(5): add(S[3] + 2.5 + i * 0.06, marimba(1396.9 * 2 ** (i * 2 / 12), 0.6), 0.07)
for i, f in enumerate((783.99, 523.25)): add(S[3] + 3.4 + i * 0.16, marimba(f, 0.4), 0.18)
# end card
for f in (43.65, 87.31, 174.61, 349.23, 440.0, 523.25): add(S[4], pluck(f, 0.9), 0.14)
for i, f in enumerate((698.46, 880.0, 1046.5, 1396.9)): add(S[4] + i * 0.08, marimba(f, 0.9), 0.12)
groove(S[4] + 0.4, T, g=0.85)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep66.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
