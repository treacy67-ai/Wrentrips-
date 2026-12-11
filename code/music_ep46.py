"""Soundtrack for ep46 (mini golf windmill). Original bouncy fairground calliope in F major, 2/4 oom-pa with a plinky organ tune and woodblock; s0: putter tick, rolling rattle, wooden CLONK and a rolling-back slide; s1: tick-tock suspense with four CLONKs each a step higher and more annoyed; s2: rising wind-up, WHACK, metal CLANG, descending whistle arc and a SPLOSH into the tea; s3: tiny tap, bright PING, cartoon BONK, hollow PLOP, then a fanfare; warm calliope reprise on the end card. Synthesised with numpy. 19.8 s, 44.1 kHz."""
import numpy as np, wave, os
SR=44100; T=19.8; n=int(SR*T); out=np.zeros(n)
OUT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","build","ep46")); os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(46)
def add(t0,sig,g=1.0):
    i=int(t0*SR); j=min(n,i+len(sig))
    if 0<=i<n: out[i:j]+=sig[:j-i]*g
def env(d): return np.arange(int(SR*d))/SR
def organ(f,d=0.25):
    t=env(d); s=np.sin(2*np.pi*f*t)+0.5*np.sin(4*np.pi*f*t)+0.3*np.sin(6*np.pi*f*t)+0.15*np.sign(np.sin(2*np.pi*f*t))
    return s*np.minimum(1,t*200)*np.minimum(1,(d-t)*40)
def pluck(f,d=0.3):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(4*np.pi*f*t))*np.exp(-t*12)*(1-np.exp(-t*600))
def glock(f,d=0.8):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*5)
def wood(f=900,d=0.12):
    t=env(d); return np.sin(2*np.pi*f*t)*np.exp(-t*45)
def clonk(f=220,d=0.3):
    t=env(d); return (np.sin(2*np.pi*f*t)+0.6*np.sin(2*np.pi*f*2.3*t)+0.3*rng.normal(size=len(t))*np.exp(-t*80))*np.exp(-t*18)
def clang(d=0.9):
    t=env(d); s=sum(np.sin(2*np.pi*f*t)*a for f,a in ((523,1),(1187,0.6),(1730,0.5),(2615,0.3))); return s*np.exp(-t*5)
def roll(d):
    t=env(d); w=rng.normal(size=len(t)); w=np.convolve(w,np.ones(6)/6,'same'); return w*(0.6+0.4*np.sin(2*np.pi*28*t))
def slide(f0,f1,d):
    t=env(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.minimum(1,t*30)*np.minimum(1,(d-t)*10)
def kick(d=0.2):
    t=env(d); return np.sin(2*np.pi*(50+100*np.exp(-t*35))*t)*np.exp(-t*14)
def splosh(d=0.5):
    t=env(d); w=np.convolve(rng.normal(size=len(t)),np.ones(12)/12,'same'); return (w*4+np.sin(2*np.pi*(300*np.exp(-t*6)+80)*t))*np.exp(-t*8)
def bonk(d=0.35):
    t=env(d); return np.sin(2*np.pi*(600*np.exp(-t*12)+120)*t)*np.exp(-t*10)
def plop(d=0.3):
    t=env(d); return np.sin(2*np.pi*(250+500*t/d)*t)*np.exp(-t*14)
S=[0.0,3.8,8.2,12.6,16.6]
F,Bb,C7,Dm=[87.31,220.0,261.63,349.23],[116.54,233.08,293.66,349.23],[130.81,233.08,261.63,329.63],[146.83,220.0,293.66,349.23]
mel=[523.25,0,587.33,659.25,698.46,0,659.25,587.33,523.25,0,440.0,0,466.16,523.25,587.33,0,
     523.25,0,587.33,659.25,698.46,0,783.99,698.46,659.25,0,587.33,659.25,698.46,0,0,0]
def calliope(t0,t1,beat=0.2,g=1.0,mel_on=True):
    t=t0;k=0;chs=[F,F,Bb,Bb,C7,C7,F,F]
    while t<t1-0.05:
        ch=chs[(k//4)%8]
        if k%2==0: add(t,pluck(ch[0],0.25),0.25*g); add(t,kick(0.12),0.06*g)
        else:
            for f in ch[1:]: add(t,organ(f,0.12),0.018*g)
            add(t,wood(1200,0.06),0.05*g)
        if mel_on and mel[k%32]: add(t,organ(mel[k%32],0.18),0.05*g)
        k+=1; t+=beat
# s0: tune from frame 0; tick, roll, CLONK, roll back
calliope(0.0,1.05)
add(0.7,wood(1500,0.08),0.3); add(0.7,roll(0.35),0.05)
add(1.05,clonk(200),0.5)
add(1.1,roll(0.9),0.04); add(1.1,slide(500,250,0.8),0.05)
calliope(2.0,S[1],g=0.8)
# s1: tick-tock suspense, four clonks rising
for k in range(22): add(S[1]+k*0.2,wood(1400 if k%2 else 1000,0.05),0.12)
for k in range(11): add(S[1]+k*0.4,pluck([87.31,98.0,87.31,82.41][k%4],0.35),0.2)
for i,h in enumerate((0.5,1.4,2.3,3.2)):
    add(S[1]+h,wood(1500,0.08),0.25); add(S[1]+h,roll(0.35),0.04)
    add(S[1]+h+0.35,clonk(200*1.12**i),0.5)
    add(S[1]+h+0.4,slide(450*1.12**i,300,0.3),0.04)
add(S[1]+3.6,organ(277.18,0.4),0.04); add(S[1]+3.85,organ(261.63,0.5),0.04)
# s2: wind-up, WHACK, CLANG, whistle arc, SPLOSH, calm tune again
add(S[2]+0.2,slide(200,900,0.75),0.06)
for k in range(6): add(S[2]+0.2+k*0.12,wood(900+k*120,0.05),0.12)
add(S[2]+1.0,clonk(120,0.3),0.5); add(S[2]+1.0,kick(0.25),0.4)
add(S[2]+1.15,clang(),0.25)
add(S[2]+1.2,slide(1400,350,0.8),0.07)
add(S[2]+2.0,splosh(),0.5)
for k,f in enumerate((1046.5,1318.5)): add(S[2]+2.3+k*0.15,glock(f,0.6),0.04)
calliope(S[2]+2.6,S[3],g=0.7)
# s3: tap, PING, BONK, PLOP, fanfare
for k in range(4): add(S[3]+k*0.2,pluck([87.31,116.54,130.81,87.31][k],0.3),0.15)
add(S[3]+0.9,wood(1800,0.05),0.2); add(S[3]+0.9,roll(0.35),0.03)
add(S[3]+1.25,glock(1760,0.7),0.12); add(S[3]+1.25,slide(900,1600,0.25),0.04)
add(S[3]+1.3,slide(700,1400,0.32),0.04); add(S[3]+1.62,slide(1400,700,0.32),0.04)
add(S[3]+1.95,bonk(),0.5)
add(S[3]+2.35,plop(),0.5)
for k,f in enumerate((523.25,659.25,783.99,1046.5)): add(S[3]+2.45+k*0.1,organ(f,0.3 if k<3 else 0.8),0.07)
for f in (349.23,440.0,523.25): add(S[3]+2.85,organ(f,0.9),0.04)
calliope(S[3]+3.0,S[4],g=0.7,mel_on=False)
# end card
for f in (174.61,261.63,349.23,440.0): add(S[4],organ(f,1.0),0.03)
calliope(S[4]+0.1,T,beat=0.22,g=0.9)
out*=np.minimum(1,(T-np.arange(n)/SR)/0.8); out=out/np.abs(out).max()*0.8
w=wave.open(os.path.join(OUT,'music_ep46.wav'),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
