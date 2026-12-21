"""Soundtrack for ep56 (lake swan pedal boat). Original lilting lakeside waltz in G major, 3/4 at ~138 bpm: plucked harp-like arpeggios, oom-pah-pah bass, a whistly flute melody. s0: bottle 'click' at 0.9 s, a rising whirl as the boat starts spinning at 1.3 s; s1: the waltz speeds up and spins (fast whirl loops), three duck quacks as the ducklings overtake; s2: two swan honks while Leo yanks the neck, a fountain hiss and a big SPLOOSH at 2.0 s, sad trombone slide at 3.0 s; s3: a 'pop' at 0.95 s, a springy boing as the lever snaps straight, then the waltz returns calm with a harp glissando as the boat glides; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep56")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(56)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def pluck(f, d=0.6):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 5) * np.minimum(1, t * 600)
def bass(f, d=0.35):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 6) * np.minimum(1, t * 300)
def flute(f, d=0.35):
    t = env(d); vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t); ph = 2 * np.pi * np.cumsum(f * vib) / SR
    return (np.sin(ph) + 0.1 * np.sin(2 * ph) + 0.03 * rng.normal(size=len(t))) * np.minimum(1, t * 30) * np.minimum(1, (d - t) * 20)
def slide(f0, f1, d, wave_='sin'):
    t = env(d); f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.4 * np.sin(2 * ph) if wave_ == 'sin' else lp(np.sign(np.sin(ph)), 6)
    return s * np.sin(np.pi * t / d)
def click():
    t = env(0.05); return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 120) + rng.normal(size=len(t)) * np.exp(-t * 200) * 0.4
def quack(f=520):
    t = env(0.18); fr = f * (1 - 0.35 * t / 0.18); ph = 2 * np.pi * np.cumsum(fr) / SR
    s = lp(np.sign(np.sin(ph)) * (1 + np.sin(3 * ph)), 5); return s * np.sin(np.pi * t / 0.18) ** 0.5
def honk(f=330):
    t = env(0.32); ph = 2 * np.pi * np.cumsum(f * (1 + 0.08 * np.sin(2 * np.pi * 3 * t))) / SR
    return lp(np.sign(np.sin(ph)) + 0.6 * np.sign(np.sin(1.5 * ph)), 8) * np.sin(np.pi * t / 0.32)
def hiss(d):
    t = env(d); s = rng.normal(size=len(t)); return (s - lp(s, 4)) * np.minimum(1, t * 8) * np.minimum(1, (d - t) * 8)
def splash():
    t = env(0.9); s = lp(rng.normal(size=len(t)), 3); return s * np.exp(-t * 5) + np.sin(2 * np.pi * (90 + 200 * np.exp(-t * 20)) * t) * np.exp(-t * 10)
def popfx():
    t = env(0.08); return np.sin(2 * np.pi * (900 - 6000 * t) * t) * np.exp(-t * 50)
def boing():
    t = env(0.7); f = 180 + 60 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4); ph = 2 * np.pi * np.cumsum(f) / SR; return np.sin(ph) * np.exp(-t * 4)
S = [0.0, 3.8, 8.2, 12.6, 16.6]
G2 = 98.0
PROG = [(G2, [196.0, 246.94, 293.66]), (G2 * 1.335, [261.63, 329.63, 392.0]), (G2 * 1.122, [220.0, 261.63, 329.63]), (G2 * 1.498, [220.0, 293.66, 369.99])]  # G C Am D
MEL = [587.33, 0, 493.88, 523.25, 587.33, 659.25, 587.33, 0, 0, 493.88, 440.0, 392.0]
def waltz(t0, t1, beat=0.435, g=1.0, mel=True, m0=0):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[((k // 3) + m0) % 4]; b = k % 3
        if b == 0: add(t, bass(root), 0.32 * g)
        else:
            for j, f in enumerate(ch): add(t + j * 0.02, pluck(f * 2, 0.4), 0.06 * g)
        if mel and MEL[k % 12]: add(t, flute(MEL[k % 12] * 1.5 if k % 24 >= 12 else MEL[k % 12], beat * 0.95), 0.07 * g)
        k += 1; t += beat
# s0
waltz(0.0, S[1], g=0.85)
add(0.9, click(), 0.35)
add(1.3, slide(200, 900, 2.4), 0.06)
# s1: faster, whirling
waltz(S[1], S[2], beat=0.3, g=0.8, m0=1)
for k in range(5): add(S[1] + k * 0.85, slide(300, 1200, 0.8), 0.045)
for k, tq in enumerate((0.9, 1.6, 2.2)): add(S[1] + tq, quack(560 - k * 40), 0.12)
# s2
waltz(S[2], S[2] + 1.9, beat=0.435, g=0.6, m0=2, mel=False)
add(S[2] + 0.5, honk(330), 0.12); add(S[2] + 1.1, honk(300), 0.12)
add(S[2] + 0.2, hiss(2.0), 0.03)
add(S[2] + 2.0, splash(), 0.45)
add(S[2] + 3.0, slide(392, 262, 0.9, 'sq'), 0.08)
# s3
add(S[3] + 0.95, popfx(), 0.4); add(S[3] + 1.2, boing(), 0.2)
for k, f in enumerate([392.0, 493.88, 587.33, 783.99, 987.77, 1174.66, 1567.98]): add(S[3] + 1.35 + k * 0.05, pluck(f, 0.9), 0.07)
waltz(S[3] + 1.4, S[4], g=0.9, m0=0)
# end card
for f in (196.0, 246.94, 293.66, 392.0): add(S[4], pluck(f, 1.4), 0.1)
add(S[4], bass(G2, 0.7), 0.4)
waltz(S[4] + 0.435, T, g=0.85, m0=0)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep56.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
