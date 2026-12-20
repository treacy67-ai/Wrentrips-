"""Soundtrack for ep55 (drive-through coffee run). Original jaunty car-radio shuffle in F major, ~116 bpm: electric-piano chords, walking bass, rimshot and sleigh-bell shaker for the Christmas feel. s0: engine idle, Wren's big shout sting at 0.3 s, bin-lid rattle, record-scratch stop at 2.0 s; s1: speaker static bursts at 0.2 s and 3.1 s, 'ding' when it hears TWELVE; s2: three cash-register dings + tray clunks at 0.95/1.75/2.55 s, a rising tension riser; s3: car horns at 0.1-0.4 s, whoosh tosses at 1.25/1.55/1.85 s, friendly toots, jingle-bell flourish; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep55")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(55)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def lp(s,k): return np.convolve(s,np.ones(k)/k,'same')
def epiano(fs,d=0.45):
    t=env(d); s=sum(np.sin(2*np.pi*f*t+0.8*np.sin(2*np.pi*f*t)*np.exp(-t*8)) for f in fs)/len(fs); return s*np.exp(-t*4)*np.minimum(1,t*400)
def bass(f,d=0.28):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t))*np.exp(-t*5)*np.minimum(1,t*300)
def bell(f,d=0.6):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*2.76*f*t)+0.25*np.sin(2*np.pi*5.4*f*t))*np.exp(-t*6)
def jingle(d=0.12):
    t=env(d); s=rng.normal(size=len(t)); s=s-lp(s,3); return s*np.exp(-t*30)+0.3*np.sin(2*np.pi*5200*t)*np.exp(-t*40)
def rim():
    t=env(0.06); return (np.sin(2*np.pi*1700*t)+rng.normal(size=len(t))*0.6)*np.exp(-t*90)
def kick(d=0.2):
    t=env(d); return np.sin(2*np.pi*(50+80*np.exp(-t*30))*t)*np.exp(-t*12)
def static(d=0.5):
    t=env(d); s=rng.normal(size=len(t))*(0.5+0.5*(rng.random(len(t))>0.97)); s=s-lp(s,6); return s*np.sin(np.pi*t/d)
def horn(f=360,d=0.35):
    t=env(d); s=np.sign(np.sin(2*np.pi*f*t))+np.sign(np.sin(2*np.pi*f*1.26*t)); return lp(s,12)*np.minimum(1,np.minimum(t,d-t)*60)
def whoosh(d=0.4):
    t=env(d); s=rng.normal(size=len(t)); k=int(5+20*0); return lp(s,8)*np.sin(np.pi*t/d)**2
def ding(): return bell(1568,0.7)+0.6*bell(2093,0.7)
def clunk():
    t=env(0.15); return np.sin(2*np.pi*(120+60*np.exp(-t*40))*t)*np.exp(-t*25)+lp(rng.normal(size=len(t)),6)*np.exp(-t*50)*0.5
def scratch(d=0.35):
    t=env(d); f=900*(1-t/d)+200; ph=2*np.pi*np.cumsum(f)/SR; return (lp(rng.normal(size=len(t)),3)*np.sin(ph))*np.sin(np.pi*t/d)
def slide(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+0.4*np.sin(2*ph))*np.sin(np.pi*t/d)
def engine(d):
    t=env(d); return lp(np.sign(np.sin(2*np.pi*32*t))*(1+0.3*np.sin(2*np.pi*6*t)),40)
S=[0.0,3.8,8.2,12.6,16.6]
F2=87.31
PROG=[(F2,[349.23,440.0,523.25]),(F2*1.335,[466.16,587.33,698.46]),(F2*1.122,[392.0,466.16,587.33]),(F2*1.498,[392.0,523.25,659.25])]  # F Bb Gm C
WALK=[1,1.122,1.26,1.335]
MEL=[698.46,0,659.25,587.33, 523.25,0,587.33,0, 659.25,0,698.46,783.99, 698.46,0,523.25,0]
def groove(t0,t1,beat=0.517,g=1.0,mel=True,b0=0,drums=True):
    t=t0;k=0
    while t<t1-0.05:
        root,ch=PROG[(b0+k//8)%4]; e8=k%8
        if e8%2==0: add(t,bass(root*WALK[(e8//2)%4]),0.28*g)
        if e8 in (2,6): add(t,epiano(ch,0.35),0.12*g)
        if drums:
            add(t,jingle(),0.05*g)
            if e8 in (0,4): add(t,kick(),0.18*g)
            if e8 in (2,6): add(t,rim(),0.07*g)
        if mel and MEL[k%16]: add(t,bell(MEL[k%16],0.4),0.05*g)
        k+=1; t+=beat/2
# s0
add(0,engine(2.0),0.05)
groove(0.0,2.0,g=0.8)
add(0.3,slide(300,700,0.3),0.1); add(0.3,epiano([349.23,440,523.25,698.46],0.6),0.15)
for k in range(8): add(0.45+k*0.18,clunk(),0.08)
add(2.0,scratch(),0.25)
groove(2.3,S[1],g=0.55,b0=2,mel=False)
# s1
groove(S[1],S[2],g=0.6,b0=1,mel=False)
add(S[1]+0.2,static(1.5),0.12)
add(S[1]+0.9,ding(),0.1)
add(S[1]+2.0,slide(500,800,0.25),0.08)
add(S[1]+3.1,static(1.0),0.12)
add(S[1]+3.6,ding(),0.1)
# s2
groove(S[2],S[2]+2.7,g=0.8,b0=0)
for k,t0 in enumerate((0.95,1.75,2.55)):
    add(S[2]+t0,clunk(),0.3); add(S[2]+t0+0.05,ding(),0.09+0.03*k)
add(S[2]+2.0,slide(200,800,1.0),0.06)
add(S[2]+2.75,slide(400,200,0.7),0.08)
groove(S[2]+3.0,S[3],g=0.5,b0=2,mel=False)
# s3
for k in range(3): add(S[3]+0.1+k*0.15,horn(330+k*40),0.12); add(S[3]+0.6+k*0.15,horn(350+k*30,0.25),0.1)
for k,tf in enumerate((1.25,1.55,1.85)):
    add(S[3]+tf,whoosh(),0.12); add(S[3]+tf+0.5,horn(520,0.15),0.07); add(S[3]+tf+0.68,horn(520,0.15),0.07)
for k in range(10): add(S[3]+2.3+k*0.07,jingle(0.2),0.08)
groove(S[3]+1.1,S[4],g=0.85,b0=0)
# end card
add(S[4],epiano([349.23,440.0,523.25,698.46],1.2),0.18); add(S[4],bass(F2,0.6),0.35); add(S[4],bell(1396.9,1.0),0.06)
groove(S[4]+0.25,T,g=0.85,b0=0)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep55.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
