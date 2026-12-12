"""Soundtrack for ep47 (sushi train). Original perky pentatonic tune in D (koto-style plucks over a light taiko and shaker groove, conveyor-belt hum underneath); s0: belt hum, swoosh + SWIPE at the snatch, sad two-note droop; s1: tiptoe suspense with three swipes, each a step higher; s2: grab, GULP, rising fire-alarm slide, sizzle and taiko hits; s3: tablet beep, bright DING, bullet-train whoosh with a braking squeal, then a little fanfare; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep47")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(47)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def koto(f,d=0.5):
    t=env(d); fb=f*(1+0.012*np.exp(-t*30))
    ph=2*np.pi*np.cumsum(fb)/SR
    return (np.sin(ph)+0.5*np.sin(2*ph)+0.25*np.sin(3*ph))*np.exp(-t*7)*(1-np.exp(-t*800))
def taiko(d=0.35):
    t=env(d); return np.sin(2*np.pi*(60+80*np.exp(-t*25))*t)*np.exp(-t*9)
def shaker(d=0.06):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*70)
def glock(f,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*5)
def slide(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.minimum(1,t*30)*np.minimum(1,(d-t)*10)
def swoosh(d=0.35):
    t=env(d); w=rng.normal(size=len(t)); w=np.convolve(w,np.ones(8)/8,'same'); return w*np.sin(np.pi*t/d)**2
def hum(d):
    t=env(d); return (np.sin(2*np.pi*55*t)+0.3*np.sin(2*np.pi*110*t))*(0.8+0.2*np.sin(2*np.pi*3*t))
def gulp(d=0.25):
    t=env(d); return np.sin(2*np.pi*(400*np.exp(-t*10)+90)*t)*np.exp(-t*12)
def sizzle(d):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(4)/4,'same'); return w*np.minimum(1,t*10)*np.minimum(1,(d-t)*4)
def beep(f=1400,d=0.09):
    t=env(d); return np.sign(np.sin(2*np.pi*f*t))*0.5*np.minimum(1,(d-t)*60)
S=[0.0,3.8,8.2,12.6,16.6]
D,G,A=[73.42,146.83,220.0],[98.0,146.83,246.94],[110.0,164.81,277.18]
mel=[587.33,659.25,739.99,0,880.0,739.99,659.25,0,587.33,0,493.88,587.33,659.25,0,0,0,
     739.99,880.0,987.77,0,880.0,739.99,659.25,739.99,587.33,0,659.25,0,587.33,0,0,0]
def groove(t0,t1,beat=0.2,g=1.0,mel_on=True):
    t=t0;k=0;chs=[D,D,G,G,A,A,D,D]
    while t<t1-0.05:
        ch=chs[(k//4)%8]
        if k%4==0: add(t,taiko(),0.35*g)
        if k%2==0: add(t,koto(ch[0],0.4),0.12*g)
        else:
            for f in ch[1:]: add(t,koto(f*2,0.25),0.03*g)
        add(t,shaker(),0.03*g)
        if mel_on and mel[k%32]: add(t,koto(mel[k%32],0.45),0.10*g)
        k+=1; t+=beat
add(0,hum(16.6),0.05)
# s0: tune from frame 0, snatch at 1.0, sad droop
groove(0.0,1.0)
add(0.7,swoosh(0.35),0.25); add(1.0,slide(900,1500,0.12),0.08)
add(1.3,koto(659.25,0.5),0.12); add(1.6,koto(587.33,0.5),0.12); add(1.9,koto(554.37,0.9),0.12)
groove(2.2,S[1],g=0.7)
# s1: tiptoe suspense, three swipes rising
for k in range(22): add(S[1]+k*0.2,shaker(0.04),0.05)
for k in range(11): add(S[1]+k*0.4,koto([146.83,164.81,146.83,138.59][k%4],0.35),0.15)
for i,ts in enumerate((0.8,1.95,3.1)):
    add(S[1]+ts-0.3,swoosh(0.35),0.3); add(S[1]+ts,slide(800*1.15**i,1400*1.15**i,0.12),0.09); add(S[1]+ts,taiko(0.2),0.25)
add(S[1]+3.7,koto(277.18,0.4),0.12); add(S[1]+3.95,koto(261.63,0.6),0.12)
# s2: grab, gulp, fire alarm, sizzle
add(S[2]+0.6,koto(880,0.3),0.1)
add(S[2]+1.3,gulp(),0.6)
add(S[2]+1.5,slide(300,2000,0.6),0.09); add(S[2]+1.5,taiko(),0.5)
for k in range(6): add(S[2]+1.6+k*0.15,beep(1600 if k%2 else 1200,0.1),0.05)
add(S[2]+1.6,sizzle(1.0),0.12)
groove(S[2]+2.5,S[3],g=0.65)
# s3: beep, DING, train whoosh, brake, fanfare
add(S[3]+0.55,beep(1800,0.07),0.12)
add(S[3]+0.6,glock(1760,0.9),0.15); add(S[3]+0.68,glock(2217,0.9),0.1)
add(S[3]+0.9,swoosh(0.9),0.4); add(S[3]+0.95,slide(400,900,0.85),0.05)
add(S[3]+1.65,slide(2400,1900,0.25),0.03)
for k,f in enumerate((587.33,739.99,880.0,1174.66)): add(S[3]+1.9+k*0.1,koto(f,0.6 if k<3 else 1.0),0.14)
groove(S[3]+2.4,S[4],g=0.7,mel_on=False)
# end card
for f in (146.83,293.66,369.99,440.0): add(S[4],koto(f,1.2),0.08)
groove(S[4]+0.1,T,beat=0.22,g=0.9)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep47.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
