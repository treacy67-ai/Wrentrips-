"""Soundtrack for ep51 (beach ice-cream kiosk, 38°C). Original sunny beach-bop in C major, ~112 bpm: plucked ukulele-style chords (Karplus-Strong), a marimba melody, shaker and soft kick. s0: kiosk bell, then the first 'plink' drip; s1: groove speeds up, wet lick squelches and accelerating drip plinks; s2: sandy running footsteps, two whoosh+PLOP scoops, a hopeful rise, then a SPLAT and a sad descending slide; s3: music drops to a hush, a long bubbly straw SLURP, then a bright marimba 'ta-da'; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep51")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(51)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def lp(s,k): return np.convolve(s,np.ones(k)/k,'same')
def pluck(f,d=0.5):
    N=int(SR/f); buf=rng.uniform(-1,1,N); m=int(SR*d); y=np.zeros(m)
    for i in range(m):
        y[i]=buf[i%N]; buf[i%N]=0.497*(buf[i%N]+buf[(i+1)%N])
    return y
def uke(fs,d=0.45,strum=0.012):
    s=np.zeros(int(SR*(d+strum*len(fs))))
    for k,f in enumerate(fs):
        p=pluck(f,d); i=int(k*strum*SR); s[i:i+len(p)]+=p
    return s/len(fs)
def marimba(f,d=0.35):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.25*np.sin(2*np.pi*4*f*t)*np.exp(-t*30))*np.exp(-t*9)*np.minimum(1,t*400)
def bass(f,d=0.3):
    t=env(d); return np.sin(2*np.pi*f*t)*np.exp(-t*4)*np.minimum(1,t*300)
def shaker(d=0.06):
    t=env(d); s=rng.normal(size=len(t)); return (s-lp(s,3))*np.sin(np.pi*t/d)
def kick(d=0.2):
    t=env(d); return np.sin(2*np.pi*(50+80*np.exp(-t*30))*t)*np.exp(-t*12)
def plink(f=1400,d=0.15):
    t=env(d); fr=f*(1+1.2*np.exp(-t*40)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*25)
def squelch(d=0.18):
    t=env(d); s=lp(rng.normal(size=len(t)),12)*3; return s*np.sin(2*np.pi*(300+500*t/d)*t)*np.sin(np.pi*t/d)
def whoosh(d=0.35):
    t=env(d); s=rng.normal(size=len(t)); s=s-lp(s,6); return s*np.sin(np.pi*t/d)**2
def plop(d=0.25):
    t=env(d); f=500*np.exp(-t*10)+120; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)
def splat(d=0.4):
    t=env(d); return (lp(rng.normal(size=len(t)),8)*2.5+0.6*np.sin(2*np.pi*140*t))*np.exp(-t*12)
def step(d=0.07):
    t=env(d); return lp(rng.normal(size=len(t)),6)*3*np.exp(-t*50)
def slide(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+0.3*np.sin(2*ph))*np.sin(np.pi*t/d)*(1+0.3*np.sin(2*np.pi*6*t))
def slurp(d=1.1):
    t=env(d); s=lp(rng.normal(size=len(t)),5); g=0.5+0.5*np.sign(np.sin(2*np.pi*(9+6*t)*t)); return s*g*np.sin(np.pi*t/d)*1.6
def bell(f,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*5)
S=[0.0,3.8,8.2,12.6,16.6]
C3=130.81
PROG=[(C3,[261.63,329.63,392.0,523.25]),(C3*1.335,[349.23,440.0,523.25,698.46]),(C3*1.498,[392.0,493.88,587.33,783.99]),(C3*1.122,[293.66,349.23,440.0,587.33])]  # C F G Dm
MEL=[659.25,0,783.99,0, 880.0,783.99,659.25,0, 587.33,0,659.25,523.25, 587.33,0,0,0]
def groove(t0,t1,beat=0.535,g=1.0,mel=True,b0=0,drums=True):
    t=t0;k=0
    while t<t1-0.05:
        root,ch=PROG[(b0+k//8)%4]; e8=k%8
        if e8 in (0,3,6): add(t,bass(root/2*2 if e8!=3 else root*1.5),0.25*g)
        if e8 in (0,2,3,5,6): add(t,uke(ch,0.4),0.11*g)
        if drums:
            add(t,shaker(),0.03*g)
            if e8 in (0,4): add(t,kick(),0.25*g)
        if mel and MEL[k%16]: add(t,marimba(MEL[k%16]),0.08*g)
        k+=1; t+=beat/2
# s0
add(0.0,bell(1318.5,0.6),0.06)
groove(0.0,S[1],g=0.9)
add(2.0,plink(1500),0.12)
for k in range(4): add(2.4+k*0.38,plink(1300+k*90),0.07)
# s1: faster, drippier
groove(S[1],S[2],beat=0.46,g=0.8,b0=1)
for tt in (0.45,1.3,2.15,3.0): add(S[1]+tt,squelch(),0.12)
tt=0.0
while tt<4.3:
    add(S[1]+tt,plink(1100+rng.uniform(0,900),0.1),0.05); tt+=max(0.07,0.38-0.08*tt)
# s2
groove(S[2],S[2]+3.5,beat=0.42,g=0.65,mel=False,b0=2)
for k in range(int((2.55-0.35)/0.13)): add(S[2]+0.35+k*0.13,step(),0.1)
for tf in (1.0,1.8):
    add(S[2]+tf,whoosh(),0.1); add(S[2]+tf+0.55,plop(),0.25)
add(S[2]+2.7,slide(400,800,0.4),0.05)
add(S[2]+3.85,splat(),0.3); add(S[2]+3.95,slide(500,180,0.5),0.06)
# s3: hush, slurp, ta-da
add(S[3],uke(PROG[0][1],1.0),0.08)
add(S[3]+0.5,slurp(1.1),0.12)
for k,f in enumerate((523.25,659.25,783.99,1046.5)): add(S[3]+2.6+k*0.09,marimba(f,0.5),0.14)
add(S[3]+2.6,bell(1046.5,1.2),0.06)
groove(S[3]+2.6,S[4],g=0.85,b0=0)
# end card
add(S[4],uke([261.63,329.63,392.0,523.25],1.2),0.15); add(S[4],bass(C3,0.6),0.3)
groove(S[4]+0.27,T,g=0.85,b0=0)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep51.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
