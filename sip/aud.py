import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt
R=48000; D=46.6; n=int(D*R); rng=np.random.default_rng(5)
subprocess.run("ffmpeg -v error -y -i vo/vo.wav -af highpass=f=85,afftdn=nr=8:nf=-45,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=4 vo/clean.wav".split(),check=True)
v,_=sf.read("vo/clean.wav"); CUT=[(3.36,5.10),(7.05,7.33),(15.14,15.42),(24.34,24.60),(42.96,43.20),(43.92,44.40)]
def q(t,w=.07):
    c=np.arange(int((t-w)*R),int((t+w)*R),120); e=[np.sqrt(np.mean(v[i-480:i+480]**2)) for i in c]; j=int(np.argmin(e)); return c[j],20*np.log10(e[j]+1e-9)
vo=np.zeros(n); p=0; prev=0
for a,b in CUT+[(len(v)/R,None)]:
    if b: (x,dx),(y,dy)=q(a,.16 if a<4 else .07),q(b); print(f"cut {x/R:.2f} {dx:.0f}dB -> {y/R:.2f} {dy:.0f}dB")
    else: x=len(v)
    s=v[prev:x].copy(); f=480; s[:f]*=np.linspace(0,1,f); z=2880 if a<4 else f; s[-z:]*=np.cos(np.linspace(0,np.pi/2,z))**2; s=s[:n-p]; vo[p:p+len(s)]+=s; p+=len(s)
    if b: prev=y
vo/=np.abs(vo).max(); mus=np.zeros((n,2)); T=lambda d:np.arange(int(d*R))/R; mid=lambda k:440*2**((k-69)/12)
def flt(x,f,k): return sosfilt(butter(2,f,k,fs=R,output='sos'),x)
def add(s,t,g,p=0):
    i=int(t*R); s=s[:max(n-i,0)]; mus[i:i+len(s),0]+=s*g*(1-max(p,0)); mus[i:i+len(s),1]+=s*g*(1+min(p,0))
def keys(k,d=2.4): t=T(d); f=mid(k); return (np.sin(2*np.pi*f*t+1.2*np.exp(-t/.25)*np.sin(2*np.pi*f*t))+.12*np.sin(2*np.pi*4*f*t)*np.exp(-t/.06))*np.minimum(1,t/.006)*np.exp(-t/.9)*np.minimum(1,(d-t)/.1)
def kick(): t=T(.3); return np.sin(2*np.pi*(50*t+3*(1-np.exp(-t/.03))))*np.exp(-t/.1)
def nz(d,lo): t=T(d*5); return flt(rng.normal(0,1,len(t)),lo,'high')*np.exp(-t/d)
def bass(k,d): t=T(d); return np.sin(2*np.pi*mid(k)*t)*np.minimum(1,t/.01)*np.exp(-t/.6)*np.minimum(1,(d-t)/.05)
ch=[(53,57,60,64),(52,55,59,62),(50,53,57,60),(48,52,55,59)]; ro=[41,40,38,36]; me=[(76,2),(79,5),(74,3),(71,6),(72,2),(77,5),(67,3),(71,6)]
for b in range(20):
    t0=b*2.4; c=ch[b%4]
    if t0>=D: break
    for i,k in enumerate(c): add(keys(k),t0+i*.018,.10,(i-1.5)*.25); add(keys(k,1.2),t0+1.5+i*.012,.055,(i-1.5)*.25)
    k,s=me[b%8]; add(keys(k,1.4),t0+s*.3,.09,.3)
    add(bass(ro[b%4],1.4),t0,.22); add(bass(ro[b%4],.8),t0+1.5,.14)
    if 3.3<t0<43 :
        for s in(0,1.5): add(kick(),t0+s,.24)
        for s in(.6,1.8): add(nz(.035,2500),t0+s,.035)
        for s in range(8): add(nz(.012,8000),t0+s*.3+(.04 if s%2 else 0),.022,.3)
def ding(f): t=T(.9); return np.sin(2*np.pi*f*t)*np.exp(-t/.22)
for t in(15.25,20.9,22.15,29.3): add(ding(1568),t,.05)
env=np.maximum.reduceat(np.abs(vo),np.arange(0,n,480)); g=np.zeros(len(env)); s=0
for i,e in enumerate(env): e=min(e*4,1); s+=(e-s)*(.45 if e>s else .045); g[i]=s
g=np.interp(np.arange(n),np.arange(len(g))*480,g)[:,None]; mus/=np.abs(mus).max(); V=vo[:,None]*np.ones(2)
end=np.ones(n); k=int(.8*R); end[-k:]=np.linspace(1,0,k); end=end[:,None]
for nm,x in(("full",.45),("nomusic",0)):
    M=mus*x*(1-.55*g); sf.write(f"out/{nm}.wav",(np.tanh((V*.85+M)*.8)*end).astype(np.float32),R)
    if x: a=g[:,0]>.5; print("VO-music dB",round(20*np.log10(np.sqrt(np.mean((V*.85)[a]**2)/np.mean(M[a]**2))),1))
