"""Soundtrack for ep38 (hotel room, the lamp that won't go off). Original sneaky late-night pizzicato shuffle in D minor, then a music-box lullaby when the lamp falls asleep. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep38")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(38)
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
def static(d):
    t=env(d); return rng.normal(size=len(t))*np.minimum(1,t*60)*np.minimum(1,(d-t)*30)
def hum(d,f=110):
    t=env(d); w=np.convolve(rng.normal(size=len(t)),np.ones(60)/60,'same')*8
    return (0.5*np.sin(2*np.pi*f*t)+w)*np.minimum(1,t*6)*np.minimum(1,(d-t)*8)
def musicbox(f,d=0.9):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.25*np.sin(2*np.pi*4.01*f*t))*np.exp(-t*4)*(1-np.exp(-t*400))
# sneaky pizzicato shuffle in D minor, 112 bpm
beat=60/112
prog=[(73.42,[293.66,349.23,440.0]),(98.0,[293.66,392.0,466.16]),(110.0,[277.18,329.63,440.0]),(73.42,[293.66,349.23,440.0])]
mel=[587.33,0,698.46,0,659.25,587.33,0,554.37, 587.33,0,880.0,0,783.99,0,698.46,0,
     659.25,0,587.33,0,554.37,0,659.25,0, 587.33,0,440.0,0,587.33,0,0,0]
def groove(t0,t1,g=1.0,lead=True):
    t=t0; k=0
    while t<t1-0.05:
        b=(k//8)%4; root,ch=prog[b]; st=k%8; dt=beat*(0.62 if st%2==0 else 0.38)
        if st in (0,4): add(t,kick(),0.3*g)
        if st in (2,6): add(t,snare(),0.08*g)
        add(t,hat(),0.04*g)
        if st%2==0: add(t,bass(root if st in (0,4) else root*1.5,0.3),0.4*g)
        if st in (1,5):
            for f in ch: add(t,pluck(f/2,0.15),0.03*g)
        f=mel[k%32]
        if f and lead: add(t,pluck(f,0.25),0.09*g)
        k+=1; t+=dt
S=[0.0,3.8,8.2,12.6,16.6]
# s0: tiptoe groove, switch click, lights out, wah
groove(0.0,S[1],g=0.8)
add(1.5,click(),0.35); add(1.55,slide(500,250,0.3),0.06)
add(2.3,wahwah(),0.05)
# s1: chaos - curtains whoosh, TV static, AC hum, strobe clicks, fan
groove(S[1],S[2],g=0.75)
for et in (0.3,0.75,1.2,1.65,2.0,2.35,2.7,3.05): add(S[1]+et,click(),0.3)
add(S[1]+0.3,whoosh(0.45,0.3,1.0),0.12)
add(S[1]+0.75,static(0.65),0.05)
add(S[1]+1.2,hum(2.6,98),0.05)
add(S[1]+2.7,hum(0.6,180),0.04)
for j,f in enumerate((587.33,698.46,880.0,1174.66)): add(S[1]+3.2+j*0.08,pluck(f,0.3),0.08)
# s2: three drops (whoosh + thud), still-100% stings, wah
groove(S[2],S[3],g=0.6)
for t0 in (0.3,1.3,2.3):
    add(S[2]+t0,whoosh(0.4,1.0,0.3),0.1); add(S[2]+t0+0.4,kick(0.3),0.4)
    add(S[2]+t0+0.45,slide(880,1000,0.15),0.05)
add(S[2]+3.25,wahwah(),0.06)
# s3: mask whoosh, pop, lamp off slide down, music-box lullaby
add(S[3]+0.55,whoosh(0.5,0.3,1.0),0.12); add(S[3]+1.05,pop(0.25),0.2)
add(S[3]+1.1,slide(900,200,0.4),0.06)
lull=[(587.33,1.4),(880.0,1.65),(783.99,1.9),(698.46,2.15),(659.25,2.4),(587.33,2.65),(698.46,2.9),(880.0,3.15),(1174.66,3.4)]
for f,tt in lull: add(S[3]+tt,musicbox(f,1.0),0.12)
for tt in (1.4,2.4,3.4): add(S[3]+tt,bass(73.42,0.9),0.25)
groove(S[3],S[3]+1.3,g=0.5,lead=False)
# end card: resolve on D major-ish + music box
for f in (73.42,146.83,293.66,369.99,440.0,587.33): add(S[4],organ(f,2.0),0.03)
add(S[4],bass(73.42,2.0),0.4)
for j,f in enumerate((587.33,739.99,880.0,1174.66)): add(S[4]+0.3+j*0.12,musicbox(f,1.2),0.1)
groove(S[4]+0.6,T,g=0.4)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep38.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
