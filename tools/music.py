"""Muzik latar asli (sintesis sendiri, tiada sampel) - 120 BPM, 34 s."""
import numpy as np, sys
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR=44100; B=.5; T=34; N=int(SR*(T+1)); rng=np.random.default_rng(7)
dry=np.zeros((N,2)); wet=np.zeros((N,2)); kick=[]
def add(x,t,g=1,pan=0,send=0):
    i=int(t*SR); x=x[:max(0,N-i)]; s=np.stack([x*(1-pan)**.5,x*(1+pan)**.5],1)*g
    dry[i:i+len(x)]+=s; wet[i:i+len(x)]+=s*send
tt=lambda d:np.arange(int(d*SR))/SR
def filt(x,f,k): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
f=lambda m:440*2**((m-69)/12)
def Kick(): t=tt(.3); return np.sin(2*np.pi*(48*t+ -95/28*np.exp(-28*t)))*np.exp(-9*t)
def Dung(): t=tt(.35); return (np.sin(2*np.pi*(110*t-40/30*np.exp(-30*t)))*np.exp(-11*t)+.35*np.sin(2*np.pi*205*t)*np.exp(-18*t))
def Pak(): t=tt(.14); n=rng.standard_normal(len(t)); return filt(n,[900,4200],'band')*np.exp(-38*t)+.4*np.sin(2*np.pi*410*t)*np.exp(-45*t)
def Clap():
    t=tt(.22); n=filt(rng.standard_normal(len(t)),[1000,6000],'band'); e=np.exp(-22*t)
    for d in(.011,.022): e+=np.where(t>d,np.exp(-90*np.maximum(t-d,0)),0)
    return n*e*.6
def Shk(): t=tt(.06); return filt(rng.standard_normal(len(t)),7000,'high')*np.exp(-60*t)
def Bell(m,d=1.1):   # bonang / gamelan
    t=tt(d); h=f(m); return sum(a*np.sin(2*np.pi*h*r*t)*np.exp(-k*t) for r,a,k in((1,1,4),(2.01,.45,7),(2.76,.25,11),(5.4,.1,20)))
def Mar(m): t=tt(.4); h=f(m); return np.sin(2*np.pi*h*t)*np.exp(-9*t)+.3*np.sin(2*np.pi*4*h*t)*np.exp(-26*t)
def Bass(m,d): t=tt(d); h=f(m); return np.tanh(1.6*np.sin(2*np.pi*h*t)+.5*np.sin(4*np.pi*h*t))*np.minimum(1,(d-t)*60)*np.exp(-1.5*t)
def Pad(ms,d):
    t=tt(d); x=sum(np.sin(2*np.pi*f(m)*r*t+p)/k for m in ms for r,p in((1.003,0),(.997,2)) for k in(1,) )
    return x*np.minimum(1,t*6)*np.minimum(1,(d-t)*6)/len(ms)
CH=[(48,(60,64,67)),(43,(59,62,67)),(45,(60,64,69)),(41,(60,65,69))]
MEL=[[(0,79),(.75,76),(1.5,79),(2,81),(3,79),(3.5,76)],[(0,74),(.75,76),(1.5,79),(2.5,74),(3,71)],
     [(0,72),(.75,76),(1.5,81),(2,79),(3,76),(3.5,74)],[(0,77),(.75,76),(1.5,74),(2,72),(3,74),(3.5,76)]]
for b in range(16):
    t0=b*2; r,ch=CH[b%4]; brk=b==10   # bar 10 = jeda sebelum kalendar
    full=b>=1
    add(Pad([m for m in ch],2.05),t0,.10,0,.5)
    for bt,m in MEL[b%4]:
        add(Bell(m),t0+bt*B,.13 if full else .17,.25,.45)
        if b>=3 and not brk: add(Mar(m-12),t0+bt*B,.14,-.3,.2)
    for k in range(8):
        add(Mar(ch[(k*2)%3]+(12 if k%3==0 else 0)),t0+k*.25,.07,-.45 if k%2 else .45,.2)
    if brk:
        for k in range(16): add(Pak(),t0+k*.125,.05+.018*k,0,.2)
        continue
    for q in(0,1.5,2,3.5) : add(Bass(r,.22),t0+q*B,.25)
    for q in range(4): add(Kick(),t0+q*B,.62); kick.append(t0+q*B)
    for q in(1,3): add(Clap(),t0+q*B,.30 if full else .15,0,.25)
    for q in range(16): add(Shk(),t0+q*.125,.10 if q%4==2 else .05,.3)
    for q in(0,3,6,8,11,14): add(Dung(),t0+q*.125,.24,-.15,.15)   # kompang
    for q in(2,4,5,7,10,12,13,15): add(Pak(),t0+q*.125,.15 if q%2==0 else .09,.2,.15)
for m in(48,60,64,67,72,79): add(Bell(m,2) if m>50 else Bass(m,1.2),32,.16,0,.5)
add(Kick(),32,.7); add(Clap(),32,.3,0,.4); add(Dung(),32,.3)
# reverb ringkas
ir=rng.standard_normal((int(1.3*SR),2))*np.exp(-5*np.arange(int(1.3*SR))/SR)[:,None]; L=2*N
rv=np.fft.irfft(np.fft.rfft(wet,L,0)*np.fft.rfft(ir,L,0),L,0)[:N]; rv*=.16/ (np.abs(rv).max()+1e-9)*np.abs(dry).max()
x=dry+rv; x=np.tanh(x/np.abs(x).max()*1.9); x=x[:T*SR]; x[-SR//2:]*=np.linspace(1,0,SR//2)[:,None]
wavfile.write(sys.argv[1],SR,(x/np.abs(x).max()*.9*32767).astype(np.int16))
