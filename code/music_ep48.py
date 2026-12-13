"""Soundtrack for ep48 (departure-gate vending machine). Original late-night airport-lounge bossa in F (electric-piano chords, walking bass, brushed shaker and rim clicks); s0: keypad beep, motor whirr, a dull CLUNK as the packet sticks, sad two-note droop; s1: two more beep-whirr-clunks, each a step lower, plus a till 'ding' for the money; s2: phone dial tones then a tinny, cheesy hold-music loop over a muted groove; s3: beep, short whirr, big THUNK, a clatter of three packets, then a bright fanfare and a little sting on '1974.'; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep48")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(48)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def epiano(f,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t)*np.exp(-t*6)+0.15*np.sin(2*np.pi*7*f*t)*np.exp(-t*20))*np.exp(-t*2.5)*(1-np.exp(-t*600))
def bass(f,d=0.35):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.2*np.sin(4*np.pi*f*t))*np.exp(-t*5)*(1-np.exp(-t*300))
def shaker(d=0.06):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*70)
def rim(d=0.05):
    t=env(d); return np.sin(2*np.pi*1700*t)*np.exp(-t*90)+0.3*rng.normal(size=len(t))*np.exp(-t*120)
def beep(f=1500,d=0.08):
    t=env(d); return np.sign(np.sin(2*np.pi*f*t))*0.5*np.minimum(1,(d-t)*60)
def whirr(d):
    t=env(d); f=95+10*np.sin(2*np.pi*3*t); ph=2*np.pi*np.cumsum(f)/SR
    s=np.sign(np.sin(ph))*0.6+0.4*np.sin(2*ph); return s*np.minimum(1,t*20)*np.minimum(1,(d-t)*20)
def clunk(d=0.3,f0=90):
    t=env(d); return (np.sin(2*np.pi*(f0+60*np.exp(-t*30))*t)+0.4*rng.normal(size=len(t))*np.exp(-t*60))*np.exp(-t*14)
def glock(f,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*5)
def tinny(f,d=0.22):
    t=env(d); s=np.sign(np.sin(2*np.pi*f*t))*0.5+np.sin(2*np.pi*f*t)
    s=s-np.convolve(s,np.ones(30)/30,'same'); return s*np.exp(-t*3)*np.minimum(1,(d-t)*40)
S=[0.0,3.8,8.2,12.6,16.6]
CH=[(87.31,[349.23,440.0,523.25,659.25]),(98.0,[392.0,466.16,587.33,698.46]),(130.81,[329.63,392.0,466.16,587.33]),(87.31,[349.23,440.0,523.25,659.25])]
MEL=[523.25,0,587.33,659.25,0,587.33,523.25,0,440.0,0,466.16,523.25,0,0,392.0,0]
def groove(t0,t1,beat=0.21,g=1.0,mel_on=True):
    t=t0;k=0
    while t<t1-0.05:
        root,ch=CH[(k//8)%4]
        if k%8 in (0,3,6): add(t,bass(root if k%8!=3 else root*1.5),0.32*g)
        if k%8 in (0,5):
            for f in ch: add(t,epiano(f,0.9),0.035*g)
        add(t,shaker(),0.025*g)
        if k%4 in (1,3) and k%8!=7: add(t,rim(),0.05*g)
        if mel_on and MEL[k%16]: add(t,epiano(MEL[k%16]*2,0.4),0.06*g)
        k+=1; t+=beat
# s0
groove(0.0,S[1],g=0.9)
add(0.35,beep(),0.08); add(0.5,whirr(0.9),0.09); add(1.4,clunk(),0.6)
add(2.0,epiano(587.33,0.5),0.15); add(2.3,epiano(554.37,1.0),0.15)
# s1
groove(S[1],S[2],g=0.75)
for i,(a,b) in enumerate(((0.5,1.4),(2.2,3.1))):
    add(S[1]+a-0.15,beep(1500-150*i),0.08); add(S[1]+a,whirr(b-a),0.09); add(S[1]+b,clunk(0.3,80-10*i),0.6)
    add(S[1]+a-0.1,glock(2093,0.4),0.06)
add(S[1]+3.5,epiano(493.88,0.4),0.14); add(S[1]+3.75,epiano(466.16,0.9),0.14)
# s2: dial, then hold music
groove(S[2],S[2]+0.8,g=0.6,mel_on=False)
for k in range(5): add(S[2]+0.75+k*0.09,beep([941,1209,1336,1477,852][k],0.07),0.05)
hold=[523.25,659.25,783.99,659.25,698.46,587.33,698.46,880.0,783.99,659.25,523.25,587.33,659.25,587.33,523.25,0]
for k in range(int((4.4-1.3)/0.2)):
    f=hold[k%16]
    if f: add(S[2]+1.3+k*0.2,tinny(f),0.09)
groove(S[2]+1.3,S[3],g=0.35,mel_on=False)
# s3
add(S[3]+0.42,beep(1800,0.07),0.1); add(S[3]+0.45,whirr(0.17),0.09)
add(S[3]+0.86,clunk(0.45,60),0.9)
for k in range(3): add(S[3]+1.0+k*0.07,clunk(0.18,140+30*k),0.35)
for k,f in enumerate((523.25,659.25,783.99,1046.5)): add(S[3]+1.3+k*0.1,glock(f,0.7 if k<3 else 1.2),0.14)
groove(S[3]+1.6,S[4],g=0.7)
add(S[3]+3.25,glock(1396.9,0.8),0.12); add(S[3]+3.33,glock(1760,0.8),0.08)
# end card
for f in (174.61,349.23,440.0,523.25): add(S[4],epiano(f,1.4),0.07)
groove(S[4]+0.1,T,beat=0.22,g=0.9)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep48.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
