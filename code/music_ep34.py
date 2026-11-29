"""Soundtrack for ep34 (airport check-in, overweight bag). Original plucky travel bossa synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep34")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(34)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def pluck(f,d=0.5,damp=0.996):                         # Karplus-Strong string
    N=max(2,int(SR/f)); buf=rng.uniform(-1,1,N); m=int(SR*d); y=np.zeros(m)
    for i in range(m):
        y[i]=buf[i%N]; buf[i%N]=damp*0.5*(buf[i%N]+buf[(i+1)%N])
    return y*np.minimum(1,(d-env(d))*20)
def bass(f,d=0.4):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.2*np.sin(4*np.pi*f*t))*np.exp(-t*5)*(1-np.exp(-t*300))
def shaker(d=0.05):
    t=env(d); w=rng.normal(size=len(t)); w=w-np.convolve(w,np.ones(4)/4,'same'); return w*np.exp(-t*80)
def thump(d=0.3):
    t=env(d); return np.sin(2*np.pi*(55+90*np.exp(-t*30))*t)*np.exp(-t*12)+0.3*rng.normal(size=len(t))*np.exp(-t*60)
def beep(f=1800,d=0.09):
    t=env(d); return np.sign(np.sin(2*np.pi*f*t))*0.5*np.minimum(1,(d-t)*200)
def buzz(d=0.5,f=110):
    t=env(d); return np.sign(np.sin(2*np.pi*f*t))*0.6*(1-np.exp(-t*200))*np.minimum(1,(d-t)*40)
def whoosh(d,f0=0.3,f1=1.0):
    t=env(d); w=rng.normal(size=len(t)); w=np.convolve(w,np.ones(10)/10,'same')
    return w*np.sin(np.pi*t/d)**2*(f0+(f1-f0)*t/d)
def pop(f=700):
    t=env(0.12); return np.sin(2*np.pi*(f+2500*np.exp(-t*40))*t)*np.exp(-t*30)
def boing(d=0.45):
    t=env(d); return np.sin(2*np.pi*(180+120*np.sin(2*np.pi*9*t)*np.exp(-t*4))*t)*np.exp(-t*5)
def zipper(d=0.5):
    t=env(d); clicks=(np.sin(2*np.pi*(40+60*t/d)*t)>0.95).astype(float)
    return np.convolve(clicks*rng.normal(size=len(t)),np.exp(-np.arange(200)/30),'same')*0.4
def ding(f=1318.5,d=1.2):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*3)
# bossa groove in G: Gmaj7 - Em7 - Am7 - D7
beat=60/112
prog=[(98.0,[196.0,246.94,293.66,369.99]),(82.41,[196.0,246.94,293.66,329.63]),(110.0,[196.0,261.63,329.63,220.0]),(73.42,[185.0,220.0,261.63,293.66])]
mel=[587.33,0,493.88,0, 659.25,587.33,0,493.88, 523.25,0,440.0,493.88, 587.33,0,0,0,
     739.99,0,659.25,0, 587.33,493.88,0,440.0, 523.25,0,587.33,0, 493.88,0,0,0]
PL={}
def pl(f,d):
    k=(round(f,2),d)
    if k not in PL: PL[k]=pluck(f,d)
    return PL[k]
def groove(t0,t1,g=1.0,lead=True,tempo=1.0):
    t=t0; k=0; e=beat*tempo/2
    while t<t1-0.05:
        bar=(k//8)%4; root,ch=prog[bar]; st=k%8
        if st in (0,3,4,7): add(t,bass(root if st in (0,4) else root*1.5),0.35*g)
        if st in (1,3,6):
            for j,f in enumerate(ch): add(t+0.008*j,pl(f,0.4),0.05*g)
        add(t,shaker(),0.04*g*(1.4 if st%2 else 1))
        f=mel[k%32]
        if f and lead: add(t,pl(f*1.0,0.5),0.11*g)
        k+=1; t+=e
S=[0.0,3.8,8.2,12.6,16.6]
# s0: bag thump, scale ticks counting up, error beeps
groove(0.0,3.8,g=0.8)
add(0.45,thump(),0.45)
for j in range(10): add(0.55+j*0.075,beep(2400,0.03),0.05)
add(1.3,beep(),0.25); add(1.5,beep(),0.25); add(1.55,buzz(0.3,140),0.08)
# s1: a whoosh + pop per jumper
groove(S[1],S[2],g=0.75)
for i in range(6):
    ta=S[1]+0.3+0.45*i; add(ta,whoosh(0.45,0.2,0.8),0.18); add(ta+0.43,pop(600+60*i),0.12)
add(S[1]+3.1,ding(987.77,0.6),0.05)
# s2: hats pop, more jumpers, socks boing, buzzer "still over"
groove(S[2],S[2]+2.8,g=0.7,tempo=0.9)
for tk in (0.45,0.95): add(S[2]+tk,pop(900),0.14)
for tk in (1.35,1.75,2.15): add(S[2]+tk-0.3,whoosh(0.3,0.2,0.8),0.14); add(S[2]+tk,pop(700),0.1)
add(S[2]+2.3,boing(),0.18)
add(S[2]+2.85,buzz(0.6,98),0.12)
groove(S[2]+3.4,S[3],g=0.5,lead=False)
# s3: zip, the lift, scale counts down, green ding
add(S[3]+0.3,zipper(0.5),0.35)
add(S[3]+0.6,whoosh(0.8,0.1,1.0),0.2)
for j in range(8): add(S[3]+0.9+j*0.06,beep(2000-80*j,0.03),0.05)
for j,f in enumerate((783.99,987.77,1174.66,1567.98)): add(S[3]+1.4+j*0.07,ding(f,1.0),0.07)
groove(S[3]+1.6,S[4],g=0.85)
# end card: resolve on Gmaj9 + bright ding
for f in (98.0,196.0,246.94,293.66,369.99,440.0): add(S[4],pl(f,2.6),0.12)
add(S[4],bass(49.0,2.0),0.3)
add(S[4]+0.3,ding(1567.98,1.5),0.08)
groove(S[4]+0.5,T,g=0.6)
for f in (196.0,246.94,293.66,369.99):
    tt=env(T-S[4]); add(S[4],np.sin(2*np.pi*f*tt)*np.minimum(1,tt*3),0.025)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep34.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
