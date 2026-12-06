"""Soundtrack for ep41 (car park, came by bus). Original bouncy shopping-centre muzak in C major, key-fob beeps with concrete echo on every level (synced to Leo's presses), a tense faster chase loop on the roof with beeps on each jump, then a record-stop, a ticket 'ding', a bus air-brake hiss and bell, a wah-wah for Leo, and a bright end-card groove. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep41")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(41)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def pluck(f,d=0.3,dec=10):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.45*np.sin(4*np.pi*f*t)+0.2*np.sin(6*np.pi*f*t))*np.exp(-t*dec)*(1-np.exp(-t*400))
def epiano(f,d=0.6):
    t=env(d); return (np.sin(2*np.pi*f*t+0.6*np.sin(2*np.pi*f*t)*np.exp(-t*6)))*np.exp(-t*3.5)*(1-np.exp(-t*300))
def bass(f,d=0.4):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.25*np.sin(4*np.pi*f*t))*np.exp(-t*5)*(1-np.exp(-t*200))
def kick(d=0.25):
    t=env(d); return np.sin(2*np.pi*(50+100*np.exp(-t*35))*t)*np.exp(-t*14)
def hat(d=0.05):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(4)/4,'same'); return w*np.exp(-t*80)
def snare(d=0.18):
    t=env(d); return (rng.normal(size=len(t))*0.7+np.sin(2*np.pi*190*t))*np.exp(-t*22)
def beep(d=0.14,f=2900):
    t=env(d); return np.sign(np.sin(2*np.pi*f*t))*0.5*np.minimum(1,t*400)*np.minimum(1,(d-t)*400)
def echo_beep(t0,g):
    for k in range(4): add(t0+k*0.13,beep(),g*(0.55**k))
def slide(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)+0.5*np.sin(2*ph)+0.33*np.sin(3*ph))*np.minimum(1,t*15)*np.minimum(1,(d-t)*6)
def hiss(d=0.6):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(3)/3,'same'); return w*np.minimum(1,t*40)*np.exp(-t*3.5)
def bell(f=1318.5,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*5)
def wahwah():
    s=[]
    for f,d in ((392.0,0.22),(369.99,0.22),(349.23,0.22),(329.63,0.6)):
        t=env(d); s.append(np.sin(2*np.pi*f*(1+0.012*np.sin(2*np.pi*6*t))*t)*0.5*np.minimum(1,t*50)*np.minimum(1,(d-t)*20))
    return np.concatenate(s)
S=[0.0,3.8,8.2,12.6,16.6]
chords=[(130.81,[261.63,329.63,392.0]),(110.0,[220.0,261.63,329.63]),(174.61,[261.63,349.23,440.0]),(196.0,[246.94,293.66,392.0])]
mel=[659.25,0,783.99,659.25,587.33,0,523.25,587.33,659.25,0,523.25,0,440.0,523.25,587.33,0]
def muzak(t0,t1,g=1.0,b8=0.25,melody=True):
    t=t0;k=0
    while t<t1-0.08:
        root,ch=chords[(k//8)%4]
        if k%4==0: add(t,kick(),0.3*g); add(t,bass(root,0.45),0.4*g)
        if k%4==2: add(t,bass(root*1.5,0.3),0.25*g); add(t,snare(),0.07*g)
        if k%2==1:
            for i,f in enumerate(ch): add(t+i*0.01,epiano(f,0.4),0.05*g)
        add(t,hat(),0.05*g)
        if melody and mel[k%16]: add(t,pluck(mel[k%16]*2,0.3,9),0.08*g)
        k+=1; t+=b8
# s0: muzak; one test beep at the speech bubble
muzak(0.0,S[1])
add(S[0]+2.1,pluck(1046.5,0.2),0.1)
# s1: muzak, quieter, fob beeps with echo on each press (0.4 + 0.55k)
muzak(S[1],S[2],0.7)
for k in range(7): echo_beep(S[1]+0.4+0.55*k,0.12)
for k in range(4): add(S[1]+0.95*(k+1),slide(500,900,0.15),0.03)        # level change whoosh
# s2: tense faster loop in minor; beeps on each jump peak (k+0.5)/2.2
chords_m=[(110.0,[220.0,261.63,329.63]),(87.31,[174.61,220.0,261.63])]
t=S[2];k=0
while t<S[2]+2.85:
    root,ch=chords_m[(k//8)%2]
    if k%2==0: add(t,kick(),0.3); add(t,bass(root,0.25),0.4)
    add(t,hat(),0.05)
    if k%4==2: add(t,snare(),0.1)
    add(t,pluck(ch[k%3]*2,0.15,14),0.06)
    k+=1; t+=0.18
for k in range(7):
    p=(k+0.5)/2.2
    if p>2.8: break
    echo_beep(S[2]+p,0.13)
add(S[2]+2.85,slide(600,90,0.45),0.07)                                 # record-stop
add(S[2]+3.0,epiano(523.25,1.2),0.12); add(S[2]+3.0,epiano(659.25,1.2),0.08)
# s3: ticket ding, gentle pad, bus rolls in, air brake + bell, wah-wah
add(S[3]+0.35,bell(1567.98,0.9),0.18); add(S[3]+0.45,bell(2093.0,0.9),0.12)
for f in (261.63,329.63,392.0): add(S[3]+0.4,epiano(f,1.6),0.06)
add(S[3]+1.3,slide(80,120,0.9),0.06)
add(S[3]+2.2,hiss(0.7),0.12)
add(S[3]+2.3,bell(1318.5),0.15); add(S[3]+2.5,bell(1318.5),0.12)
add(S[3]+2.6,wahwah(),0.08)
# end card
for f in (130.81,261.63,329.63,392.0,523.25): add(S[4],epiano(f,2.0),0.07)
add(S[4]+0.2,bell(1318.5),0.08)
muzak(S[4]+0.3,T,0.7)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep41.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
