"""Soundtrack for ep44 (cinema chips). Original hushed 'quiet scene' film music: soft sustained strings pad and a slow music-box melody in A minor, tiny crinkles on Leo's packet, a loud crinkle stab, tiptoe pizzicato for Plan A with a crinkle on each tug and breathy 'shh' noises as the heads turn, a tense rising drone, a POP and pattering chips for Plan B, a torch 'click', a big cinematic boom with rumble for KA-BOOM (Wren's crunches hidden underneath), a smug two-note chime, and a warm end-card groove. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep44")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(44)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def box(f,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*3.01*f*t))*np.exp(-t*4)*(1-np.exp(-t*900))
def pad(fs,d):
    t=env(d); s=sum(np.sin(2*np.pi*f*t+0.3*np.sin(2*np.pi*5*t))+0.5*np.sin(2*np.pi*f*1.003*t) for f in fs)
    return s*np.minimum(1,t/0.4)*np.minimum(1,(d-t)/0.4)/len(fs)
def pizz(f,d=0.25):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t))*np.exp(-t*18)*(1-np.exp(-t*600))
def keys(f,d=0.3):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t)+0.2*np.sin(6*np.pi*f*t))*np.exp(-t*6)*(1-np.exp(-t*400))
def kick(d=0.25):
    t=env(d); return np.sin(2*np.pi*(50+100*np.exp(-t*35))*t)*np.exp(-t*14)
def hat(d=0.05):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*90)
def crinkle(d=0.4):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(4)/4,'same')
    m=(rng.random(len(t))<0.01).astype(float); m=np.convolve(m,np.exp(-np.arange(300)/40),'same')
    return w*np.clip(m,0,1)*np.sin(np.pi*t/d)
def shh(d=0.5):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(6)/6,'same'); return w*np.sin(np.pi*t/d)**2
def pop(d=0.2):
    t=env(d); return (rng.normal(size=len(t))*0.6+np.sin(2*np.pi*(220*np.exp(-t*20)+60)*t))*np.exp(-t*25)
def tick(d=0.04):
    t=env(d); return np.sin(2*np.pi*2500*t)*np.exp(-t*120)
def slide(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)+0.5*np.sin(2*ph))*np.minimum(1,t*15)*np.minimum(1,(d-t)*6)
def boom(d=2.0):
    t=env(d); w=np.convolve(rng.normal(size=len(t)),np.ones(60)/60,'same')*8
    return (np.sin(2*np.pi*(35+80*np.exp(-t*8))*t)+w)*np.exp(-t*1.8)*np.minimum(1,t*200)
def crunch(d=0.12):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*40)
S=[0.0,3.8,8.2,12.6,16.6]
Am,F,C,E=[220.0,261.63,329.63],[174.61,220.0,261.63],[196.0,261.63,329.63],[164.81,207.65,246.94]
mel=[659.25,0,523.25,587.33,659.25,0,783.99,659.25,587.33,0,523.25,493.88,440.0,0,0,0]
def quiet(t0,t1,g=1.0):
    t=t0;k=0;chs=[Am,F,C,E]
    while t<t1-0.1:
        if k%8==0: add(t,pad(chs[(k//8)%4],min(2.5,t1-t)),0.10*g)
        if mel[k%16]: add(t,box(mel[k%16]*2,0.8),0.05*g)
        k+=1; t+=0.3
# s0: hushed film music from frame 0, small crinkles then a loud crinkle stab
quiet(0.0,S[1])
for tt in (0.6,1.3): add(tt,crinkle(0.2),0.04)
add(2.4,crinkle(0.9),0.30)
# s1: tiptoe pizzicato, crinkle per tug, 'shh' as heads turn
quiet(S[1],S[2],0.6)
notes=[220,261.63,220,329.63,293.66,261.63,246.94,220]
for k in range(14): add(S[1]+0.2+k*0.3,pizz(notes[k%8]),0.12)
for a in (0.4,1.2,2.0,2.8): add(S[1]+a,crinkle(0.5),0.22)
for k in range(8): add(S[1]+0.6+0.33*k,shh(0.45),0.05)
add(S[1]+3.4,slide(500,320,0.5),0.05)
# s2: tense drone rising into the POP, chips patter, torch click
t=env(1.0); add(S[2]+0.0,np.sin(2*np.pi*(110+90*t)*t)*np.minimum(1,t*4),0.08)
add(S[2]+0.4,crinkle(0.6),0.25)
add(S[2]+1.0,pop(),0.5); add(S[2]+1.0,kick(),0.3)
for k in range(18): add(S[2]+1.25+rng.random()*1.0,tick(),0.08)
add(S[2]+2.1,tick(0.02),0.2); add(S[2]+2.12,kick(0.1),0.1)
add(S[2]+2.3,slide(400,200,0.9),0.06)
add(S[2]+3.1,keys(196.0,0.6),0.06)
# s3: tense silence, then the big cinematic boom hiding Wren's crunches
add(S[3],pad([110.0,116.54],0.9),0.10)
add(S[3]+0.9,boom(2.2),0.55)
for k in range(9): add(S[3]+1.0+k*0.13,crunch(),0.05)
for f in (523.25,659.25,783.99): add(S[3]+2.3,keys(f,1.2),0.05)
add(S[3]+3.0,box(1318.5,0.9),0.08); add(S[3]+3.15,box(1567.98,0.9),0.08)
# end card: warm groove
for f in (220.0,261.63,329.63,440.0): add(S[4],keys(f,2.0),0.05)
b=0.3; t=S[4]+0.2; k=0
bl=[110.0,110.0,87.31,87.31,130.81,130.81,98.0,98.0]
while t<T-0.1:
    if k%2==0: add(t,kick(),0.22); add(t,pizz(bl[(k//2)%8],0.3),0.25)
    add(t+b*0.5,hat(),0.05)
    if mel[k%16]: add(t,box(mel[k%16]*2,0.6),0.05)
    k+=1; t+=b
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep44.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
