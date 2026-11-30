"""Soundtrack for ep35 (petrol station, wrong-side fuel cap). Original bouncy road-trip shuffle synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep35")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(35)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def organ(f,d=0.3):
    t=env(d); a=np.minimum(1,t*80)*np.minimum(1,(d-t)*30)
    return (np.sin(2*np.pi*f*t)+0.5*np.sin(4*np.pi*f*t)+0.25*np.sin(6*np.pi*f*t))*a
def bass(f,d=0.3):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.25*np.sin(4*np.pi*f*t))*np.exp(-t*6)*(1-np.exp(-t*300))
def hat(d=0.04):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(3)/3,'same'); return w*np.exp(-t*120)
def kick(d=0.25):
    t=env(d); return np.sin(2*np.pi*(50+110*np.exp(-t*35))*t)*np.exp(-t*14)
def snare(d=0.18):
    t=env(d); return (rng.normal(size=len(t))*0.7+0.4*np.sin(2*np.pi*190*t))*np.exp(-t*22)
def lead(f,d=0.25):
    t=env(d); return np.sign(np.sin(2*np.pi*f*t))*0.35*np.exp(-t*5)*np.minimum(1,t*200)
def engine(d,f0=40,f1=90):
    t=env(d); f=f0+(f1-f0)*np.sin(np.pi*t/d); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sign(np.sin(ph))*0.5+0.3*rng.normal(size=len(t)))*np.convolve(np.ones(len(t)),np.ones(1),'same')*np.sin(np.pi*t/d)
def screech(d=0.35):
    t=env(d); return np.sin(2*np.pi*(1500+300*np.sin(2*np.pi*30*t))*t)*np.exp(-t*6)*0.6
def honk(d=0.35):
    t=env(d); return (np.sign(np.sin(2*np.pi*370*t))+np.sign(np.sin(2*np.pi*466*t)))*0.3*np.minimum(1,(d-t)*40)
def boing(d=0.45):
    t=env(d); return np.sin(2*np.pi*(160+140*np.sin(2*np.pi*10*t)*np.exp(-t*4))*t)*np.exp(-t*5)
def snap(d=0.25):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*40)+np.sin(2*np.pi*(900*np.exp(-t*15)+80)*t)*np.exp(-t*10)
def whoosh(d,f0=0.3,f1=1.0):
    t=env(d); w=rng.normal(size=len(t)); w=np.convolve(w,np.ones(10)/10,'same'); return w*np.sin(np.pi*t/d)**2*(f0+(f1-f0)*t/d)
def ding(f=1318.5,d=1.2):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*3)
def wahwah():
    s=[]
    for f,d in ((392.0,0.3),(369.99,0.3),(349.23,0.3),(329.63,0.7)):
        t=env(d); s.append(np.sign(np.sin(2*np.pi*f*(1+0.01*np.sin(2*np.pi*6*t))*t))*0.4*np.minimum(1,t*50)*np.minimum(1,(d-t)*20))
    return np.concatenate(s)
# shuffle in C: C - A7 - Dm - G7
beat=60/126
prog=[(65.41,[261.63,329.63,392.0]),(55.0,[277.18,329.63,392.0]),(73.42,[293.66,349.23,440.0]),(49.0,[246.94,293.66,349.23])]
mel=[523.25,0,659.25,0,783.99,0,659.25,0, 554.37,0,659.25,0,880.0,0,783.99,0,
     587.33,0,698.46,0,880.0,0,698.46,0, 587.33,0,493.88,0,392.0,0,0,0]
def groove(t0,t1,g=1.0,lead_on=True):
    t=t0; k=0; e=beat/2
    while t<t1-0.05:
        bar=(k//8)%4; root,ch=prog[bar]; st=k%8
        sw=0.06 if st%2 else 0.0
        if st in (0,4): add(t,kick(),0.35*g); add(t,bass(root),0.4*g)
        if st in (2,6): add(t,bass(root*1.5),0.3*g)
        if st in (2,6): add(t,snare(),0.12*g)
        if st in (1,3,5,7):
            for f in ch: add(t+sw,organ(f,0.18),0.04*g)
        add(t+sw,hat(),0.05*g)
        f=mel[k%32]
        if f and lead_on: add(t+sw,lead(f,0.22),0.09*g)
        k+=1; t+=e
S=[0.0,3.8,8.2,12.6,16.6]
# s0: car rolls in, brakes, fuel door clunk, wrong-side wah
groove(0.0,S[1],g=0.8)
add(0.0,engine(0.9,60,30),0.10); add(0.75,screech(),0.08)
add(1.6,boing(0.3),0.12); add(1.75,wahwah(),0.08)
# s1: three laps, engine roar out + back, buzz on each stop
groove(S[1],S[2],g=0.75)
for i in range(3):
    ta=S[1]+0.3+i*1.0; add(ta,engine(1.0,45,110),0.12); add(ta+0.95,screech(0.25),0.06); add(ta+1.0,honk(0.18),0.05)
# s2: climb boing, strain, honks, SNAP, tumble whoosh, thud
groove(S[2],S[2]+2.3,g=0.65)
add(S[2]+0.15,boing(),0.15)
add(S[2]+1.6,honk(),0.10); add(S[2]+3.3,honk(),0.10)
add(S[2]+2.35,snap(),0.30); add(S[2]+2.4,whoosh(0.5,0.2,1.0),0.2); add(S[2]+2.9,kick(0.3),0.4)
add(S[2]+3.0,wahwah(),0.06)
groove(S[2]+3.2,S[3],g=0.45,lead_on=False)
# s3: arrow blinks (ticks), spin whoosh, pump runs, ding-ding
for j in range(5): add(S[3]+0.6+j*0.2,ding(2093.0,0.15),0.04)
add(S[3]+2.0,whoosh(0.5,0.3,1.0),0.22)
for j in range(10): add(S[3]+2.6+j*0.1,ding(1760.0,0.06),0.03)
for j,f in enumerate((523.25,659.25,783.99,1046.5)): add(S[3]+2.6+j*0.08,ding(f,1.0),0.07)
groove(S[3]+2.6,S[4],g=0.85)
# end card: resolve on C6/9 + bright ding
for f in (65.41,130.81,261.63,329.63,392.0,440.0,587.33): add(S[4],organ(f,2.4),0.05)
add(S[4],bass(32.7,2.0),0.3); add(S[4]+0.3,ding(2093.0,1.5),0.07)
groove(S[4]+0.5,T,g=0.55)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep35.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
