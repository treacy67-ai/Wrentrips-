"""Soundtrack for ep39 (Christmas lights). Original jingly bouncy tune in G major with sleigh-bell shakers, a boing for the knot, frantic tangle run, ticking bulb checks, then a sparkling glockenspiel chord when the switch flips. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep39")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(39)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def pluck(f,d=0.25):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t)+0.15*np.sin(6*np.pi*f*t))*np.exp(-t*9)*(1-np.exp(-t*300))
def glock(f,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*2.76*f*t)+0.15*np.sin(2*np.pi*5.4*f*t))*np.exp(-t*5)*(1-np.exp(-t*500))
def organ(f,d=0.2):
    t=env(d); a=np.minimum(1,t*80)*np.minimum(1,(d-t)*40)
    return (np.sin(2*np.pi*f*t)+0.5*np.sin(4*np.pi*f*t)+0.3*np.sin(6*np.pi*f*t))*a
def bass(f,d=0.3):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t))*np.exp(-t*4)*(1-np.exp(-t*200))
def kick(d=0.25):
    t=env(d); return np.sin(2*np.pi*(50+110*np.exp(-t*35))*t)*np.exp(-t*14)
def bells(d=0.12):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(3)/3,'same')
    return w*np.exp(-t*30)*(0.6+0.4*np.sin(2*np.pi*60*t))
def click(d=0.04):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*200)
def slide(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.minimum(1,t*40)*np.minimum(1,(d-t)*20)
def boing(d=0.6):
    t=env(d); f=180+120*np.sin(2*np.pi*7*t)*np.exp(-t*4); ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.exp(-t*4)
def wahwah():
    s=[]
    for f,d in ((392.0,0.25),(369.99,0.25),(349.23,0.25),(329.63,0.6)):
        t=env(d); s.append(np.sign(np.sin(2*np.pi*f*(1+0.01*np.sin(2*np.pi*6*t))*t))*0.4*np.minimum(1,t*50)*np.minimum(1,(d-t)*20))
    return np.concatenate(s)
def sparkle(d=1.2):
    o=np.zeros(int(SR*d))
    for k in range(14):
        f=rng.uniform(1500,3200); s=glock(f,0.4); i=int(rng.uniform(0,d-0.4)*SR); o[i:i+len(s)]+=s*0.5
    return o
# bouncy original tune in G major, 128 bpm, swung 8ths
beat=60/128
prog=[(98.0,[392.0,493.88,587.33]),(130.81,[392.0,523.25,659.25]),(146.83,[369.99,440.0,587.33]),(98.0,[392.0,493.88,587.33])]
mel=[783.99,0,659.25,783.99,880.0,0,783.99,0, 659.25,0,523.25,659.25,783.99,0,0,0,
     739.99,0,587.33,739.99,880.0,0,987.77,0, 783.99,0,587.33,0,783.99,0,0,0]
def groove(t0,t1,g=1.0,lead=True,fast=1.0):
    t=t0; k=0; b8=beat/fast
    while t<t1-0.05:
        b=(k//8)%4; root,ch=prog[b]; st=k%8; dt=b8*(0.62 if st%2==0 else 0.38)
        if st in (0,4): add(t,kick(),0.28*g)
        add(t,bells(),0.05*g*(1.4 if st%2 else 1))
        if st%2==0: add(t,bass(root if st in (0,4) else root*1.5,0.3),0.4*g)
        if st in (2,6):
            for f in ch: add(t,pluck(f/2,0.15),0.03*g)
        f=mel[k%32]
        if f and lead: add(t,glock(f,0.4),0.08*g)
        k+=1; t+=dt
S=[0.0,3.8,8.2,12.6,16.6]
# s0: jolly start, box pops, boing
groove(0.0,S[1],g=0.85)
add(0.55,boing(0.7),0.12); add(0.55,kick(0.3),0.3)
add(2.6,slide(700,500,0.25),0.04)
# s1: frantic, faster, tangle slides
groove(S[1],S[2],g=0.75,fast=1.25)
for j in range(6): add(S[1]+0.4+j*0.5,slide(300+60*j,600+80*j,0.25),0.035)
add(S[1]+1.8,slide(900,300,0.4),0.05)
# s2: thud of dark, ticks per bulb check, wahwah
add(S[2]+0.15,slide(600,150,0.5),0.07)
groove(S[2]+0.4,S[3],g=0.5,lead=False)
for j in range(24): add(S[2]+0.5+j*0.121,click(),0.18)
add(S[2]+3.4,wahwah(),0.06)
# s3: switch click, sparkle, big chord, joyful tune
add(S[3]+0.75,click(0.05),0.5)
add(S[3]+0.78,sparkle(1.4),0.1)
for f in (98.0,196.0,392.0,493.88,587.33,783.99): add(S[3]+0.78,organ(f,1.0),0.03)
groove(S[3]+0.78,S[4],g=0.9)
# end card
for f in (98.0,196.0,392.0,493.88,587.33,783.99): add(S[4],organ(f,2.0),0.03)
add(S[4],bass(98.0,2.0),0.4)
for j,f in enumerate((783.99,987.77,1174.66,1567.98)): add(S[4]+0.3+j*0.12,glock(f,1.0),0.1)
groove(S[4]+0.6,T,g=0.4)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep39.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
