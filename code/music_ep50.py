"""Soundtrack for ep50 (bowling alley, Wren's ramp strike). Original retro bowling-alley lounge funk in E minor, ~120 bpm (round synth bass, electric-organ stabs, hi-hats, claps, a cheeky lead riff); s0: ball rumble down the lane, a gutter 'clunk' and a sad slide-whistle droop; s1: three whooshing spin throws, three rumbles and three gutter clunks, the groove gets twitchier; s2: run-up footsteps, a rising whoop, a long squeaky slide, pins wobbling (wooden tocks), no crash, a 'FOUL' buzzer; s3: ramp rattle, a tiny slow rumble with the music almost stopping (suspense ticks), then a big pin crash and a strike fanfare; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep50")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(50)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def lp(s,k): return np.convolve(s,np.ones(k)/k,'same')
def bass(f,d=0.22):
    t=env(d); return np.tanh(2*(np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t)))*np.exp(-t*5)*(1-np.exp(-t*400))
def organ(fs,d=0.18):
    t=env(d); s=sum(np.sin(2*np.pi*f*t)+0.5*np.sin(4*np.pi*f*t)+0.3*np.sin(6*np.pi*f*t) for f in fs)/len(fs)
    return s*(1+0.2*np.sin(2*np.pi*6*t))*np.minimum(1,t*200)*np.minimum(1,(d-t)*60)
def lead(f,d=0.2):
    t=env(d); ph=2*np.pi*f*t; return (np.sign(np.sin(ph))*0.3+np.sin(ph))*np.exp(-t*4)*np.minimum(1,t*300)
def hat(d=0.04):
    t=env(d); return (rng.normal(size=len(t))-lp(rng.normal(size=len(t)),4))*np.exp(-t*90)
def clap(d=0.12):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*35)
def kick(d=0.2):
    t=env(d); return np.sin(2*np.pi*(50+90*np.exp(-t*30))*t)*np.exp(-t*12)
def rumble(d):
    t=env(d); s=lp(rng.normal(size=len(t)),60)*6; return s*(0.6+0.4*np.sin(2*np.pi*9*t))*np.minimum(1,t*10)*np.minimum(1,(d-t)*10)
def clunk(d=0.25):
    t=env(d); return (np.sin(2*np.pi*90*t)+0.6*lp(rng.normal(size=len(t)),20)*3)*np.exp(-t*18)
def slide_whistle(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)
def whoosh(d=0.3):
    t=env(d); s=rng.normal(size=len(t)); s=s-lp(s,6); return s*np.sin(np.pi*t/d)**2
def step(d=0.06):
    t=env(d); return lp(rng.normal(size=len(t)),15)*4*np.exp(-t*60)
def squeak(d):
    t=env(d); f=1800+300*np.sin(2*np.pi*13*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,t*30)*np.minimum(1,(d-t)*20)
def tock(f=700,d=0.12):
    t=env(d); return np.sin(2*np.pi*f*t)*np.exp(-t*40)
def buzz(d=0.45):
    t=env(d); return np.sign(np.sin(2*np.pi*95*t))*np.minimum(1,(d-t)*30)*np.minimum(1,t*200)
def crash(d=1.0):
    t=env(d); s=rng.normal(size=len(t))*np.exp(-t*5)*0.5
    for k in range(26):
        tt=rng.uniform(0,0.45); f=rng.uniform(500,1300); i=int(tt*SR); m=int(0.1*SR)
        if i+m<len(s): s[i:i+m]+=np.sin(2*np.pi*f*np.arange(m)/SR)*np.exp(-np.arange(m)/SR*45)*0.9
    return s
def bell(f,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*4)
S=[0.0,3.8,8.2,12.6,16.6]
E=82.41; PROG=[(E,[329.63,392.0,493.88]),(E*1.335,[440.0,523.25,659.25]),(E*1.189,[392.0,493.88,587.33]),(E*1.498,[369.99,493.88,587.33])]  # Em Am G B
RIFF=[659.25,0,783.99,659.25, 0,587.33,0,493.88, 523.25,0,493.88,440.0, 493.88,0,0,0]
def groove(t0,t1,beat=0.5,g=1.0,mel=True,b0=0,drums=True):
    t=t0;k=0
    while t<t1-0.05:
        root,ch=PROG[(b0+k//8)%4]; e8=k%8
        if e8 in (0,3,5): add(t,bass(root if e8!=5 else root*2),0.28*g)
        if e8 in (2,6): add(t,organ(ch,beat*0.35),0.07*g)
        if drums:
            add(t,hat(),0.025*g)
            if e8 in (0,4): add(t,kick(),0.3*g)
            if e8 in (2,6): add(t,clap(),0.05*g)
        if mel and RIFF[k%16]: add(t,lead(RIFF[k%16],beat*0.45),0.045*g)
        k+=1; t+=beat/2
# s0
groove(0.0,S[1],g=0.9)
add(0.55,whoosh(),0.1); add(1.03,rumble(1.15),0.1)
add(1.4,clunk(),0.25); add(2.2,slide_whistle(900,300,0.7),0.07)
# s1: twitchier
groove(S[1],S[2],beat=0.46,g=0.75,b0=1)
for sw,hit in zip((0.25,1.55,2.85),(1.25,2.6,3.8)):
    add(S[1]+sw+0.25,whoosh(0.35),0.12); add(S[1]+sw+0.48,rumble(1.1),0.09); add(S[1]+hit,clunk(),0.22)
add(S[1]+2.9,slide_whistle(700,350,0.5),0.05)
# s2
groove(S[2],S[2]+1.15,g=0.7,mel=False,b0=2)
for k in range(5): add(S[2]+0.55+k*0.12,step(),0.12)
add(S[2]+0.9,slide_whistle(300,1200,0.35),0.07)
add(S[2]+1.15,squeak(1.2),0.05); add(S[2]+1.15,rumble(1.2),0.12)
for k in range(8): add(S[2]+2.35+k*0.12,tock(650+90*(k%3)),0.08*(1-k/9))
add(S[2]+2.6,buzz(),0.1)
add(S[2]+3.0,rumble(1.0),0.07); add(S[2]+3.5,clunk(),0.18)
groove(S[2]+2.9,S[3],g=0.55,b0=3)
# s3: suspense
add(S[3]+0.05,whoosh(0.4),0.06)
for k in range(4): add(S[3]+0.65+k*0.07,tock(1200,0.05),0.05)
add(S[3]+1.0,rumble(1.65),0.06)
for k in range(8): add(S[3]+1.0+k*0.2,tock(1500 if k%2 else 1100,0.05),0.06)
add(S[3]+1.0,slide_whistle(200,180,1.6)*0,0)
add(S[3]+2.65,crash(),0.35); add(S[3]+2.65,kick(0.4),0.4)
for k,f in enumerate((659.25,783.99,987.77,1318.5)): add(S[3]+2.9+k*0.09,bell(f,0.7 if k<3 else 1.2),0.12)
groove(S[3]+3.0,S[4],g=0.9,b0=0)
# end card
add(S[4],organ([329.63,392.0,493.88,659.25],1.0),0.1); add(S[4],bass(E,0.6),0.3)
groove(S[4]+0.25,T,g=0.85,b0=0)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep50.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
