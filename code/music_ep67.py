"""Soundtrack for ep67 (caravan park, reversing the campervan). Original easy road-trip tune in G major at 120 bpm: banjo-ish plucks, boom-chick bass, brushed snare.
s0: banjo flourish at 0.0 s, idling engine rumble, cocky two-note at 2.0 s ('It's got a camera, Gran.');
s1: reversing beeper on every reverse run (0.25-1.05, 1.62-2.0, 2.48-2.78 s), CLONK on each post hit (1.05, 2.0, 2.78 s), engine revs on forwards runs, sad slide at 3.35 s ('Is it in?');
s2: slow beeper 0.1-2.3 s, QUACK at 0.8 s, HONK at 1.7 s, quack chorus 2.3-3.1 s, cheeky bloop at 3.15 s;
s3: 'ding' on the sign at 0.2 s, engine vroom away 0.65 s, back-in vroom 1.55 s, triumphant chime at 2.55 s ('FIRST GO!'), groove returns;
warm reprise and one last quack on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep67")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(67)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def banjo(f, d=0.35):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .6), (3, .4), (4, .25), (5, .15)))
    return s * np.exp(-t * 12) * (1 - np.exp(-t * 1500))
def bass(f, d=0.3):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 8) * (1 - np.exp(-t * 600))
def brush():
    t = env(0.12); s = rng.normal(size=len(t)); return (s - lp(s, 5)) * np.exp(-t * 30) * 0.8
def kick():
    t = env(0.18); return np.sin(2 * np.pi * np.cumsum(100 * np.exp(-t * 22) + 45) / SR) * np.exp(-t * 16)
def beep(f=1050, d=0.12):
    t = env(d); return np.sign(np.sin(2 * np.pi * f * t)) * 0.5 * np.minimum(1, t / 0.004) * np.minimum(1, (d - t) / 0.004)
def clonk():
    t = env(0.45); s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * r) for f, r in ((420, 9), (1130, 14), (1870, 20)))
    return s * 0.6 + np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 12) + 50) / SR) * np.exp(-t * 10)
def engine(d, f0=38, f1=38, g=1.0):
    t = env(d); f = np.linspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph) * 0.3 + lp(rng.normal(size=len(t)), 40) * 0.6
    return lp(s, 20) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.15) * g
def quack(f0=520, d=0.22):
    t = env(d); f = f0 * (1 - 0.35 * t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    s = 2 * ((ph / (2 * np.pi)) % 1) - 1; s = s - lp(s, 6) * 0.6
    return s * np.minimum(1, t / 0.01) * np.exp(-t * 6) * (1 + 0.5 * np.sin(2 * np.pi * 30 * t))
def honk(d=0.5):
    t = env(d); s = 0
    for f in (392, 494):
        ph = 2 * np.pi * f * t; s = s + np.sign(np.sin(ph)) * 0.3 + np.sin(ph) * 0.3
    return lp(s, 4) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.03)
def slide(f0, f1, d):
    t = env(d); f = np.geomspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.4 * np.sin(2 * ph)) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.06)
def chime(f, d=0.8):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 8)) * np.exp(-t * 4)

S = [0.0, 3.8, 8.2, 12.6, 16.6]; B = 0.5
G_, C_, D_, Em = (98.0, [392.0, 493.88, 587.33]), (130.81, [523.25, 659.25, 783.99]), (146.83, [587.33, 739.99, 880.0]), (82.41, [659.25, 783.99, 987.77])
PROG = [G_, G_, C_, G_, G_, Em, D_, G_]
MEL = [783.99, 0, 987.77, 880.0, 783.99, 0, 659.25, 0, 783.99, 0, 880.0, 0, 987.77, 0, 0, 0,
       1046.5, 0, 987.77, 880.0, 783.99, 0, 659.25, 587.33, 659.25, 0, 783.99, 0, 783.99, 0, 0, 0]
def groove(t0, t1, g=1.0, mel=True, c0=0):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 2 + c0) % len(PROG)]
        add(t, bass(root if k % 2 == 0 else root * 1.5, 0.35), 0.3 * g)
        if k % 2 == 0: add(t, kick(), 0.15 * g)
        add(t + B / 2, brush(), 0.05 * g)
        for i, f in enumerate(ch): add(t + B / 2 + i * 0.01, banjo(f, 0.2), 0.045 * g)
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 32]
                if m: add(t + h * B / 2, banjo(m, 0.35), 0.11 * g)
        k += 1; t += B
# s0
for i, f in enumerate((392.0, 493.88, 587.33, 783.99)): add(i * 0.06, banjo(f, 0.6), 0.16)
groove(0.0, S[1], g=0.9)
add(0.0, engine(S[1], 30, 30), 0.05)
for i, f in enumerate((587.33, 783.99)): add(2.0 + i * 0.13, banjo(f, 0.5), 0.2)
# s1: beep beep CLONK x3
groove(S[1], S[2], g=0.45, mel=False, c0=2)
for a, b in ((0.25, 1.05), (1.62, 2.0), (2.48, 2.78)):
    tt = a
    while tt < b - 0.05: add(S[1] + tt, beep(), 0.09); tt += 0.24
for h in (1.05, 2.0, 2.78): add(S[1] + h, clonk(), 0.4)
for a, b in ((1.2, 1.55), (2.12, 2.42), (2.9, 3.25)): add(S[1] + a, engine(b - a + 0.1, 40, 70), 0.14)
add(S[1] + 0.25, engine(0.8, 35, 45), 0.08)
add(S[1] + 3.35, slide(440, 330, 0.5), 0.1)
# s2: reversing camera + ducks
groove(S[2] + 0.1, S[3], g=0.35, mel=False, c0=4)
tt = 0.1
while tt < 2.25: add(S[2] + tt, beep(1050, 0.1), 0.06); tt += 0.36
add(S[2] + 0.8, quack(560), 0.35); add(S[2] + 1.05, quack(500), 0.25)
add(S[2] + 1.7, honk(), 0.3)
for k in range(12): add(S[2] + 2.3 + k * 0.07 + 0.03 * (k % 3), quack(440 + 60 * (k % 4), 0.18), 0.18)
add(S[2] + 3.15, slide(500, 700, 0.2), 0.08); add(S[2] + 3.35, slide(600, 450, 0.25), 0.08)
# s3: Wren's way
add(S[3] + 0.2, chime(1567.98), 0.15); add(S[3] + 0.32, chime(2093.0), 0.1)
add(S[3] + 0.65, engine(0.8, 45, 110), 0.18)
add(S[3] + 1.55, engine(1.0, 90, 40), 0.16)
for i, f in enumerate((783.99, 987.77, 1174.66, 1567.98)): add(S[3] + 2.55 + i * 0.08, chime(f, 0.9), 0.1)
groove(S[3] + 2.55, S[4], g=0.8)
for k in range(3): add(S[3] + 1.0 + k * 0.15, quack(500 + 40 * k, 0.15), 0.08)
# end card
for f in (49.0, 98.0, 196.0, 392.0, 493.88, 587.33): add(S[4], banjo(f, 0.9), 0.12)
groove(S[4] + 0.3, T, g=0.85)
add(S[4] + 2.0, quack(560), 0.15)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep67.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
