"""Soundtrack for ep40 (koala sanctuary). Original sleepy music-box lullaby in F major with soft snores, rapid camera clicks while Leo waits, a sneaky pizzicato for Plan B, a two-voice snore duet, then a big yawn slide, a tiny koala yawn, a shutter click and a bright ukulele-style strum groove for the payoff. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep40")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(40)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def musicbox(f,d=0.9):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*3.01*f*t)+0.12*np.sin(2*np.pi*5.2*f*t))*np.exp(-t*4.5)*(1-np.exp(-t*600))
def pluck(f,d=0.3,dec=10):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.45*np.sin(4*np.pi*f*t)+0.2*np.sin(6*np.pi*f*t))*np.exp(-t*dec)*(1-np.exp(-t*400))
def bass(f,d=0.4):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.25*np.sin(4*np.pi*f*t))*np.exp(-t*5)*(1-np.exp(-t*200))
def kick(d=0.25):
    t=env(d); return np.sin(2*np.pi*(50+100*np.exp(-t*35))*t)*np.exp(-t*14)
def shaker(d=0.07):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(4)/4,'same'); return w*np.exp(-t*50)
def click(d=0.035):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*220)
def snore(d=1.0,f0=70):
    t=env(d); a=np.sin(np.pi*t/d)**2
    w=rng.normal(size=len(t)); w=np.convolve(w,np.ones(40)/40,'same')
    buzz=np.sign(np.sin(2*np.pi*f0*t))*0.3
    return (w*3+buzz)*a*(0.6+0.4*np.sin(2*np.pi*f0*t))
def slide(f0,f1,d,shape='saw'):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)+0.5*np.sin(2*ph)+0.33*np.sin(3*ph)+0.25*np.sin(4*ph) if shape=='saw' else np.sin(ph)
    return s*np.minimum(1,t*15)*np.minimum(1,(d-t)*6)
def wahwah():
    s=[]
    for f,d in ((349.23,0.22),(329.63,0.22),(311.13,0.22),(293.66,0.55)):
        t=env(d); s.append(np.sin(2*np.pi*f*(1+0.012*np.sin(2*np.pi*6*t))*t)*0.5*np.minimum(1,t*50)*np.minimum(1,(d-t)*20))
    return np.concatenate(s)
S=[0.0,3.8,8.2,12.6,16.6]
# lullaby melody in F major, 3/4, slow
lull=[698.46,880.0,1046.5,880.0,783.99,698.46,659.25,783.99,698.46,587.33,659.25,523.25]
roots=[87.31,116.54,130.81,87.31]
def lullaby(t0,t1,g=1.0,b=0.42):
    t=t0;k=0
    while t<t1-0.1:
        add(t,musicbox(lull[k%12]),0.16*g)
        if k%3==0: add(t,bass(roots[(k//3)%4],1.0),0.35*g)
        k+=1; t+=b
# s0 lullaby + koala snores
lullaby(0.0,S[1])
for k in range(3): add(0.2+k*1.25,snore(0.9,60),0.05)
# s1 same lullaby slightly faster, clock ticks + rapid camera clicks
lullaby(S[1],S[2],0.8,0.36)
for k in range(int(3.4*6)): add(S[1]+0.2+k/6*1.0,click(),0.12)
for k in range(9): add(S[1]+0.3+k*0.4,pluck(2000,0.05,60),0.05)
add(S[1]+2.7,slide(300,700,0.3,'sine'),0.06)
# s2 sneaky pizzicato, then snore duet
piz=[349.23,0,415.3,0,440.0,0,415.3,349.23]
t=S[2]+0.1;k=0
while t<S[3]-0.2:
    f=piz[k%8]
    if f: add(t,pluck(f,0.25,14),0.12)
    if k%2==0: add(t,bass(87.31 if (k//4)%2==0 else 98.0,0.3),0.3)
    k+=1; t+=0.25
for k in range(2): add(S[2]+0.3+k*1.2,snore(0.9,60),0.05)
add(S[2]+2.6,snore(1.0,60),0.06); add(S[2]+2.9,snore(0.8,110),0.05)
add(S[2]+3.6,snore(0.8,60),0.06)
# s3 Wren's yawn, koala's tiny yawn, click, bright strum groove
add(S[3]+0.35,slide(420,160,0.8),0.07)
add(S[3]+1.2,slide(900,500,0.5),0.05)
add(S[3]+1.8,musicbox(1396.9,0.6),0.12)
add(S[3]+2.25,click(0.05),0.6); add(S[3]+2.28,click(0.03),0.4)
for j,f in enumerate((1046.5,1318.5,1568.0,2093.0)): add(S[3]+2.3+j*0.07,musicbox(f,0.7),0.1)
chords=[(174.61,[349.23,440.0,523.25]),(233.08,[349.23,466.16,587.33]),(261.63,[392.0,523.25,659.25]),(174.61,[349.23,440.0,523.25])]
def strum(t0,t1,g=1.0,b8=0.23):
    t=t0;k=0
    while t<t1-0.1:
        root,ch=chords[(k//4)%4]
        if k%4==0: add(t,kick(),0.25*g); add(t,bass(root/2,0.4),0.35*g)
        for i,f in enumerate(ch): add(t+i*0.012,pluck(f,0.3,9),0.06*g)
        add(t,shaker(),0.04*g)
        k+=1; t+=b8
strum(S[3]+2.3,S[3]+3.0)
add(S[3]+3.1,wahwah(),0.07)
# end card
for f in (87.31,174.61,349.23,440.0,523.25,698.46): add(S[4],musicbox(f,2.5),0.07)
add(S[4],bass(87.31,2.0),0.4)
strum(S[4]+0.5,T,0.6)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep40.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
