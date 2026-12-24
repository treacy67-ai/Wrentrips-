"""Soundtrack for ep59 (Christmas Eve revolving door). Original festive glockenspiel-and-sleigh-bell tune in F major at 132 bpm over a walking pizzicato bass. s0: a hopeful push (rising pluck), glass CLUNK at 1.2 s and a dead-stop silence for the 'stuck'; s1: a strain wobble, a POP at 0.5 s, then the tune speeds up into a frantic merry-go-round loop with a whirling whoosh bed; s2: tune keeps spinning, a 'one, two, THREE' triplet, launch whoosh at 1.4 s, THUD at 1.95 s, dizzy tweeting birds from 2.9 s; s3: a BOOP at 0.6 s, a tape-slowdown glide as the door slows (0.6-1.3 s), one ascending chime per bag hopping out (1.3 s + 0.16 s each), a cheery cadence; warm sleigh-bell reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep59")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(59)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def glock(f, d=0.6):
    t = env(d); s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 12) + 0.15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 20)
    return s * np.exp(-t * 5) * (1 - np.exp(-t * 800))
def pluck(f, d=0.3, dec=10):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .4), (3, .15)))
    return s * np.exp(-t * dec) * (1 - np.exp(-t * 500))
def bells(d=0.12):
    t = env(d); s = rng.normal(size=len(t)); s = s - lp(s, 3)
    return (s * 0.6 + 0.4 * np.sin(2 * np.pi * 5200 * t) * np.sin(2 * np.pi * 6900 * t)) * np.exp(-t * 35)
def whoosh(d=0.8, k=30):
    t = env(d); s = lp(rng.normal(size=len(t)), k); return s * np.sin(np.pi * t / d) * 3
def slide(f0, f1, d):
    t = env(d); f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.sin(np.pi * t / d)
def thud(f=90, d=0.35):
    t = env(d); return np.sin(2 * np.pi * f * np.exp(-t * 4) * t * 3) * np.exp(-t * 14) + lp(rng.normal(size=len(t)), 6) * np.exp(-t * 40) * 0.5
def clunk():
    t = env(0.3); return (np.sin(2 * np.pi * 180 * t) + 0.6 * np.sin(2 * np.pi * 1230 * t) * np.exp(-t * 30)) * np.exp(-t * 18)
def boop():
    t = env(0.25); f = 660 - 200 * t / 0.25; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)
def tweet(f=2800):
    t = env(0.12); ff = f + 900 * np.sin(np.pi * t / 0.12); return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.sin(np.pi * t / 0.12)

S = [0.0, 3.8, 8.2, 12.6, 16.6]
F, Dm, Bb, C = 87.31, 73.42, 58.27, 65.41
PROG = [(F, [349.23, 440.0, 523.25]), (Dm, [293.66, 349.23, 440.0]), (Bb, [293.66, 349.23, 466.16]), (C, [261.63, 329.63, 392.0])]
MEL = [698.46, 0, 659.25, 587.33, 523.25, 0, 587.33, 698.46, 880.0, 0, 783.99, 698.46, 659.25, 0, 0, 0,
       587.33, 0, 523.25, 466.16, 440.0, 0, 466.16, 587.33, 523.25, 0, 587.33, 659.25, 698.46, 0, 0, 0]
def tune(t0, t1, beat=0.4545, g=1.0, mel=True, c0=0, bell=True):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 4 + c0) % 4]; b = k % 4
        add(t, pluck(root * (1, 1.5, 2, 1.5)[b], 0.35, 9), 0.35 * g)
        if b in (1, 3):
            for j, f in enumerate(ch): add(t + j * 0.01, pluck(f, 0.25, 14), 0.05 * g)
        if bell: add(t, bells(), 0.05 * g); add(t + beat / 2, bells(0.06), 0.03 * g)
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 32]
                if m: add(t + h * beat / 2, glock(m * 2, 0.5), 0.09 * g)
        k += 1; t += beat
# s0
tune(0.0, 1.2, g=0.9)
for i, f in enumerate((349.23, 440.0, 523.25, 698.46)): add(0.7 + i * 0.1, pluck(f, 0.2, 18), 0.12)
add(1.2, clunk(), 0.5); add(1.2, thud(110, 0.3), 0.3)
add(1.6, slide(392, 330, 0.5), 0.05)
tune(2.2, S[1], g=0.6, mel=False, c0=1)
# s1: strain, pop, frantic spin
add(S[1], slide(200, 240, 0.5), 0.07)
add(S[1] + 0.5, thud(220, 0.15), 0.3)
add(S[1] + 0.5, whoosh(3.9, 15), 0.05)
t = S[1] + 0.5; k = 0
while t < S[2] - 0.05:                       # tune accelerating to double time
    beat = 0.4545 - 0.23 * min(1, (t - S[1] - 0.5))
    root, ch = PROG[(k // 4) % 4]
    add(t, pluck(root * (1, 1.5, 2, 1.5)[k % 4], 0.25, 12), 0.33)
    add(t, bells(0.08), 0.06)
    m = MEL[k % 32]
    if m: add(t, glock(m * 2, 0.3), 0.09)
    k += 1; t += beat
for i in range(14): add(S[1] + 1.5 + i * 0.2, whoosh(0.2, 8), 0.04)
# s2: still spinning, count, launch, thud, dizzy birds
tune(S[2], S[2] + 1.4, beat=0.227, g=0.8)
for i, f in enumerate((523.25, 659.25, 783.99)): add(S[2] + 0.4 + i * 0.3, glock(f * 2, 0.3), 0.12)
add(S[2] + 1.4, whoosh(0.6, 12), 0.1); add(S[2] + 1.4, slide(400, 1200, 0.5), 0.05)
add(S[2] + 1.95, thud(), 0.6)
add(S[2] + 2.2, slide(330, 300, 0.5), 0.05)
for i in range(8): add(S[2] + 2.9 + i * 0.17, tweet(2600 + 300 * (i % 3)), 0.04)
tune(S[2] + 3.2, S[3], g=0.5, mel=False, c0=2)
# s3: boop, slow-down glide, bag chimes, cadence
tune(S[3], S[3] + 0.6, beat=0.227, g=0.6, mel=False)
add(S[3] + 0.6, boop(), 0.35)
add(S[3] + 0.6, slide(880, 220, 0.7), 0.07)
scale = [349.23, 392.0, 440.0, 466.16, 523.25, 587.33, 659.25, 698.46, 783.99, 880.0, 932.33, 1046.5, 1174.66, 1396.91]
for i, f in enumerate(scale): add(S[3] + 1.3 + i * 0.16 + 0.3, glock(f, 0.4), 0.1)
tune(S[3] + 1.3, S[4], g=0.55, mel=False)
for f in (349.23, 440.0, 523.25, 698.46): add(S[3] + 3.6, glock(f, 1.0), 0.06)
# end card
for f in (87.31, 174.61, 349.23, 440.0, 523.25, 698.46): add(S[4], pluck(f, 2.4, 1.8), 0.12)
tune(S[4] + 0.45, T, g=0.85)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep59.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
