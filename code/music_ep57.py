"""Soundtrack for ep57 (hotel lift, close-doors button). Original easy-listening 'lift muzak' bossa in F major at 120 bpm: soft electric-piano Fmaj7-Dm7-Gm7-C7 comping, a bossa bass, shaker and a vibraphone melody. s0: a tiny button beep on every one of Leo's 38 presses; s1: faster beeps, a BONK at 1.3 s, all twelve floor buttons light up as a rising beep cascade, an 'uh-oh' two-note, Wren's tip-tap footsteps and a door whoosh; s2: the muzak slows and droops, a lift DING at every floor (0.1, 1.3, 2.5 s), a quick-step jog as Wren passes, a question sting; s3: a bright DING and a happy chord as the lobby doors open, the bossa returns brighter; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep57")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(57)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def epiano(f, d=0.9):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 8) + 0.15 * np.sin(2 * np.pi * 7 * f * t) * np.exp(-t * 20)) * np.exp(-t * 2.5) * np.minimum(1, t * 400)
def vib(f, d=0.5):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 10)) * np.exp(-t * 4) * (1 + 0.2 * np.sin(2 * np.pi * 6 * t)) * np.minimum(1, t * 500)
def bass(f, d=0.4):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 5) * np.minimum(1, t * 300)
def shaker():
    t = env(0.06); s = rng.normal(size=len(t)); return (s - lp(s, 3)) * np.exp(-t * 60)
def beep(f=1800, d=0.05):
    t = env(d); return np.sin(2 * np.pi * f * t) * np.minimum(1, t * 2000) * np.minimum(1, (d - t) * 2000)
def ding(f=1318.5):
    t = env(1.4); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 6)) * np.exp(-t * 2.2)
def dingdong(f1=1318.5, f2=1046.5):
    return np.concatenate([ding(f1)[:int(SR * 0.35)], np.zeros(0)]), ding(f2)
def bonk():
    t = env(0.4); return np.sin(2 * np.pi * (220 * np.exp(-t * 6)) * t * 4) * np.exp(-t * 12) + lp(rng.normal(size=len(t)), 4) * np.exp(-t * 30) * 0.6
def whoosh(d=0.8):
    t = env(d); s = lp(rng.normal(size=len(t)), 30); return s * np.sin(np.pi * t / d) * 3
def step():
    t = env(0.07); return np.sin(2 * np.pi * 900 * t) * np.exp(-t * 90) + rng.normal(size=len(t)) * np.exp(-t * 150) * 0.3
def slide(f0, f1, d):
    t = env(d); f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return lp(np.sign(np.sin(ph)), 6) * np.sin(np.pi * t / d)
S = [0.0, 3.8, 8.2, 12.6, 16.6]
CH = [(87.31, [220.0, 261.63, 329.63]), (73.42, [174.61, 220.0, 261.63]), (98.0, [174.61, 233.08, 293.66]), (65.41, [164.81, 233.08, 293.66])]  # Fmaj7 Dm7 Gm7 C7
MEL = [440.0, 0, 523.25, 0, 493.88, 466.16, 0, 440.0, 392.0, 0, 349.23, 0, 392.0, 440.0, 0, 0]
def bossa(t0, t1, beat=0.5, g=1.0, mel=True, pitch=1.0, c0=0):
    t = t0; k = 0
    while t < t1 - 0.05:
        bar = k // 4; root, ch = CH[(bar + c0) % 4]; b = k % 4
        if b == 0: add(t, bass(root * pitch), 0.35 * g)
        if b == 1: add(t + beat * 0.5, bass(root * 1.5 * pitch, 0.3), 0.25 * g)
        if b == 2: add(t, bass(root * 1.5 * pitch), 0.3 * g)
        if b in (0, 2) or (b == 1 and k % 8 == 5):
            off = beat * 0.5 if b == 1 else 0
            for j, f in enumerate(ch): add(t + off + j * 0.012, epiano(f * pitch, 0.6), 0.05 * g)
        add(t, shaker(), 0.05 * g); add(t + beat * 0.5, shaker(), 0.03 * g)
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 16]
                if m: add(t + h * beat * 0.5, vib(m * 2 * pitch, 0.5), 0.06 * g)
        k += 1; t += beat
# s0: muzak + a beep per press
bossa(0.0, S[1], g=0.9)
for i in range(1, 39): add(0.3 + i * 3.1 / 38, beep(1800, 0.035), 0.05)
# s1
bossa(S[1], S[1] + 1.3, g=0.8, c0=1)
for i in range(10): add(S[1] + i * 0.11, beep(1900, 0.035), 0.06)
add(S[1] + 1.3, bonk(), 0.5)
for i in range(12): add(S[1] + 1.4 + i * 0.03, beep(900 + i * 110, 0.05), 0.06)
add(S[1] + 2.0, vib(659.25, 0.3), 0.12); add(S[1] + 2.25, vib(523.25, 0.6), 0.12)
for i in range(7): add(S[1] + 2.75 + i * 0.17, step(), 0.15)
bossa(S[1] + 2.4, S[2], g=0.7, c0=2, mel=False)
add(S[1] + 3.35, whoosh(0.9), 0.04)
# s2: droopy, slower muzak with dings
bossa(S[2], S[3], beat=0.6, g=0.65, pitch=0.94, c0=0)
for t0 in (0.1, 1.3, 2.5):
    add(S[2] + t0, ding(1318.5)[:int(SR * 0.3)], 0.22); add(S[2] + t0 + 0.3, ding(1046.5), 0.22)
    add(S[2] + t0 + 0.1, whoosh(0.35), 0.025)
for i in range(6): add(S[2] + 2.6 + i * 0.13, step(), 0.15)
add(S[2] + 3.4, slide(330, 520, 0.4), 0.06)
# s3: bright ding, happy chord, brighter muzak
add(S[3] + 0.2, ding(1568.0)[:int(SR * 0.3)], 0.25); add(S[3] + 0.5, ding(1318.5), 0.25)
for f in (349.23, 440.0, 523.25, 659.25): add(S[3] + 0.5, epiano(f, 1.4), 0.08)
bossa(S[3] + 0.5, S[4], beat=0.46, g=0.9, c0=0)
add(S[3] + 2.3, vib(880.0, 0.4), 0.1); add(S[3] + 2.45, vib(1046.5, 0.6), 0.1)
# end card
for f in (174.61, 220.0, 261.63, 329.63, 440.0): add(S[4], epiano(f, 1.6), 0.08)
add(S[4], bass(87.31, 0.8), 0.4)
bossa(S[4] + 0.5, T, g=0.85, c0=0)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep57.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
