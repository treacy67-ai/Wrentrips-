"""Soundtrack for ep65 (New Year's Eve fireworks on the harbour). Original bouncy party tune in G major at 128 bpm: plucked bass, bell-synth lead, claps.
s0: sparkly bell flourish at 0.0 s, small firework pops at 0.6/1.5/2.6/3.3 s, cocky 'ta-da' at 2.0 s ('I'm filming ALL of it!'); s1 (phone POV): ticking countdown blips every 0.3 s from 0.35 s rising in pitch, big boom at 3.35 s (midnight), error 'bonk' at 3.45 s (Storage Full), sad trombone slide at 3.75 s ('NOOO!'); s2: frantic delete clicks 0.25-1.7 s, success chime at 1.75 s, low-battery beeps from 2.45 s, power-down slide at 3.0 s, muffled firework thuds he's missing; s3: warm swell and a rapid barrage of firework crackles and booms, 'wow' sparkle at 1.7 s, record-stop at 2.7 s ('Did anyone FILM that?!'); warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR = 44100; T = 19.8; n = int(SR * T); out = np.zeros(n)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "ep65")); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(65)
def add(t0, sig, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if 0 <= i < n: out[i:j] += sig[:j - i] * g
def env(d): return np.arange(int(SR * d)) / SR
def lp(s, k): return np.convolve(s, np.ones(k) / k, 'same')
def pluck(f, d=0.25):
    t = env(d); s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .4), (3, .2)))
    return s * np.exp(-t * 12) * (1 - np.exp(-t * 900))
def bell(f, d=0.6):
    t = env(d); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8)) * np.exp(-t * 5) * (1 - np.exp(-t * 1500))
def kick():
    t = env(0.18); return np.sin(2 * np.pi * np.cumsum(110 * np.exp(-t * 22) + 50) / SR) * np.exp(-t * 16)
def clap():
    t = env(0.12); s = rng.normal(size=len(t)); return (s - lp(s, 5)) * np.exp(-t * 40)
def slide(f0, f1, d, wob=0.0):
    t = env(d); f = np.geomspace(f0, f1, len(t)) * (1 + wob * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.06)
def boom(d=1.2):
    t = env(d); low = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 3) + 30) / SR) * np.exp(-t * 4)
    return low + lp(rng.normal(size=len(t)), 20) * np.exp(-t * 5) * 1.2
def crackle(d=1.0):
    t = env(d); s = rng.normal(size=len(t)) * (rng.random(len(t)) < 0.02); return (s - lp(s, 3)) * 3 * np.exp(-t * 2.5) * np.minimum(1, t / 0.15)
def pop_():
    t = env(0.3); return lp(rng.normal(size=len(t)), 6) * np.exp(-t * 18) + 0.5 * np.sin(2 * np.pi * 180 * t) * np.exp(-t * 20)
def whistle(d=0.45):
    t = env(d); f = np.linspace(1400, 2600, len(t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.5
def blip(f, d=0.08):
    t = env(d); return np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 30) * 0.5
def click():
    t = env(0.03); s = rng.normal(size=len(t)); return (s - lp(s, 3)) * np.exp(-t * 200)
def stop(d=0.5):
    return slide(520, 70, d) * np.linspace(1, 0.3, int(SR * d))

S = [0.0, 3.8, 8.2, 12.6, 16.6]; B = 60 / 128
G, C, D, Em = (98.0, [392.0, 493.88, 587.33]), (130.81, [523.25, 659.25, 783.99]), (146.83, [587.33, 739.99, 880.0]), (164.81, [659.25, 783.99, 987.77])
PROG = [G, D, Em, C]
MEL = [783.99, 0, 987.77, 880.0, 783.99, 0, 659.25, 0, 739.99, 880.0, 0, 587.33, 739.99, 0, 0, 0,
       659.25, 0, 783.99, 987.77, 1174.7, 0, 987.77, 0, 1046.5, 987.77, 880.0, 0, 783.99, 0, 0, 0]
def groove(t0, t1, g=1.0, mel=True, c0=0):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, ch = PROG[(k // 4 + c0) % len(PROG)]; b = k % 4
        add(t, pluck(root * (1, 2, 1.5, 2)[b], 0.3), 0.35 * g)
        if b in (0, 2): add(t, kick(), 0.22 * g)
        else: add(t, clap(), 0.1 * g)
        if b in (1, 3):
            for f in ch: add(t + B / 2, pluck(f, 0.15), 0.04 * g)
        if mel:
            for h in (0, 1):
                m = MEL[(2 * k + h) % 32]
                if m: add(t + h * B / 2, bell(m, 0.45), 0.09 * g)
        k += 1; t += B
def fw(t0, g=1.0):                      # whistle up then burst
    add(t0 - 0.45, whistle(), 0.05 * g); add(t0, boom(), 0.22 * g); add(t0 + 0.1, crackle(), 0.08 * g)
# s0
for i, f in enumerate((783.99, 987.77, 1174.7, 1568.0)): add(i * 0.06, bell(f, 0.8), 0.12)
groove(0.0, S[1], g=0.9)
for t0 in (0.6, 1.5, 2.6, 3.3): add(t0, pop_(), 0.12); add(t0 + 0.05, crackle(0.6), 0.04)
for i, f in enumerate((587.33, 783.99)): add(2.0 + i * 0.12, bell(f, 0.4), 0.2)
# s1: countdown
groove(S[1], S[1] + 3.3, g=0.45, mel=False, c0=2)
for i in range(10): add(S[1] + 0.35 + 0.3 * i, blip(440 * 2 ** (i / 12)), 0.08)
add(S[1] + 3.35, boom(1.4), 0.45); add(S[1] + 3.4, crackle(1.0), 0.12)
add(S[1] + 3.45, slide(300, 220, 0.25), 0.12)
add(S[1] + 3.75, slide(330, 240, 0.65, 0.04), 0.14)
# s2: delete clicks, chime, low battery, power-down
groove(S[2], S[2] + 2.9, g=0.55, mel=False, c0=0)
for k in range(14): add(S[2] + 0.25 + k * 0.1, click(), 0.25)
for i, f in enumerate((783.99, 987.77, 1174.7)): add(S[2] + 1.75 + i * 0.08, bell(f, 0.6), 0.12)
for k in range(3): add(S[2] + 2.45 + k * 0.18, blip(880, 0.1), 0.08)
add(S[2] + 3.0, slide(600, 60, 0.5), 0.12)
for t0 in (1.2, 1.7, 2.3, 2.8, 3.0, 3.4, 3.7, 3.9): add(S[2] + t0, lp(boom(0.8), 12), 0.18)
# s3: finale barrage
groove(S[3], S[3] + 2.7, g=0.8, c0=0)
for t0 in (0.3, 0.7, 0.9, 1.3, 1.5, 1.8, 2.1, 2.2, 2.5, 2.6): fw(S[3] + t0, 0.9)
for i in range(6): add(S[3] + 1.7 + i * 0.07, bell(1174.7 * 2 ** (i / 12 * 2), 0.5), 0.06)
add(S[3] + 2.7, stop(), 0.22); add(S[3] + 2.7, kick(), 0.3)
for t0 in (2.9, 3.2, 3.3): fw(S[3] + t0, 0.6)
# end card
for f in (49.0, 98.0, 196.0, 392.0, 493.88, 587.33): add(S[4], pluck(f, 0.8), 0.15)
for i, f in enumerate((783.99, 987.77, 1174.7, 1568.0)): add(S[4] + i * 0.08, bell(f, 1.0), 0.1)
groove(S[4] + 0.4, T, g=0.85)
out *= np.minimum(1, (T - np.arange(n) / SR) / 0.8); out = out / np.abs(out).max() * 0.8
w = wave.open(os.path.join(OUT, 'music_ep65.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
