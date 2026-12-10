"""Soundtrack for ep45 (ice rink penguin). Original frosty 3/4 waltz in D major: music-box melody over oom-pah-pah with glockenspiel sparkles; a wobbling detuned waltz as Leo's feet go, a slide-whistle fall and THUD; Plan A: a creeping slow pizzicato with three whooshes as tiny skaters zoom past; Plan B: rising slide whistle, frantic fast waltz, a spinning whirl, SPLAT and a sad trombone; Wren's move: harp glissando, smooth graceful waltz with sleigh-bell shimmer, a twirl sparkle and a smug two-note chime; warm end-card waltz. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep45")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(45)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def box(f,d=0.7):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*3.01*f*t))*np.exp(-t*4)*(1-np.exp(-t*900))
def glock(f,d=0.9):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*5)
def pizz(f,d=0.25):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t))*np.exp(-t*18)*(1-np.exp(-t*600))
def keys(f,d=0.3):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t)+0.2*np.sin(6*np.pi*f*t))*np.exp(-t*6)*(1-np.exp(-t*400))
def kick(d=0.25):
    t=env(d); return np.sin(2*np.pi*(50+100*np.exp(-t*35))*t)*np.exp(-t*14)
def bells(d=0.25):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(3)/3,'same'); return w*np.exp(-t*20)*(1+np.sin(2*np.pi*30*t))
def whoosh(d=0.6):
    t=env(d); w=rng.normal(size=len(t)); k=np.convolve(w,np.ones(20)/20,'same'); return k*np.sin(np.pi*t/d)**2*4
def slide(f0,f1,d,vib=0.0):
    t=env(d); f=f0*(f1/f0)**(t/d)*(1+vib*np.sin(2*np.pi*7*t)); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.minimum(1,t*30)*np.minimum(1,(d-t)*10)
def thud(d=0.4):
    t=env(d); return (np.sin(2*np.pi*(40+90*np.exp(-t*25))*t)+0.4*np.convolve(rng.normal(size=len(t)),np.ones(40)/40,'same')*6)*np.exp(-t*12)
def splat(d=0.3):
    t=env(d); return (rng.normal(size=len(t))*0.7+np.sin(2*np.pi*(180*np.exp(-t*15)+50)*t))*np.exp(-t*16)
def tromb(f,d):
    t=env(d); ph=2*np.pi*np.cumsum(f*(1+0.02*np.sin(2*np.pi*6*t)))/SR; return (np.sin(ph)+0.5*np.sin(2*ph)+0.3*np.sin(3*ph))*np.minimum(1,t*20)*np.minimum(1,(d-t)*8)
S=[0.0,3.8,8.2,12.6,16.6]
D,G,A,Bm=[146.83,185.0,220.0],[196.0,246.94,293.66],[220.0,277.18,329.63],[246.94,293.66,369.99]
mel=[587.33,0,739.99,880.0,0,739.99,783.99,0,659.25,739.99,0,0,587.33,0,659.25,739.99,783.99,659.25,587.33,0,0,554.37,0,0]
def waltz(t0,t1,beat=0.32,g=1.0,detune=0.0,bell=False,sparkle=True):
    t=t0;k=0;chs=[D,G,A,D,Bm,G,A,D]
    while t<t1-0.05:
        ch=chs[(k//3)%8]; dt=1+detune*np.sin(k*1.7)
        if k%3==0: add(t,pizz(ch[0]/2*dt,0.35),0.22*g); add(t,kick(0.15),0.08*g)
        else:
            for f in ch: add(t,keys(f*dt,0.2),0.035*g)
        if mel[k%24]: add(t,box(mel[k%24]*dt,0.7),0.07*g)
        if sparkle and k%6==0: add(t,glock(mel[k%24]*2 if mel[k%24] else 1760,0.8),0.02*g)
        if bell: add(t,bells(),0.02*g)
        k+=1; t+=beat
# s0: waltz from frame 0, wobble when the feet go, slide-whistle fall + THUD
waltz(0.0,1.6)
waltz(1.6,2.35,detune=0.04)
add(1.6,slide(600,640,0.75,vib=0.06),0.05)
add(2.3,slide(900,180,0.4),0.08)
add(2.65,thud(),0.6)
for k,f in enumerate((1568,1318.5,1568)): add(2.8+k*0.18,glock(f,0.5),0.04)
add(3.05,box(880.0,0.6),0.04); add(3.25,box(739.99,0.6),0.04)
# s1: creeping slow pizzicato, sweat, zooms
c=[146.83,0,164.81,0,146.83,0,130.81,0]
for k in range(11): add(S[1]+0.1+k*0.4,pizz(c[k%8] or 220.0,0.3),0.16 if c[k%8] else 0.06)
for k in range(4): add(S[1]+0.3+k*1.1,keys(587.33 if k%2 else 554.37,0.5),0.025)
for t0 in (0.6,1.7,2.7): add(S[1]+t0,whoosh(0.7),0.18); add(S[1]+t0+0.1,bells(0.4),0.03)
add(S[1]+3.3,slide(400,300,0.5),0.04)
# s2: let go: rising whistle, frantic waltz, spin whirl, SPLAT, sad trombone
add(S[2]+0.3,slide(300,1200,0.3),0.07)
waltz(S[2]+0.5,S[2]+1.6,beat=0.16,g=0.9)
for k in range(6): add(S[2]+1.6+k*0.13,slide(500,900,0.12),0.04)
add(S[2]+1.6,whoosh(0.8),0.15)
add(S[2]+2.4,slide(1000,200,0.3),0.07)
add(S[2]+2.7,splat(),0.45); add(S[2]+2.7,thud(),0.4)
for k,f in enumerate((233.08,220.0,207.65)): add(S[2]+3.0+k*0.3,tromb(f,0.32),0.06)
add(S[2]+3.9,tromb(196.0,0.5),0.06)
# s3: harp gliss, graceful waltz with sleigh bells, twirl sparkle, smug chime
for k,f in enumerate([293.66,369.99,440,587.33,739.99,880,1174.66,1479.98]): add(S[3]+k*0.04,glock(f,0.8),0.03)
waltz(S[3]+0.3,S[4],beat=0.3,g=0.9,bell=True)
for k in range(10): add(S[3]+1.5+k*0.08,glock(1174.66*(1.06**k),0.5),0.025)
add(S[3]+2.5,box(1174.66,0.8),0.08); add(S[3]+2.68,box(1479.98,0.9),0.08)
# end card: warm waltz
for f in (146.83,220.0,293.66,369.99): add(S[4],keys(f,1.5),0.05)
waltz(S[4]+0.15,T,beat=0.3,g=0.9,bell=True)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep45.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
