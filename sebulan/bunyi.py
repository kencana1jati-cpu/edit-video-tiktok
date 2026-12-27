"""Bunyi kesan sintetik (pop papan tanda, desir tukar babak, loceng penutup)."""
import sys,json,wave,numpy as np
o=json.load(open(sys.argv[1]));SR=44100;buf=np.zeros(int(o['d']*SR)+SR);rng=np.random.default_rng(1)
def add(t,x):
    i=max(0,int(t*SR));x=x[:len(buf)-i];buf[i:i+len(x)]+=x
def pop(k):
    t=np.arange(int(.09*SR))/SR;f=(420+60*(k%4))*(1+1.1*np.exp(-t*60));return .5*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*45)
def desir():
    n=int(.22*SR);x=np.convolve(rng.normal(size=n),np.ones(14)/14,'same');return .22*x*np.sin(np.pi*np.arange(n)/n)**2
def loceng():
    t=np.arange(int(.9*SR))/SR;return .16*sum(np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,d in((1046.5,5),(1568,6),(2093,8)))
for k,t in enumerate(sorted(o['pop'])):add(t,pop(k))
for t in o['cuts']:add(t-.11,desir())
add(o['d']-.85,loceng())
w=wave.open(sys.argv[2],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(buf,-1,1)*32767).astype('<i2').tobytes());w.close()
