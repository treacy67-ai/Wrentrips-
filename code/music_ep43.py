"""Soundtrack for ep43 (Christmas gift wrapping). Original jolly festive tune in C major on synthesised glockenspiel and plucked bass with sleigh-bell shakers, paper-crinkle swishes as the wrapping paper folds, a sad 'wah-wah' horn on each '2 cm SHORT', frantic tape-rip noises and a busy minor loop while Leo patches it, a record-stop, a soft thump as Wren's gift drops into the bag, tissue-paper puffs, a sparkle chime on 'DONE.', a slide whistle for Leo, and a bright end-card groove. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep43")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(43)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def glock(f,d=0.5):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*2.76*f*t)+0.15*np.sin(2*np.pi*5.4*f*t))*np.exp(-t*6)*(1-np.exp(-t*800))
def pluck(f,d=0.4):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t))*np.exp(-t*6)*(1-np.exp(-t*300))
def keys(f,d=0.3):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t)+0.2*np.sin(6*np.pi*f*t))*np.exp(-t*7)*(1-np.exp(-t*400))
def kick(d=0.25):
    t=env(d); return np.sin(2*np.pi*(50+100*np.exp(-t*35))*t)*np.exp(-t*14)
def bells(d=0.12):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(3)/3,'same')
    return (w*0.6+0.4*np.sin(2*np.pi*5200*t)*np.sin(2*np.pi*37*t))*np.exp(-t*30)
def snare(d=0.18):
    t=env(d); return (rng.normal(size=len(t))*0.7+np.sin(2*np.pi*190*t))*np.exp(-t*22)
def crinkle(d=0.6):
    t=env(d); w=rng.normal(size=len(t)); m=(rng.random(len(t))<0.02).astype(float); m=np.convolve(m,np.exp(-np.arange(200)/30),'same')
    return w*np.clip(m,0,1)*np.sin(np.pi*t/d)
def rip(d=0.22):
    t=env(d); w=rng.normal(size=len(t)); buzz=np.sign(np.sin(2*np.pi*(90+300*t/d)*t))
    return (w*0.7+buzz*0.3)*np.minimum(1,t*80)*np.exp(-t*8)
def wah(f,d=0.5):
    t=env(d); ff=f*(1-0.06*t/d); ph=2*np.pi*np.cumsum(ff)/SR; s=np.sin(ph)+0.6*np.sin(2*ph)+0.4*np.sin(3*ph)+0.2*np.sin(4*ph)
    return s*(0.55+0.45*np.sin(2*np.pi*4*t))*np.minimum(1,t*20)*np.minimum(1,(d-t)*8)
def slide(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)+0.5*np.sin(2*ph)+0.33*np.sin(3*ph))*np.minimum(1,t*15)*np.minimum(1,(d-t)*6)
def whistle(f0,f1,d):
    t=env(d); f=f0+(f1-f0)*(t/d)+30*np.sin(2*np.pi*5*t); ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.minimum(1,t*30)*np.minimum(1,(d-t)*10)
def thump(d=0.3):
    t=env(d); return np.sin(2*np.pi*(80+60*np.exp(-t*30))*t)*np.exp(-t*18)
def puff(d=0.25):
    t=env(d); w=np.convolve(rng.normal(size=len(t)),np.ones(30)/30,'same'); return w*np.sin(np.pi*t/d)**2
S=[0.0,3.8,8.2,12.6,16.6]
C,F,G,Am=(130.81,[261.63,329.63,392.0]),(174.61,[261.63,349.23,440.0]),(196.0,[246.94,293.66,392.0]),(110.0,[220.0,261.63,329.63])
chords=[C,F,G,C]
mel=[659.25,783.99,880.0,783.99,659.25,0,523.25,587.33,659.25,0,587.33,523.25,587.33,659.25,587.33,0]
def tune(t0,t1,g=1.0,b8=0.21,melody=True):
    t=t0;k=0
    while t<t1-0.08:
        root,ch=chords[(k//8)%4]
        if k%4==0: add(t,kick(),0.25*g); add(t,pluck(root,0.4),0.4*g)
        if k%4==2: add(t,pluck(root*1.5,0.3),0.25*g); add(t,snare(),0.06*g)
        if k%2==1:
            for i,f in enumerate(ch): add(t+i*0.01,keys(f,0.2),0.035*g)
        add(t,bells(),0.05*g if k%2 else 0.03*g)
        if melody and mel[k%16]: add(t,glock(mel[k%16]*2,0.5),0.06*g)
        k+=1; t+=b8
# s0: festive tune from frame 0
tune(0.0,S[1])
add(S[0]+1.9,glock(1567.98,0.5),0.08)
# s1: lighter tune, paper crinkles on each fold, wah-wah on each 'short'
tune(S[1],S[2],0.6)
add(S[1]+0.2,crinkle(0.8),0.10); add(S[1]+2.3,crinkle(0.7),0.10)
for tt in (1.05,3.05):
    add(S[1]+tt,wah(233.08,0.35),0.07); add(S[1]+tt+0.35,wah(220.0,0.35),0.07); add(S[1]+tt+0.7,wah(207.65,0.6),0.08)
# s2: busy minor loop, tape rips, record-stop
chords_m=[Am,(87.31,[174.61,220.0,261.63])]
t=S[2];k=0
while t<S[2]+3.4:
    root,ch=chords_m[(k//8)%2]
    if k%2==0: add(t,kick(),0.26); add(t,pluck(root,0.25),0.38)
    add(t,bells(0.06),0.04)
    if k%4==2: add(t,snare(),0.1)
    add(t,glock(ch[k%3]*2,0.2),0.05)
    k+=1; t+=0.16
tt=0.4
while tt<3.0: add(S[2]+tt,rip(0.22),0.09); tt+=0.5
add(S[2]+3.45,slide(600,90,0.45),0.07)
add(S[2]+3.75,keys(392.0,0.5),0.08)
# s3: drop thump, tissue puffs, sparkle chime on DONE, slide whistle for Leo
add(S[3]+0.3,slide(1200,600,0.4),0.04); add(S[3]+0.7,thump(),0.35)
for tt in (0.85,1.15,1.45): add(S[3]+tt,puff(),0.12); add(S[3]+tt,glock(1046.5*(1+0.25*(tt>1)),0.3),0.04)
for i,f in enumerate((1567.98,2093.0,2637.0)): add(S[3]+2.0+i*0.08,glock(f,0.9),0.1)
for f in (261.63,329.63,392.0): add(S[3]+2.0,keys(f,1.2),0.05)
add(S[3]+2.35,whistle(500,1400,0.5),0.07)
# end card
for f in (130.81,261.63,329.63,392.0,523.25): add(S[4],keys(f,2.0),0.05)
add(S[4]+0.2,glock(1046.5,0.8),0.08)
tune(S[4]+0.3,T,0.7)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep43.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
