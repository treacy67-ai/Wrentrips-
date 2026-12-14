"""Soundtrack for ep49 (Paris cafe Wi-Fi password). Original Paris-cafe musette waltz in A minor / C (reedy synthetic accordion with slow vibrato, oom-pah-pah bass and chords, light brushed snare); s0: phone typing clicks, an error buzz on 'INCORRECT', sad two-note droop; s1: five bursts of typing each ending in a buzz plus a cup clink, waltz gets tenser; s2: chair scrape, a hopeful rising chirp for '1 bar', wing flaps, error buzz, a low pigeon 'coo'; s3: a cheerful two-note 'bonjour' chime, paper swish, connection fanfare and a little sting; warm reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep49")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(49)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def accordion(f,d=0.5):
    t=env(d); vib=1+0.004*np.sin(2*np.pi*5.5*t); s=0
    for det in (0.997,1.0,1.003):
        ph=2*np.pi*f*det*np.cumsum(vib)/SR
        s=s+np.sin(ph)+0.5*np.sin(2*ph)+0.33*np.sin(3*ph)+0.2*np.sin(4*ph)+0.12*np.sin(5*ph)
    return s/3*np.minimum(1,t*40)*np.minimum(1,(d-t)*25)
def bass(f,d=0.3):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.25*np.sin(4*np.pi*f*t))*np.exp(-t*6)*(1-np.exp(-t*300))
def chord(fs,d=0.2):
    return sum(accordion(f,d) for f in fs)/len(fs)
def brush(d=0.08):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*45)
def click(d=0.02):
    t=env(d); return rng.normal(size=len(t))*np.exp(-t*400)+0.5*np.sin(2*np.pi*3000*t)*np.exp(-t*300)
def buzz(d=0.3):
    t=env(d); return np.sign(np.sin(2*np.pi*110*t))*0.6*np.minimum(1,(d-t)*30)*np.minimum(1,t*200)
def clink(f=2600,d=0.4):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.7*t))*np.exp(-t*12)
def glock(f,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*5)
def chirp(f0,f1,d=0.4):
    t=env(d); f=f0+(f1-f0)*t/d; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,(d-t)*20)*np.minimum(1,t*100)
def scrape(d=0.35):
    t=env(d); s=rng.normal(size=len(t)); s=np.convolve(s,np.ones(12)/12,'same'); return s*np.sin(2*np.pi*14*t)**2*np.minimum(1,(d-t)*10)
def flap(d=0.07):
    t=env(d); s=rng.normal(size=len(t)); s=np.convolve(s,np.ones(25)/25,'same'); return s*np.exp(-t*50)*4
def coo(d=0.6):
    t=env(d); f=330+40*np.sin(2*np.pi*3*t)-60*t; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)
def swish(d=0.25):
    t=env(d); s=rng.normal(size=len(t)); s=s-np.convolve(s,np.ones(8)/8,'same'); return s*np.sin(np.pi*t/d)
S=[0.0,3.8,8.2,12.6,16.6]
# progression: Am, Dm, E7, Am / C, G7, C, E7 (one bar each, 3 beats)
PROG=[(110.0,[220.0,261.63,329.63]),(73.42,[293.66,349.23,440.0]),(82.41,[246.94,293.66,415.30]),(110.0,[220.0,261.63,329.63]),
      (130.81,[261.63,329.63,392.0]),(98.0,[246.94,293.66,349.23]),(130.81,[261.63,329.63,392.0]),(82.41,[246.94,293.66,415.30])]
MEL=[659.25,0,698.46, 659.25,587.33,523.25, 493.88,0,523.25, 440.0,0,0, 523.25,0,587.33, 659.25,783.99,659.25, 587.33,0,523.25, 493.88,0,0]
def waltz(t0,t1,beat=0.24,g=1.0,mel=True,bar0=0):
    t=t0;k=0
    while t<t1-0.05:
        b=bar0+k//3; root,ch=PROG[b%8]
        if k%3==0: add(t,bass(root),0.34*g); add(t,brush(),0.02*g)
        else: add(t,chord(ch,beat*0.7),0.05*g); add(t,brush(0.05),0.012*g)
        if mel:
            f=MEL[k%24]
            if f: add(t,accordion(f,beat*(1.6 if MEL[(k+1)%24]==0 else 0.95)),0.07*g)
        k+=1; t+=beat
# s0
waltz(0.0,S[1],g=0.9)
for k in range(26): add(0.2+k*1.6/26+rng.uniform(0,0.02),click(),0.09)
add(1.9,buzz(),0.12)
add(2.5,accordion(587.33,0.35),0.1); add(2.85,accordion(554.37,0.8),0.1)
# s1: tenser, faster
waltz(S[1],S[2],beat=0.21,g=0.75,bar0=2)
for f in (0.95,1.65,2.35,3.05,3.75):
    for k in range(8): add(S[1]+f-0.5+k*0.055,click(),0.08)
    add(S[1]+f,buzz(0.22),0.1); add(S[1]+f+0.05,clink(2600+120*(f*2%3)),0.05)
# s2
waltz(S[2],S[2]+1.7,g=0.6,mel=False,bar0=4)
add(S[2]+0.2,scrape(),0.12)
add(S[2]+0.9,chirp(600,1400,0.35),0.06); add(S[2]+1.3,glock(1318.5,0.6),0.1)
for k in range(9): add(S[2]+1.7+k*0.067,flap(),0.08)
add(S[2]+2.3,buzz(0.4),0.12); add(S[2]+2.3,chirp(900,300,0.4),0.05)
add(S[2]+2.45,coo(),0.18); add(S[2]+3.05,coo(0.5),0.12)
waltz(S[2]+2.4,S[3],g=0.55,bar0=6)
# s3
waltz(S[3],S[3]+1.2,g=0.55,mel=False,bar0=4)
add(S[3]+0.45,glock(783.99,0.5),0.12); add(S[3]+0.65,glock(1046.5,0.8),0.12)   # bon-jour
add(S[3]+1.15,swish(),0.08)
for k,f in enumerate((523.25,659.25,783.99,1046.5)): add(S[3]+2.15+k*0.09,glock(f,0.7 if k<3 else 1.3),0.14)
waltz(S[3]+2.2,S[4],g=0.85,bar0=4)
add(S[3]+3.15,glock(1318.5,0.8),0.1); add(S[3]+3.25,glock(1568,0.9),0.08)
# end card
add(S[4],chord([261.63,329.63,392.0,523.25],1.2),0.12); add(S[4],bass(130.81,0.8),0.3)
waltz(S[4]+0.24,T,beat=0.25,g=0.9,bar0=4)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep49.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
