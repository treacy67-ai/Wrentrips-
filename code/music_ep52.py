"""Soundtrack for ep52 (Christmas Day kitchen pavlova). Original festive bop in F major, ~120 bpm: sleigh-bell shaker, glockenspiel melody, plucked bass and soft kick. s0: oven 'ding', proud melody, then a long deflating 'pfff' with a sad trombone-ish slide at 2.2 s; s1: piping-bag squirts rising in pitch, a wobble, then a FLOMP; s2: tense tiptoe pizzicato, three CRACKs that get bigger plus tinkling crumbs; s3: hush, pieces plinking into a glass bowl, then a bright glockenspiel 'ta-da' with bells; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep52")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(52)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def lp(s,k): return np.convolve(s,np.ones(k)/k,'same')
def glock(f,d=0.5):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*12))*np.exp(-t*6)*np.minimum(1,t*600)
def pluckb(f,d=0.3):
    t=env(d); return np.sin(2*np.pi*f*t)*np.exp(-t*6)*np.minimum(1,t*300)
def piano(fs,d=0.4):
    t=env(d); s=sum(np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t) for f in fs)/len(fs); return s*np.exp(-t*5)*np.minimum(1,t*500)
def bells(d=0.12):
    t=env(d); s=rng.normal(size=len(t)); s=s-lp(s,2); return s*np.exp(-t*30)*(1+0.5*np.sin(2*np.pi*6000*t))
def kick(d=0.2):
    t=env(d); return np.sin(2*np.pi*(50+80*np.exp(-t*30))*t)*np.exp(-t*12)
def slide(f0,f1,d,vib=6):
    t=env(d); f=f0*(f1/f0)**(t/d)*(1+0.02*np.sin(2*np.pi*vib*t)); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+0.4*np.sin(2*ph)+0.2*np.sin(3*ph))*np.sin(np.pi*t/d)
def hiss(d):
    t=env(d); s=rng.normal(size=len(t)); s=s-lp(s,4); return s*np.exp(-t*2.5)*np.minimum(1,t*50)
def squirt(f=300,d=0.2):
    t=env(d); s=lp(rng.normal(size=len(t)),10)*3; return s*np.sin(2*np.pi*(f+f*2*t/d)*t)*np.sin(np.pi*t/d)
def flomp(d=0.5):
    t=env(d); return (lp(rng.normal(size=len(t)),14)*3+np.sin(2*np.pi*(90+60*np.exp(-t*20))*t))*np.exp(-t*9)
def crack(d=0.25,b=1.0):
    t=env(d); s=rng.normal(size=len(t)); return s*np.exp(-t*(40/b))*(1+0.8*np.sin(2*np.pi*1800*t))
def plink(f=1800,d=0.12):
    t=env(d); return np.sin(2*np.pi*f*t)*np.exp(-t*30)
S=[0.0,3.8,8.2,12.6,16.6]
F3=174.61
PROG=[(F3,[349.23,440.0,523.25]),(F3*1.122*0.891*1.335,[466.16,587.33,698.46]),(F3*1.498/1.0,[392.0,523.25,659.25]),(F3,[349.23,440.0,523.25])]  # F Bb C F
MEL=[698.46,0,659.25,587.33, 523.25,0,587.33,0, 659.25,698.46,783.99,0, 698.46,0,0,0]
def groove(t0,t1,beat=0.5,g=1.0,mel=True,b0=0,drums=True):
    t=t0;k=0
    while t<t1-0.05:
        root,ch=PROG[(b0+k//8)%4]; e8=k%8
        if e8 in (0,4): add(t,pluckb(root/2),0.3*g)
        if e8 in (2,6): add(t,pluckb(root*0.75),0.2*g); add(t,piano(ch,0.3),0.1*g)
        if drums:
            add(t,bells(),0.05*g)
            if e8 in (0,4): add(t,kick(),0.22*g)
        if mel and MEL[k%16]: add(t,glock(MEL[k%16]*2),0.07*g)
        k+=1; t+=beat/2
# s0
add(0.0,glock(1396.9,0.9),0.12)
groove(0.0,2.2,g=0.9)
add(2.2,hiss(1.2),0.08); add(2.3,slide(392,196,1.1),0.08)
add(3.1,piano([349.23,415.3,523.25],0.6),0.08)
# s1
groove(S[1],S[1]+2.9,beat=0.46,g=0.75,b0=1)
for k in range(10): add(S[1]+0.25+k*0.23,squirt(220+k*40),0.07)
add(S[1]+2.5,slide(300,340,0.4,vib=12),0.04)
add(S[1]+3.25,flomp(),0.35); add(S[1]+3.4,slide(330,160,0.6),0.05)
# s2: tiptoe
for k in range(8): add(S[2]+0.2+k*0.14*1.0,pluckb(523.25 if k%2 else 440.0,0.12),0.12)
for i,(tc,b) in enumerate(((1.2,1.0),(1.75,1.5),(2.25,2.2))):
    add(S[2]+tc,crack(0.3,b),0.12+0.06*i)
    for k in range(4+4*i): add(S[2]+tc+0.05+k*0.06,plink(1500+rng.uniform(0,1500)),0.04)
add(S[2]+2.6,slide(500,250,0.7),0.05)
groove(S[2]+2.9,S[3],beat=0.5,g=0.6,mel=False,b0=2)
# s3
add(S[3],piano([349.23,440.0,523.25],1.0),0.1)
for k in range(8): add(S[3]+0.1+k*0.1+0.35,plink(2000+k*120,0.15),0.06)
for k,f in enumerate((698.46,880.0,1046.5,1396.9)): add(S[3]+1.2+k*0.08,glock(f,0.7),0.13)
for k in range(10): add(S[3]+1.2+k*0.06,bells(0.2),0.05)
groove(S[3]+1.4,S[4],g=0.85,b0=0)
# end card
add(S[4],piano([349.23,440.0,523.25,698.46],1.2),0.15); add(S[4],pluckb(F3/2,0.6),0.35)
groove(S[4]+0.25,T,g=0.85,b0=0)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep52.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
