"""Soundtrack for ep37 (holiday laundromat, pink whites). Original bouncy 'spin cycle' shuffle in F, synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep37")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(37)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def pluck(f,d=0.25):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t)+0.15*np.sin(6*np.pi*f*t))*np.exp(-t*9)*(1-np.exp(-t*300))
def organ(f,d=0.2):
    t=env(d); a=np.minimum(1,t*80)*np.minimum(1,(d-t)*40)
    return (np.sin(2*np.pi*f*t)+0.5*np.sin(4*np.pi*f*t)+0.3*np.sin(6*np.pi*f*t))*a
def bass(f,d=0.3):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t))*np.exp(-t*4)*(1-np.exp(-t*200))
def kick(d=0.25):
    t=env(d); return np.sin(2*np.pi*(50+110*np.exp(-t*35))*t)*np.exp(-t*14)
def snare(d=0.15):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*30)*0.6+np.sin(2*np.pi*190*t)*np.exp(-t*25)*0.4
def hat(d=0.05):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(4)/4,'same'); return w*np.exp(-t*70)
def slosh(d):
    t=env(d); w=rng.normal(size=len(t)); w=np.convolve(w,np.ones(40)/40,'same')
    return w*(0.6+0.4*np.sin(2*np.pi*2.5*t))*np.sin(np.pi*t/d)**0.5*6
def rumble(d):
    t=env(d); w=rng.normal(size=len(t)); w=np.convolve(w,np.ones(120)/120,'same')*20
    return (w+0.5*np.sin(2*np.pi*55*t))*(0.7+0.3*np.sign(np.sin(2*np.pi*9*t)))*np.minimum(1,t*5)*np.minimum(1,(d-t)*8)
def whoosh(d,f0=0.3,f1=1.0):
    t=env(d); w=rng.normal(size=len(t)); w=np.convolve(w,np.ones(10)/10,'same'); return w*np.sin(np.pi*t/d)**2*(f0+(f1-f0)*t/d)
def pop(d=0.2):
    t=env(d); return np.sin(2*np.pi*(300+900*np.exp(-t*30))*t)*np.exp(-t*18)+rng.normal(size=len(t))*np.exp(-t*80)*0.5
def ding(f=1318.5,d=1.2):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*3)
def click(d=0.04):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*200)
def slide(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.minimum(1,t*40)*np.minimum(1,(d-t)*20)
def wahwah():
    s=[]
    for f,d in ((349.23,0.28),(329.63,0.28),(311.13,0.28),(293.66,0.6)):
        t=env(d); s.append(np.sign(np.sin(2*np.pi*f*(1+0.01*np.sin(2*np.pi*6*t))*t))*0.4*np.minimum(1,t*50)*np.minimum(1,(d-t)*20))
    return np.concatenate(s)
# swing shuffle in F: F - Bb - C - F, 120 bpm
beat=0.5; sw=0.33
prog=[(87.31,[349.23,440.0,523.25]),(116.54,[349.23,466.16,587.33]),(130.81,[392.0,523.25,659.25]),(87.31,[349.23,440.0,523.25])]
mel=[698.46,0,880.0,783.99,698.46,0,587.33,0, 698.46,783.99,880.0,0,1046.5,0,880.0,0,
     783.99,0,659.25,698.46,783.99,0,880.0,783.99, 698.46,0,523.25,0,698.46,0,0,0]
def groove(t0,t1,g=1.0,lead=True):
    t=t0; k=0
    while t<t1-0.05:
        b=(k//8)%4; root,ch=prog[b]; st=k%8; dt=beat*(0.66 if st%2==0 else 0.34)
        if st in (0,4): add(t,kick(),0.35*g)
        if st in (2,6): add(t,snare(),0.12*g)
        add(t,hat(),0.05*g)
        if st%2==0: add(t,bass(root if st in (0,4) else root*1.5,0.3),0.4*g)
        if st in (1,3,5,7):
            for f in ch: add(t,organ(f/2,0.12),0.03*g)
        f=mel[k%32]
        if f and lead: add(t,pluck(f,0.3),0.08*g)
        k+=1; t+=dt
S=[0.0,3.8,8.2,12.6,16.6]
# s0: items thrown in (whooshes), red sock slow throw + uh-oh slide
groove(0.0,S[1],g=0.85)
for i in range(6): add(0.15+i*0.3,whoosh(0.4,0.3,1.0),0.08)
add(2.15,whoosh(0.75,0.2,1.0),0.12); add(2.6,slide(600,300,0.5),0.08)
add(3.0,wahwah(),0.04)
# s1: washer sloshing, DING, door open, pink spill
groove(S[1],S[1]+1.0,g=0.5,lead=False)
add(S[1],slosh(1.0),0.05)
add(S[1]+1.0,ding(1396.9,1.2),0.12); add(S[1]+1.0,ding(1760.0,1.0),0.06)
add(S[1]+1.2,pop(),0.15)
for i in range(5): add(S[1]+1.45+i*0.12,whoosh(0.3,1.0,0.3),0.06)
add(S[1]+2.0,wahwah(),0.07)
groove(S[1]+1.3,S[2],g=0.7)
# s2: dial clicks, dryer rumble, pop + shrink slide down
for j in range(3): add(S[2]+0.35+j*0.22,click(),0.25)
groove(S[2],S[2]+1.1,g=0.6)
add(S[2]+1.1,rumble(1.4),0.06)
groove(S[2]+1.1,S[2]+2.5,g=0.45,lead=False)
add(S[2]+2.5,pop(0.25),0.3); add(S[2]+2.6,slide(1200,150,0.8),0.1)
add(S[2]+3.4,wahwah(),0.07)
# s3: suitcase pop, sparkle arpeggio, hat whoosh, happy groove
add(S[3]+0.3,pop(0.25),0.2)
for j,f in enumerate((698.46,880.0,1046.5,1396.9)): add(S[3]+0.6+j*0.09,ding(f,0.8),0.06)
add(S[3]+2.2,whoosh(0.4,0.3,1.0),0.1); add(S[3]+2.6,pop(0.2),0.15)
groove(S[3]+0.5,S[4],g=0.85)
for j,f in enumerate((1046.5,1318.5,1568.0)): add(S[3]+2.7+j*0.07,ding(f,0.8),0.05)
# end card: resolve on F + ding
for f in (87.31,174.61,349.23,440.0,523.25,698.46): add(S[4],organ(f,2.0),0.03)
add(S[4],bass(87.31,2.0),0.4); add(S[4]+0.3,ding(1396.9,1.5),0.08)
groove(S[4]+0.5,T,g=0.5)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep37.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
