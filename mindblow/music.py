"""Original 120 BPM score, synthesised from scratch and locked to the cuts in render.py."""
import numpy as np,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100;D=36;N=SR*D;rng=np.random.default_rng(3);B=.5
L=np.zeros((N,2));PAD=np.zeros((N,2));SEND=np.zeros((N,2))
def filt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def add(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if i>=N or i<0:return
    x=x[:N-i]; x=x if x.ndim==2 else np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*1.2
    b[i:i+len(x)]+=x*g
T=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def saw(f,d,det=.12,v=5):
    t=T(d);o=np.zeros((len(t),2))
    for k in range(v):
        ff=f*2**((k-(v-1)/2)*det/12);p=(ff*t+rng.random())%1;o[:,k%2]+=2*p-1;o[:,1-k%2]+=.4*(2*p-1)
    return o/v
t=T(.4);kick=np.sin(2*np.pi*(48*t+38*(1-np.exp(-t*28))/ (28/6)))*np.exp(-t*7)+.3*rng.standard_normal(len(t))*np.exp(-t*300)
kick=np.tanh(kick*1.8)
t=T(.35);clap=filt(rng.standard_normal(len(t)),[900,7000],'band')*(np.exp(-t*16)+.6*np.exp(-((t-.012)%.012)*300)*(t<.036))
t=T(.09);hat=filt(rng.standard_normal(len(t)),8000,'high')*np.exp(-t*60)
def boom(d=2.6):
    t=T(d);return np.tanh(2*np.sin(2*np.pi*(34*t+30*(1-np.exp(-t*6))/6*2))*np.exp(-t*1.7))+.5*filt(rng.standard_normal(len(t)),1800)*np.exp(-t*4)
def whoosh(d,up=True):
    t=T(d);n=rng.standard_normal(len(t));e=(t/d)**2.6 if up else (1-t/d)**2.5
    lo,hi=filt(n,700),filt(n,3000,'high');m=(t/d) if up else 1-t/d
    return (lo*(1-m)*2+hi*m)*e
def riser(d,f0=110,f1=880):
    t=T(d);f=f0*(f1/f0)**(t/d);p=np.cumsum(f)/SR
    return ((2*(p%1)-1)+(2*(p*1.007%1)-1))*.5*(t/d)**2
CH=[(41,[60,65,68,72]),(37,[61,65,68,73]),(44,[60,63,68,75]),(39,[58,63,67,70])] # Fm Db Ab Eb
bar=lambda t:CH[int(t//2)%4]
def chord(t,d,g,cut,buf=PAD):
    for m in bar(t)[1]:
        x=saw(hz(m),d);n=len(x);e=np.minimum(1,np.arange(n)/300)*np.minimum(1,(n-np.arange(n))/900);add(buf,filt(x,cut)*e[:,None],t,g)
def bass(t,d,g):
    r=bar(t)[0]-0;q=T(d);f=hz(r)/1;f=f if f>50 else f*1
    x=np.sin(2*np.pi*f*q)+.35*np.tanh(3*np.sin(2*np.pi*f*2*q+2*np.sin(2*np.pi*f*q)));add(PAD,x*np.minimum(1,(len(q)-np.arange(len(q)))/400)*np.minimum(1,q*300),t,g)
def pluck(t,m,g,pan=0):
    q=T(.45);f=hz(m);x=(np.sin(2*np.pi*f*q+1.6*np.exp(-q*14)*np.sin(4*np.pi*f*q)))*np.exp(-q*9);add(SEND,x,t,g,pan);add(L,x,t,g*.6,pan)
def arp(a,b,g,step=.125):
    P=[0,1,2,3,2,1,3,2];n=int(round((b-a)/step))
    for i in range(n):
        t=a+i*step;c=bar(t)[1];pluck(t,c[P[i%8]]+12*(1+(i%16>11)),g*(1 if i%4==0 else .7),.6*np.sin(i*.9))
def drop(a,b):
    n=int((b-a)/B)
    for i in range(n):
        t=a+i*B;KICKS.append(t);add(L,kick,t,.95)
        if i%2:add(L,clap,t,.42);add(SEND,clap,t,.12)
        add(L,hat,t+.25,.28,.2);add(L,hat,t+.125,.12,-.3);add(L,hat,t+.375,.14,.3)
        for o,d in((0,.18),(.25,.22)):chord(t+o,d,.17,6500)
        bass(t,.24,.30);bass(t+.25,.24,.42)
        if a<12: add(L,whoosh(.22),t+.28,.16,(-1)**i*.5) # each portal fly-through
    arp(a,b,.13)
KICKS=[]
# A 0-4 hook
add(L,boom(1.6),0,.55)
for t in np.arange(0,4,.5):add(L,hat,t,.3);pluck(t,[84,80][int(t*2)%2],.16)
for t in(0,2):chord(t,2,.10,900)
arp(2,4,.12);add(L,riser(2),2,.16);add(L,whoosh(1.9),2.05,.35);add(L,whoosh(.45),.55,.2);add(L,whoosh(.45),1.55,.2)
for i in range(8):add(L,clap,3+i*.125,.05+.03*i)
# B drop
add(L,boom(),4,.7);drop(4,12);add(L,whoosh(.8),11.2,.3)
# C bend, D time melt (half-time)
for t in(12,14,16,18):add(L,boom(2),t,.6);add(L,whoosh(.6,False),t,.2);add(L,clap,t+1,.4);add(SEND,clap,t+1,.3);chord(t,1.95,.13,1500 if t<16 else 700);bass(t,1.7,.33)
arp(12,16,.15);arp(16,18,.12,.25)
for i,m in enumerate([87,84,82,80,77,75,72,68]):pluck(18+i*.22+i*i*.004,m,.17,(-1)**i*.6)
add(L,whoosh(1.7),18.2,.35)
# E tunnel build
add(L,boom(),20,.55)
for t in np.arange(20,23.5,.5):KICKS.append(t);add(L,kick,t,.6)
for i in range(16):add(L,clap,20+i*.125*2 if i<8 else 22+(i-8)*.125,.08+.012*i)
for i in range(16):add(L,clap,23+i*.0625,.1+.018*i)
for t in(20,22):chord(t,2 if t<22 else 1.8,.10+.03*(t>20),1500+1500*(t>20))
arp(20,23.75,.13);add(L,riser(3.8,87,1396),20,.2);add(L,whoosh(3.8),20,.35)
# F second drop
add(L,boom(),24,.75);drop(24,28)
for i in range(8):add(L,whoosh(.18),24+i*.5+.31,.16)
# G mosaic: opens up, reveal hit at 32.35, dive back into the loop
add(L,boom(3),28,.6)
for t in(28,30):chord(t,2,.11,1200+(t-28)*900);bass(t,1.9,.28)
arp(28,32,.13);add(L,riser(2.3,110,660),30.05,.1);add(L,whoosh(2.2),30.15,.3)
add(L,boom(3),32.35,.85);add(SEND,clap,32.35,.5)
for t,d in((32.35,1.6),(34,1.9)):chord(t,d,.2 if t<33 else .12,5000 if t<33 else 2000);bass(t,d,.32)
arp(33,36,.11);add(L,riser(1.95,110,1100),34.02,.15);add(L,whoosh(1.95),34.02,.42)
# sidechain, reverb, master
sc=np.ones(N);q=T(.3);env=1-.78*np.exp(-q*11)
for k in KICKS:
    i=int(k*SR);sc[i:i+len(q)]=np.minimum(sc[i:i+len(q)],env[:N-i])
PAD*=sc[:,None]
q=T(1.9);ir=np.stack([rng.standard_normal(len(q))*np.exp(-q*3.4) for _ in 'LR'],1);ir=filt(ir,5500);ir/=np.sqrt((ir**2).sum(0))
S=SEND+.18*PAD+.06*L
wet=np.stack([fftconvolve(S[:,c],ir[:,c])[:N] for c in(0,1)],1)
m=filt(L+PAD+.55*wet,28,'high');m=np.tanh(m*1.05);m[-300:]*=np.linspace(1,0,300)[:,None];m/=np.abs(m).max()/.93
wavfile.write(sys.argv[1],SR,(m*32767).astype(np.int16))
