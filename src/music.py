"""Muzik latar asli (disintesis, bebas hak cipta). Guna: python music.py out.wav durasi cut1,cut2,... impact1,impact2"""
import sys, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR=44100; B=0.625
out,dur=sys.argv[1],float(sys.argv[2])
cuts=[float(x) for x in sys.argv[3].split(',')]; imps=[float(x) for x in sys.argv[4].split(',')]
N=int(SR*(dur+1)); rng=np.random.default_rng(3)
f=lambda m:440*2**((m-69)/12)
def lp(x,c,b='low'): return sosfilt(butter(2,c,b,fs=SR,output='sos'),x)
dry=np.zeros((N,2)); wet=np.zeros((N,2))
def put(b,t,s,g,pan=0):
    i=int(t*SR); n=min(len(s),N-i)
    if n<=0: return
    b[i:i+n,0]+=s[:n]*g*np.sqrt((1-pan)/2); b[i:i+n,1]+=s[:n]*g*np.sqrt((1+pan)/2)
def piano(m,d=2.6):
    t=np.arange(int(d*SR))/SR; s=0
    for k in range(1,8):
        fk=f(m)*k*np.sqrt(1+.0004*k*k)
        if fk<9000: s=s+np.sin(2*np.pi*fk*t)*np.exp(-t*(1.1+.75*k))/k**1.5
    return s*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.2)
def pad(ms,d):
    t=np.arange(int(d*SR))/SR; s=0
    for m in ms:
        for c in(-.07,.06): s=s+2*((f(m+c)*t+rng.random())%1)-1
    return lp(s,1100)*np.clip(t/.9,0,1)*np.clip((d-t)/.9,0,1)
ch=[(38,[62,66,69,76]),(35,[62,66,69,74]),(43,[62,67,71,78]),(45,[61,64,69,74])]
bar=4*B; nb=int(np.ceil(dur/bar))
for b in range(nb):
    t0=b*bar; bass,c=ch[b%4]; last=t0>=dur-bar
    put(wet,t0,pad(c,bar+.9),.020); put(dry,t0,pad(c,bar+.9),.012)
    put(dry,t0,piano(bass,3.2),.26); put(wet,t0,piano(bass+12,3),.10)
    pat=[0,1,2,3,2,1,2,3]
    for i,p in enumerate(pat):
        if last and i>3: break
        s=piano(c[p]+(12 if b%2 and i>=4 else 0)); g=.15*(1 if i%4==0 else .75)
        put(dry,t0+i*B/2,s,g,(p-1.5)*.25); put(wet,t0+i*B/2,s,g*.8,-(p-1.5)*.25)
    if b>=1 and not last:
        t=np.arange(int(.32*SR))/SR; k=np.sin(2*np.pi*(46*t+7*(1-np.exp(-t*32))))*np.exp(-t*11)
        for q in (0,2): put(dry,t0+q*B,k,.42)
        sn=lp(rng.normal(size=int(.2*SR)),[1500,7000],'band')*np.exp(-np.arange(int(.2*SR))/SR*24)
        for q in(1,3): put(dry,t0+q*B,sn,.13); put(wet,t0+q*B,sn,.08)
        h=lp(rng.normal(size=int(.06*SR)),7000,'high')*np.exp(-np.arange(int(.06*SR))/SR*70)
        for q in range(8): put(dry,t0+q*B/2,h,.05 if q%2 else .03,.3)
for c in cuts:   # whoosh halus pada setiap potongan
    d=.6; t=np.arange(int(d*SR))/SR; s=lp(rng.normal(size=len(t)),[500,4500],'band')*np.sin(np.pi*(t/d))**3
    put(dry,max(0,c-.3),s,.10); put(wet,max(0,c-.3),s,.10)
for c in imps:
    t=np.arange(int(2.2*SR))/SR; put(dry,c,np.sin(2*np.pi*(36*t+9*(1-np.exp(-t*14))))*np.exp(-t*2.4),.5)
    for j,m in enumerate([86,90,93,98]): put(wet,c+j*.05,piano(m,2),.12,(j-1.5)*.4)
L=int(2.4*SR); ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*2.9)[:,None]; ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([lp(fftconvolve(wet[:,i],ir[:,i])[:N],5500) for i in(0,1)],1)
x=dry+rv*.9; x=np.stack([lp(x[:,i],28,'high') for i in(0,1)],1)
x=x[:int(dur*SR)]; t=np.arange(len(x))/SR; x*=(np.clip(t/.05,0,1)*np.clip((dur-t)/1.2,0,1))[:,None]
x=np.tanh(x/np.abs(x).max()*1.6)*.8
wavfile.write(out,SR,(x*32767).astype('int16'))
