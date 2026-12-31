"""Muzik lo-fi malam asli (disintesis). Argumen sama seperti music.py."""
import sys, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR=44100; B=.625
out,dur=sys.argv[1],float(sys.argv[2]); cuts=[float(x) for x in sys.argv[3].split(',')]; imps=[float(x) for x in sys.argv[4].split(',')]
N=int(SR*(dur+1)); rng=np.random.default_rng(5); f=lambda m:440*2**((m-69)/12)
def lp(x,c,b='low'): return sosfilt(butter(2,c,b,fs=SR,output='sos'),x)
keys=np.zeros(N); drums=np.zeros(N); bass=np.zeros(N); wet=np.zeros(N)
def put(b,t,s,g):
    i=int(t*SR); n=min(len(s),N-i)
    if n>0: b[i:i+n]+=s[:n]*g
T=lambda d:np.arange(int(d*SR))/SR
def ep(m,d):
    t=T(d); w=2*np.pi*f(m)*(t+.00025*np.sin(2*np.pi*4.6*t)/4.6)
    return np.sin(w+1.3*np.exp(-t*3)*np.sin(w)+.35*np.exp(-t*14)*np.sin(7*w))*np.exp(-t*.9)*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.15)*(1+.18*np.sin(2*np.pi*3.2*t))
def b808(m,d):
    t=T(d); w=2*np.pi*(f(m)*t+2.2*(1-np.exp(-t*30))); return np.tanh(1.8*np.sin(w))*np.exp(-t*1.5)*np.minimum(1,(d-t)/.08)*np.minimum(1,t/.004)
kick=np.sin(2*np.pi*(44*T(.35)+6.5*(1-np.exp(-T(.35)*36))))*np.exp(-T(.35)*10)
sn=(lp(rng.normal(size=len(T(.28))),[900,6500],'band')*np.exp(-T(.28)*17)+.5*np.sin(2*np.pi*188*T(.28))*np.exp(-T(.28)*26))
hat=lp(rng.normal(size=len(T(.05))),7500,'high')*np.exp(-T(.05)*85)
ch=[(35,[62,66,69,73]),(43,[62,66,69,71]),(40,[62,64,67,71]),(42,[61,64,69,71])]
bar=4*B; nb=int(np.ceil(dur/bar)); S16=B/4
for b in range(nb):
    t0=b*bar; r,c=ch[b%4]; last=t0>=dur-bar
    for t,d,g in((0,2.6*B,.13),(2.5*B,1.6*B,.085)):
        if last and t: break
        for j,m in enumerate(c): s=ep(m,d+.3); put(keys,t0+t+j*.012,s,g); put(wet,t0+t+j*.012,s,g*.7)
    if b%2==1 and not last:
        for q,m in((1.5,c[3]+12),(2,c[2]+12),(3.25,c[1]+12)): s=ep(m,1.2); put(keys,t0+q*B,s,.05); put(wet,t0+q*B,s,.10)
    put(bass,t0,b808(r,1.7*B),.40)
    if last: continue
    if b>=1:
        put(bass,t0+2.5*B,b808(r,1.2*B),.34)
        for q in(0,1.75,2.5): put(drums,t0+q*B,kick,.62)
        for q in(1,3): put(drums,t0+q*B,sn,.24); put(wet,t0+q*B,sn,.07)
        for q in range(8): put(drums,t0+q*B/2+(.018 if q%2 else 0),hat,.13 if q%2==0 else .08)
        if b%2: [put(drums,t0+3.5*B+k*S16/1.5,hat,.05+.02*k) for k in range(3)]
for c in cuts:
    t=T(.5); put(drums,max(0,c-.32),lp(rng.normal(size=len(t)),[300,3000],'band')*(t/.5)**3*np.minimum(1,(.5-t)/.12),.16)
for c in imps: put(bass,c,np.sin(2*np.pi*(33*T(1.8)+8*(1-np.exp(-T(1.8)*12))))*np.exp(-T(1.8)*2.6),.5)
keys=lp(keys,2600); L=int(2*SR); nz=lambda:rng.normal(size=L)*np.exp(-T(2)*3.2)
ch2=[]
for _ in(0,1):
    ir=nz(); ir/=np.sqrt((ir**2).sum()); ch2.append(keys+drums+bass+lp(fftconvolve(wet,ir)[:N],3800)*.9)
x=np.stack(ch2,1)
cr=np.zeros(N); i=rng.integers(0,N,int(dur*9)); cr[i]=rng.normal(size=len(i)); x+=lp(cr,[1200,7000],'band')[:,None]*.10+lp(rng.normal(size=N),[800,5000],'band')[:,None]*.0022
x=np.stack([lp(x[:,i],28,'high') for i in(0,1)],1)[:int(dur*SR)]; t=np.arange(len(x))/SR
x*=(np.clip(t/.03,0,1)*np.clip((dur-t)/1.2,0,1))[:,None]; x=np.tanh(x/np.abs(x).max()*2)*.8
wavfile.write(out,SR,(x*32767).astype('int16'))
