"""Soundtrack for ep42 (park picnic, ants). Original bouncy ukulele-style picnic tune in G major, a tiny staccato 'ant march' of high pizzicato taps, napkin 'shoo' whooshes synced to Leo's flaps, tuba-ish steps as the sandwiches are carried off, a tense minor loop on the bench with a ladder clack, a record-stop, a sparkle chime for the sugar cube, a slide-whistle for Leo, and a bright end-card groove. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep42")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(42)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def uke(f,d=0.35):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.5*np.sin(4*np.pi*f*t)+0.25*np.sin(6*np.pi*f*t)+0.1*np.sin(8*np.pi*f*t))*np.exp(-t*9)*(1-np.exp(-t*500))
def bass(f,d=0.4):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.25*np.sin(4*np.pi*f*t))*np.exp(-t*5)*(1-np.exp(-t*200))
def tuba(f,d=0.25):
    t=env(d); s=np.sign(np.sin(2*np.pi*f*t))*0.4+np.sin(2*np.pi*f*t); s=np.convolve(s,np.ones(20)/20,'same'); return s*np.minimum(1,t*60)*np.exp(-t*6)
def kick(d=0.25):
    t=env(d); return np.sin(2*np.pi*(50+100*np.exp(-t*35))*t)*np.exp(-t*14)
def hat(d=0.05):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(4)/4,'same'); return w*np.exp(-t*80)
def snare(d=0.18):
    t=env(d); return (rng.normal(size=len(t))*0.7+np.sin(2*np.pi*190*t))*np.exp(-t*22)
def tap(f=2200,d=0.04):
    t=env(d); return np.sin(2*np.pi*f*t)*np.exp(-t*120)
def whoosh(d=0.3):
    t=env(d); w=rng.normal(size=len(t)); k=np.ones(12)/12; w=np.convolve(w,k,'same'); return w*np.sin(np.pi*t/d)**2
def slide(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)+0.5*np.sin(2*ph)+0.33*np.sin(3*ph))*np.minimum(1,t*15)*np.minimum(1,(d-t)*6)
def whistle(f0,f1,d):
    t=env(d); f=f0+(f1-f0)*(t/d)+30*np.sin(2*np.pi*5*t); ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.minimum(1,t*30)*np.minimum(1,(d-t)*10)
def bell(f=1318.5,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*5)
def clack(d=0.12):
    t=env(d); return (rng.normal(size=len(t))*0.6+np.sin(2*np.pi*900*t))*np.exp(-t*45)
S=[0.0,3.8,8.2,12.6,16.6]
chords=[(98.0,[196.0,246.94,293.66]),(130.81,[261.63,329.63,392.0]),(146.83,[293.66,369.99,440.0]),(98.0,[196.0,246.94,293.66])]
mel=[587.33,0,493.88,587.33,659.25,0,587.33,0,493.88,440.0,392.0,0,440.0,493.88,440.0,0]
def tune(t0,t1,g=1.0,b8=0.22,melody=True):
    t=t0;k=0
    while t<t1-0.08:
        root,ch=chords[(k//8)%4]
        if k%4==0: add(t,kick(),0.28*g); add(t,bass(root,0.4),0.4*g)
        if k%4==2: add(t,bass(root*1.5,0.3),0.25*g); add(t,snare(),0.07*g)
        for i,f in enumerate(ch): add(t+i*0.012,uke(f,0.25),0.03*g if k%2 else 0.045*g)
        add(t,hat(),0.04*g)
        if melody and mel[k%16]: add(t,uke(mel[k%16]*2,0.3),0.07*g)
        k+=1; t+=b8
def march(t0,t1,g=0.05,step=0.11):
    t=t0;k=0
    while t<t1: add(t,tap(2200 if k%2 else 2600),g); t+=step; k+=1
# s0: picnic tune + ant taps from 0.3s
tune(0.0,S[1]); march(S[0]+0.3,S[1],0.04)
add(S[0]+2.1,uke(1174.66,0.3),0.1)
# s1: tune, shoo whooshes, tuba steps as each sandwich leaves
tune(S[1],S[2],0.7); march(S[1],S[2],0.03)
for p in (0.3,0.75,1.2,1.65): add(S[1]+p,whoosh(0.3),0.12)
for c,f in zip((1.3,2.1,2.9),(98.0,87.31,73.42)):
    for j in range(4): add(S[1]+c+j*0.18,tuba(f*(1 if j%2==0 else 1.12),0.18),0.12)
# s2: tense minor loop, faster ant taps, ladder clack, record-stop
chords_m=[(110.0,[220.0,261.63,329.63]),(87.31,[174.61,220.0,261.63])]
t=S[2];k=0
while t<S[2]+3.4:
    root,ch=chords_m[(k//8)%2]
    if k%2==0: add(t,kick(),0.28); add(t,bass(root,0.25),0.38)
    add(t,hat(),0.05)
    if k%4==2: add(t,snare(),0.1)
    add(t,uke(ch[k%3]*2,0.15),0.06)
    k+=1; t+=0.18
march(S[2]+0.1,S[2]+3.4,0.045,0.08)
add(S[2]+1.85,clack(),0.25); add(S[2]+1.95,clack(),0.15)
add(S[2]+3.45,slide(600,90,0.45),0.07)
add(S[2]+3.7,uke(392.0,0.6),0.08)
# s3: sparkle chime, gentle pad, march fading away, slide whistle for Leo
add(S[3]+0.35,bell(1567.98,0.9),0.16); add(S[3]+0.45,bell(2093.0,0.9),0.12); add(S[3]+0.55,bell(2637.0,0.9),0.08)
for f in (196.0,246.94,293.66): add(S[3]+0.4,uke(f,1.4),0.06)
t=S[3]+0.6;k=0
while t<S[3]+3.6: add(t,tap(2400 if k%2 else 2800),0.05*max(0.1,1-(t-S[3])/3.6)); t+=0.11; k+=1
add(S[3]+2.5,whistle(500,1400,0.5),0.07)
# end card
for f in (98.0,196.0,246.94,293.66,392.0): add(S[4],uke(f,2.0),0.06)
add(S[4]+0.2,bell(1174.66),0.08)
tune(S[4]+0.3,T,0.7)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep42.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
