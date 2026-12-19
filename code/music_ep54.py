"""Soundtrack for ep54 (waterfall lookout, self-timer photo). Original bright rainforest bop in D major, ~120 bpm: marimba melody, plucked bass, shaker and woodblock. s0: birdsong chirps, timer beeps speeding up, camera shutter + flash at 1.9 s; s1: running pitter-patter, a trip 'whoop' at 1.05 s, THUD, beeps, shutter at 2.2 s, sad trombone slide; s2: calm stroll, slow beeps, cockatoo squawk + wing flaps at 1.7-2.3 s, shutter at 3.0 s; s3: hush, rising sparkle, crisp phone click at 1.8 s and a marimba ta-da; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep54")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(54)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def lp(s,k): return np.convolve(s,np.ones(k)/k,'same')
def marimba(f,d=0.5):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*4*f*t)*np.exp(-t*25))*np.exp(-t*7)*np.minimum(1,t*800)
def pluckb(f,d=0.3):
    t=env(d); return np.sin(2*np.pi*f*t)*np.exp(-t*6)*np.minimum(1,t*300)
def keys(fs,d=0.4):
    t=env(d); s=sum(np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t) for f in fs)/len(fs); return s*np.exp(-t*5)*np.minimum(1,t*500)
def shaker(d=0.08):
    t=env(d); s=rng.normal(size=len(t)); s=s-lp(s,2); return s*np.sin(np.pi*t/d)
def wood(f=900):
    t=env(0.08); return np.sin(2*np.pi*f*t)*np.exp(-t*60)
def kick(d=0.2):
    t=env(d); return np.sin(2*np.pi*(50+80*np.exp(-t*30))*t)*np.exp(-t*12)
def beep(f=1800,d=0.07):
    t=env(d); return np.sin(2*np.pi*f*t)*np.minimum(1,np.minimum(t,d-t)*400)
def shutter():
    t=env(0.18); s=rng.normal(size=len(t)); return s*(np.exp(-t*80)+0.6*np.exp(-np.maximum(0,t-0.07)*90)*(t>0.07))
def chirp(f0=3000,f1=4500,d=0.12):
    t=env(d); f=f0+(f1-f0)*t/d; ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.sin(np.pi*t/d)
def squawk(d=0.4):
    t=env(d); f=700+300*np.sin(2*np.pi*9*t); ph=2*np.pi*np.cumsum(f)/SR; s=np.sign(np.sin(ph))*0.5+0.3*rng.normal(size=len(t)); return lp(s,4)*np.sin(np.pi*t/d)
def flap(d=0.1):
    t=env(d); return lp(rng.normal(size=len(t)),8)*np.sin(np.pi*t/d)*2
def thud(d=0.35):
    t=env(d); return np.sin(2*np.pi*(40+90*np.exp(-t*25))*t)*np.exp(-t*10)+lp(rng.normal(size=len(t)),10)*np.exp(-t*30)
def slide(f0,f1,d,vib=6):
    t=env(d); f=f0*(f1/f0)**(t/d)*(1+0.02*np.sin(2*np.pi*vib*t)); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+0.4*np.sin(2*ph)+0.2*np.sin(3*ph))*np.sin(np.pi*t/d)
def whoop(d=0.3): return slide(300,900,d,0)
def click():
    t=env(0.06); return (np.sin(2*np.pi*3400*t)+rng.normal(size=len(t))*0.5)*np.exp(-t*100)
S=[0.0,3.8,8.2,12.6,16.6]
D2=73.42
PROG=[(D2,[293.66,369.99,440.0]),(D2*1.335,[392.0,493.88,587.33]),(D2*1.122,[329.63,415.3,493.88]),(D2*1.498,[440.0,554.37,659.25])]  # D G E A
MEL=[587.33,0,739.99,880.0, 739.99,0,587.33,0, 659.25,0,739.99,659.25, 587.33,0,493.88,0]
def groove(t0,t1,beat=0.5,g=1.0,mel=True,b0=0,drums=True):
    t=t0;k=0
    while t<t1-0.05:
        root,ch=PROG[(b0+k//8)%4]; e8=k%8
        if e8 in (0,4): add(t,pluckb(root),0.3*g)
        if e8 in (2,6): add(t,pluckb(root*1.5),0.16*g); add(t,keys(ch,0.3),0.08*g)
        if drums:
            add(t,shaker(),0.05*g)
            if e8 in (0,4): add(t,kick(),0.18*g)
            if e8 in (3,7): add(t,wood(),0.08*g)
        if mel and MEL[k%16]: add(t,marimba(MEL[k%16]),0.1*g)
        k+=1; t+=beat/2
def beeps(t0,t1,count):
    for k in range(count):
        f=(k/count)**0.6; add(t0+(t1-t0)*f,beep(1700+400*(k==count-1)),0.07)
# s0
for k,tt in enumerate((0.1,0.25,0.9,1.05)): add(tt,chirp(3000+k*200,4400),0.05)
groove(0.0,1.8,g=0.9)
beeps(0.5,1.85,10)
add(1.9,shutter(),0.35)
groove(2.2,S[1],g=0.7,b0=1)
add(2.7,marimba(1174.66,0.4),0.08); add(2.85,marimba(1108.73,0.5),0.08)
# s1
for k in range(8): add(S[1]+0.4+k*0.08,wood(1200+(k%2)*200),0.07)
add(S[1]+1.05,whoop(),0.1); add(S[1]+1.45,thud(),0.4)
beeps(S[1]+0.3,S[1]+2.15,10)
groove(S[1],S[1]+1.0,beat=0.45,g=0.6,b0=2,mel=False)
add(S[1]+2.2,shutter(),0.35)
add(S[1]+2.9,slide(392,196,0.8),0.08)
groove(S[1]+3.2,S[2],g=0.6,b0=0,mel=False)
# s2
groove(S[2],S[2]+2.9,beat=0.6,g=0.7,b0=1)
beeps(S[2]+0.25,S[2]+2.95,14)
add(S[2]+1.7,squawk(),0.12)
for k in range(5): add(S[2]+1.8+k*0.1,flap(),0.06)
add(S[2]+2.35,squawk(0.3),0.1)
add(S[2]+3.0,shutter(),0.35)
add(S[2]+3.5,slide(500,250,0.6),0.06)
# s3
add(S[3],keys([293.66,369.99,440.0],1.0),0.1)
for k in range(6): add(S[3]+0.6+k*0.18,marimba(587.33*(1.122**k),0.3),0.06)
add(S[3]+1.8,click(),0.4); add(S[3]+1.8,shutter(),0.2)
for k,f in enumerate((587.33,739.99,880.0,1174.66)): add(S[3]+1.95+k*0.08,marimba(f,0.8),0.14)
add(S[3]+2.6,squawk(0.25),0.06)
groove(S[3]+2.3,S[4],g=0.8,b0=0)
# end card
add(S[4],keys([293.66,369.99,440.0,587.33],1.2),0.14); add(S[4],pluckb(D2,0.6),0.35)
groove(S[4]+0.25,T,g=0.85,b0=0)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep54.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
