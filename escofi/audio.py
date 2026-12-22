import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt
R=48000; D=43.2; n=int(D*R); rng=np.random.default_rng(3); B=.6
subprocess.run("ffmpeg -v error -y -i vo/vo.wav -af highpass=f=85,afftdn=nr=8:nf=-45,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=4 vo/clean.wav".split(),check=True)
v,_=sf.read("vo/clean.wav")
def cut(a,b):  # quietest 20ms near
    c=np.arange(int(a*R),int(b*R),240); return c[np.argmin([np.sum(v[i-480:i+480]**2) for i in c])]
c1,c2=cut(8.80,9.06),cut(36.05,36.30); print("cuts",c1/R,c2/R)
vo=np.zeros(n)
for a,b,o in((0,c1,0),(c1,c2,.7),(c2,len(v),1.6)):
    s=v[a:b].copy(); f=480; s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); p=a+int(o*R); s=s[:n-p]; vo[p:p+len(s)]+=s
vo/=np.abs(vo).max()
mus,fx=np.zeros((n,2)),np.zeros((n,2))
def add(b,s,t,g=1,p=0):
    i=int(t*R)
    if i>=n: return
    s=s[:n-i]; b[i:i+len(s),0]+=s*g*(1-max(p,0)); b[i:i+len(s),1]+=s*g*(1+min(p,0))
def flt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=R,output='sos'),x)
T=lambda d:np.arange(int(d*R))/R
def kick(): t=T(.35); return np.sin(2*np.pi*(48*t+ 110*.035*(1-np.exp(-t/.035))))*np.exp(-t/.11)
def clap(): t=T(.22); x=flt(rng.normal(0,1,len(t)),[900,6000],'band'); return x*(np.exp(-t/.05)+.6*np.exp(-abs(t-.012)/.004))
def hat(d=.03): t=T(d*5); return flt(rng.normal(0,1,len(t)),7500,'high')*np.exp(-t/d)
def pluck(f,d=1.1):
    N=int(R/f); k=int(d*R); y=np.zeros(k); y[:N]=flt(rng.uniform(-1,1,N),5000,'low')
    for s in range(N,k,N):
        e=min(s+N,k); q=y[s-N:s]; y[s:e]=(.996*.5*(q+np.roll(q,1)))[:e-s]
    y*=np.minimum(1,np.arange(k)/60)*np.linspace(1,0,k)**.5; return y/np.abs(y).max()
def bass(f,d): t=T(d); x=np.tanh(2*np.sin(2*np.pi*f*t)); return x*np.minimum(1,t/.008)*np.exp(-t/.45)
def pad(fs,d):
    t=T(d); x=sum(np.sin(2*np.pi*f*q*t+i)*.5**(h) for i,f in enumerate(fs) for h,q in enumerate((1,2.003,3))); return x*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.3)/len(fs)
mid=lambda m:440*2**((m-69)/12)
root=[45,41,48,43]; ch=[(57,60,64),(57,60,65),(55,60,64),(55,59,62)]
mel=[[76,None,79,81,None,79,76,None],[81,None,84,81,None,79,76,74],[72,None,76,79,None,76,74,None],[74,76,None,79,None,74,71,None]]
mute=(36.8,37.8)
for b in range(18):
    t0=b*2.4; pre=b<4; q=b%4
    add(mus,pad([mid(x) for x in ch[q]],2.4),t0,.10 if pre else .08)
    for k in range(8):
        t=t0+k*.3
        if mute[0]<=t<mute[1]-.01 or t>42.7: continue
        if pre:
            if t<8.4:
                if k%4==0: add(mus,kick(),t,.45)
                if k%2: add(mus,hat(.012),t,.07,.4)
                if k in(0,3,6): add(mus,pluck(mid(mel[q][k] or 76)-0),t,.10,-.3)
        else:
            if k%4 in(0,) or k==5 : add(mus,kick(),t,.75)
            if k in(2,6): add(mus,clap(),t,.22)
            add(mus,hat(.02 if k%2==0 else .045),t,.09,.3)
            if k in(3,7): add(mus,hat(.012),t+.15,.06,-.3)
            if k in(0,3,5): add(mus,bass(mid(root[q]-12 if root[q]>43 else root[q]),.55),t,.30)
            if mel[q][k]: add(mus,pluck(mid(mel[q][k])),t,.24,-.35 if k%2 else .35)
i,j=[int(x*R) for x in mute]; mus[i-1200:i]*=np.linspace(1,0,1200)[:,None]; mus[i:j]=0
def whoosh(d=.4,g=1):
    t=T(d); x=rng.normal(0,1,len(t)); e=np.exp(-((t-d*.55)/(d*.2))**2); return (flt(x,[400,2500],'band')+.4*flt(x,5000,'high')*e)*e*g
def impact(): t=T(1.4); return np.sin(2*np.pi*(34*t+3.2*(1-np.exp(-t/.05))))*np.exp(-t/.4)+.35*flt(rng.normal(0,1,len(t)),1800,'low')*np.exp(-t/.13)
def riser(d): t=T(d); x=rng.normal(0,1,len(t)); u=t/d; return flt(x,2500,'high')*u**3*.5+np.sin(2*np.pi*(180*t+260*t*t/d))*u**2*.25
def ding(f=1568): t=T(.9); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.08))*np.exp(-t/.25)
add(fx,impact(),0,.5); add(fx,whoosh(.7),0,.35); add(fx,impact(),1.82,.6)
for k in range(4): add(fx,flt(rng.normal(0,1,int(.11*R)),[1200,7000],'band'),2.7+k*.15,.10)
t=T(2.4); add(fx,flt(rng.normal(0,1,len(t)),3000,'high')*.05+(rng.random(len(t))>.9997)*.7,4.65,.6)
add(fx,riser(2.2),7.35,.38); add(fx,whoosh(.9),8.0,.5); add(fx,impact(),9.6,1.0)
for x in(11.35,12.0,12.7,16.0,19.4,23.4,26.4,31.65,39.1): add(fx,whoosh(),x-.22,.42)
for x in(14.4,32.4,37.8): add(fx,impact(),x,.55)
for x in(21,21.6,22.2,24.6,24.66,24.72,24.78,30): add(fx,hat(.03)+0,x,.25); add(fx,ding(900),x,.05)
add(fx,ding(),35.1,.16); add(fx,ding(2093),35.2,.12); add(fx,ding(1318),37.75,.14); add(fx,whoosh(.9),39.95,.5); add(fx,ding(),40.95,.1)
# duck
env=np.abs(vo); env=np.maximum.reduceat(env,np.arange(0,n,480)); g=np.zeros(len(env)); s=0
for i,e in enumerate(env): e=min(e*4,1); s+=(e-s)*(.45 if e>s else .045); g[i]=s
g=np.interp(np.arange(n),np.arange(len(g))*480,g)[:,None]
mus/=np.abs(mus).max(); fx/=np.abs(fx).max()
end=np.ones(n); k=int(.35*R); end[-k:]=np.linspace(1,0,k); end=end[:,None]
V=vo[:,None]*np.ones(2)
for nm,mm in(("full",.78),("nomusic",0)):
    x=(V*.85+mus*mm*(1-.62*g)+fx*.5*(1-.35*g))*end; sf.write(f"out/{nm}.wav",(np.tanh(x*.8)).astype(np.float32),R)
v2=np.sqrt(np.mean((V*.85)[g[:,0]>.5]**2)); m2=np.sqrt(np.mean((mus*.78*(1-.62*g))[g[:,0]>.5]**2)); print("VO-music dB",20*np.log10(v2/m2))
