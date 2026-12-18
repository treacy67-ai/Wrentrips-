"""Soundtrack for ep53 (packing night, suitcase won't close). Original late-night bedroom bop in G major, ~112 bpm: music-box melody, plucked bass, soft brush-snare and finger snaps. s0: clock tick-tock intro, sneaky melody, lid squeaks down then a BOING at 1.7 s; s1: four bouncy jumps (rising boings), a zip sweep, then a huge BOING at 2.85 s and sock whooshes; s2: six strap tugs with rising zips, a creaky 'breathing' wobble, then SNAP at 3.0 s and a sad slide; s3: hush, quick 'fwip' for each rolled item, a satisfying CLICK at 2.3 s and a music-box ta-da; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep53")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(53)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def lp(s,k): return np.convolve(s,np.ones(k)/k,'same')
def mbox(f,d=0.6):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*10))*np.exp(-t*5)*np.minimum(1,t*800)
def pluckb(f,d=0.3):
    t=env(d); return np.sin(2*np.pi*f*t)*np.exp(-t*6)*np.minimum(1,t*300)
def keys(fs,d=0.4):
    t=env(d); s=sum(np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t) for f in fs)/len(fs); return s*np.exp(-t*5)*np.minimum(1,t*500)
def brush(d=0.15):
    t=env(d); s=rng.normal(size=len(t)); s=s-lp(s,3); return s*np.exp(-t*25)
def snap(d=0.05):
    t=env(d); s=rng.normal(size=len(t)); return s*np.exp(-t*120)
def kick(d=0.2):
    t=env(d); return np.sin(2*np.pi*(50+80*np.exp(-t*30))*t)*np.exp(-t*12)
def tick(f=2500):
    t=env(0.03); return np.sin(2*np.pi*f*t)*np.exp(-t*200)
def boing(f0=120,d=0.5,depth=0.6):
    t=env(d); f=f0*(1+depth*np.exp(-t*6)*np.sin(2*np.pi*14*t)); ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.exp(-t*4)*np.minimum(1,t*400)
def slide(f0,f1,d,vib=6):
    t=env(d); f=f0*(f1/f0)**(t/d)*(1+0.02*np.sin(2*np.pi*vib*t)); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+0.4*np.sin(2*ph)+0.2*np.sin(3*ph))*np.sin(np.pi*t/d)
def zipp(d=0.4,up=True):
    t=env(d); s=rng.normal(size=len(t)); s=s-lp(s,3); rate=np.cumsum(40+(120 if up else -20)*t/d)/SR; return s*(0.5+0.5*np.sign(np.sin(2*np.pi*rate*1.0)))*np.sin(np.pi*t/d)
def whoosh(d=0.35):
    t=env(d); return lp(rng.normal(size=len(t)),6)*np.sin(np.pi*t/d)*2
def crk(d=0.6):
    t=env(d); f=180+40*np.sin(2*np.pi*3*t); ph=2*np.pi*np.cumsum(f)/SR; return np.sign(np.sin(ph))*np.sin(np.pi*t/d)*(0.5+0.5*np.sin(2*np.pi*31*t))
def snapbig(d=0.35):
    t=env(d); s=rng.normal(size=len(t)); return (s*np.exp(-t*30)+np.sin(2*np.pi*(200+300*np.exp(-t*40))*t)*np.exp(-t*15))
def fwip(f=900,d=0.1):
    t=env(d); s=lp(rng.normal(size=len(t)),3); return s*np.sin(2*np.pi*(f+f*3*t/d)*t)*np.sin(np.pi*t/d)
def click(d=0.08):
    t=env(d); return (np.sin(2*np.pi*3200*t)+rng.normal(size=len(t))*0.5)*np.exp(-t*90)
S=[0.0,3.8,8.2,12.6,16.6]
G2=98.0
PROG=[(G2,[392.0,493.88,587.33]),(G2*1.335,[523.25,659.25,783.99]),(G2*1.498,[587.33,739.99,880.0]),(G2,[392.0,493.88,587.33])]  # G C D G
MEL=[783.99,0,880.0,987.77, 783.99,0,659.25,0, 739.99,0,880.0,0, 783.99,0,0,587.33]
def groove(t0,t1,beat=0.536,g=1.0,mel=True,b0=0,drums=True):
    t=t0;k=0
    while t<t1-0.05:
        root,ch=PROG[(b0+k//8)%4]; e8=k%8
        if e8 in (0,4): add(t,pluckb(root),0.3*g)
        if e8 in (2,6): add(t,pluckb(root*1.5),0.18*g); add(t,keys(ch,0.3),0.09*g)
        if drums:
            add(t,brush(),0.04*g)
            if e8 in (0,4): add(t,kick(),0.2*g)
            if e8 in (2,6): add(t,snap(),0.12*g)
        if mel and MEL[k%16]: add(t,mbox(MEL[k%16]),0.08*g)
        k+=1; t+=beat/2
# s0: clock ticks + groove, squeak down, BOING
for k in range(4): add(0.0+k*0.5,tick(2500 if k%2 else 2000),0.12)
groove(0.0,1.7,g=0.9)
add(0.5,slide(400,300,1.0,vib=10),0.03)
add(1.7,boing(110,0.7,0.8),0.32)
groove(2.1,S[1],g=0.7,mel=False)
add(2.4,mbox(1174.66,0.5),0.07); add(2.55,mbox(1108.73,0.6),0.07)
# s1: jumps
for i,j in enumerate((0.3,0.9,1.5,2.1)): add(S[1]+j+0.3,boing(140+i*30,0.35,0.5),0.22); add(S[1]+j+0.3,kick(),0.15)
add(S[1]+0.3,zipp(2.3),0.04)
groove(S[1],S[1]+2.8,beat=0.5,g=0.6,mel=True,b0=1,drums=False)
add(S[1]+2.85,boing(80,1.0,1.0),0.4)
for k in range(5): add(S[1]+2.9+k*0.07,whoosh(0.3),0.05)
add(S[1]+3.55,slide(500,300,0.5),0.05)
# s2: straps
for k in range(6): add(S[2]+0.3+k*0.32,zipp(0.25),0.06); add(S[2]+0.3+k*0.32,pluckb(392.0*(1.12**k),0.2),0.12)
add(S[2]+2.2,crk(0.8),0.05)
add(S[2]+3.0,snapbig(),0.35)
for k in range(4): add(S[2]+3.05+k*0.05,whoosh(0.25),0.04)
add(S[2]+3.5,slide(392,196,0.8),0.07)
# s3: rolls, click, ta-da
add(S[3],keys([392.0,493.88,587.33],1.0),0.1)
for i in range(14): add(S[3]+0.25+i*0.09,fwip(700+i*60),0.06)
add(S[3]+2.3,click(),0.4); add(S[3]+2.3,kick(),0.15)
for k,f in enumerate((783.99,987.77,1174.66,1567.98)): add(S[3]+2.45+k*0.08,mbox(f,0.8),0.12)
groove(S[3]+2.6,S[4],g=0.8,b0=0)
# end card
add(S[4],keys([392.0,493.88,587.33,783.99],1.2),0.14); add(S[4],pluckb(G2,0.6),0.35)
groove(S[4]+0.27,T,g=0.85,b0=0)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep53.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
