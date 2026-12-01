"""Soundtrack for ep36 (harbour ferry, seagulls vs hot chips). Original jaunty sea-shanty jig in G, synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep36")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(36)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def accordion(f,d=0.3):
    t=env(d); a=np.minimum(1,t*60)*np.minimum(1,(d-t)*30)
    v=1+0.004*np.sin(2*np.pi*5.5*t)
    return (np.sign(np.sin(2*np.pi*f*v*t))*0.3+np.sin(2*np.pi*f*1.004*t)*0.5+0.2*np.sin(4*np.pi*f*t))*a
def tuba(f,d=0.3):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.35*np.sin(4*np.pi*f*t))*np.exp(-t*5)*(1-np.exp(-t*200))
def kick(d=0.25):
    t=env(d); return np.sin(2*np.pi*(50+110*np.exp(-t*35))*t)*np.exp(-t*14)
def tamb(d=0.06):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(4)/4,'same'); return w*np.exp(-t*60)
def squawk(d=0.32,f0=1400):
    t=env(d); f=f0*(1-0.45*t/d)+120*np.sin(2*np.pi*28*t); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sign(np.sin(ph))*0.4+0.3*np.sin(2*ph)+0.25*rng.normal(size=len(t)))*np.sin(np.pi*t/d)**0.6
def horn(d=1.0):
    t=env(d); a=np.minimum(1,t*10)*np.minimum(1,(d-t)*6)
    return (np.sin(2*np.pi*98*t)+0.6*np.sin(2*np.pi*196*t)+0.3*np.sin(2*np.pi*123.5*t))*a
def whoosh(d,f0=0.3,f1=1.0):
    t=env(d); w=rng.normal(size=len(t)); w=np.convolve(w,np.ones(10)/10,'same'); return w*np.sin(np.pi*t/d)**2*(f0+(f1-f0)*t/d)
def flap(d=0.5):
    s=np.zeros(int(SR*d))
    for k in range(int(d/0.07)):
        b=whoosh(0.05,1,0.4); i=int(k*0.07*SR); s[i:i+len(b)]+=b[:len(s)-i]
    return s
def pop(d=0.2):
    t=env(d); return np.sin(2*np.pi*(300+900*np.exp(-t*30))*t)*np.exp(-t*18)+rng.normal(size=len(t))*np.exp(-t*80)*0.5
def bonk(d=0.35):
    t=env(d); return np.sin(2*np.pi*(220+260*np.exp(-t*25))*t)*np.exp(-t*9)+0.4*np.sin(2*np.pi*660*t)*np.exp(-t*25)
def ding(f=1318.5,d=1.2):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*3)
def wahwah():
    s=[]
    for f,d in ((392.0,0.28),(369.99,0.28),(349.23,0.28),(329.63,0.6)):
        t=env(d); s.append(np.sign(np.sin(2*np.pi*f*(1+0.01*np.sin(2*np.pi*6*t))*t))*0.4*np.minimum(1,t*50)*np.minimum(1,(d-t)*20))
    return np.concatenate(s)
# 6/8 jig in G: G - C - D - G
dot=60/138/2*1.0   # eighth-note length at ~138 dotted-quarter feel
prog=[(49.0,[392.0,493.88,587.33]),(65.41,[392.0,523.25,659.25]),(73.42,[440.0,587.33,739.99]),(49.0,[392.0,493.88,587.33])]
mel=[783.99,739.99,659.25,587.33,493.88,587.33, 659.25,783.99,659.25,523.25,659.25,783.99,
     739.99,659.25,587.33,739.99,880.0,739.99, 783.99,587.33,493.88,587.33,0,0]
def jig(t0,t1,g=1.0,lead_on=True):
    t=t0; k=0
    while t<t1-0.05:
        bar=(k//6)%4; root,ch=prog[bar]; st=k%6
        if st in (0,3): add(t,kick(),0.3*g); add(t,tuba(root if st==0 else root*1.5,0.3),0.4*g)
        if st in (1,2,4,5):
            for f in ch: add(t,accordion(f/2,0.14),0.035*g)
        add(t,tamb(),0.05*g*(1.4 if st in (0,3) else 0.8))
        f=mel[k%24]
        if f and lead_on: add(t,accordion(f,dot*0.9),0.07*g)
        k+=1; t+=dot
S=[0.0,3.8,8.2,12.6,16.6]
# s0: ferry horn, gull lands, swoop + squawk, wah
add(0.0,horn(0.9),0.12)
jig(0.0,S[1],g=0.8)
add(0.3,flap(0.6),0.05); add(1.4,whoosh(0.5,0.3,1.0),0.15); add(1.65,squawk(),0.10); add(2.0,squawk(0.25,1700),0.06)
add(2.4,wahwah(),0.06)
# s1: more gulls (squawks), three swoops
jig(S[1],S[2],g=0.75)
for j,dt in enumerate((0.4,1.0,1.5,2.1,2.5)): add(S[1]+dt,squawk(0.22,1300+150*j),0.05)
for t0 in (0.9,1.75,2.6): add(S[1]+t0,whoosh(0.6,0.3,1.0),0.14); add(S[1]+t0+0.5,squawk(0.2,1800),0.07)
# s2: arm up (rising tones), big swoop, SNATCH, wah
jig(S[2],S[2]+2.3,g=0.65)
for j,f in enumerate((523.25,659.25,783.99)): add(S[2]+0.2+j*0.08,ding(f,0.3),0.05)
add(S[2]+1.5,whoosh(0.9,0.2,1.0),0.2); add(S[2]+2.3,pop(),0.25); add(S[2]+2.35,squawk(0.4,1500),0.11)
add(S[2]+2.9,wahwah(),0.07)
jig(S[2]+3.3,S[3],g=0.45,lead_on=False)
# s3: umbrella pop, three bonks, happy resolve
add(S[3]+0.3,pop(0.25),0.3); add(S[3]+0.35,whoosh(0.3,1.0,0.3),0.1)
for h0 in (1.0,1.55,2.1): add(S[3]+h0,whoosh(0.35,0.2,1.0),0.1); add(S[3]+h0+0.35,bonk(),0.25); add(S[3]+h0+0.4,squawk(0.18,1900),0.05)
jig(S[3]+0.5,S[4],g=0.8)
for j,f in enumerate((587.33,783.99,987.77,1174.66)): add(S[3]+2.7+j*0.08,ding(f,0.9),0.06)
# end card: resolve on G + ding, horn toot
for f in (49.0,98.0,196.0,246.94,293.66,392.0,493.88): add(S[4],accordion(f,2.2),0.035)
add(S[4],tuba(49.0,2.0),0.35); add(S[4]+0.3,ding(1567.98,1.5),0.07); add(S[4]+1.6,horn(0.5),0.06)
jig(S[4]+0.5,T,g=0.5)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep36.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
