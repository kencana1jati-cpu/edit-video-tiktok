"""52 s arrangement for journey.py, reusing the instruments and mastering in music.py"""
import os
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'music.py')).read()
exec(s.split('KICKS=[]')[0].replace('D=36','D=52'));KICKS=[]
# opening: soft pads, slow piano-like plucks, a breath into the map
for t in(0,2):chord(t,2.2,.13,700);bass(t,1.9,.12)
for t,n in((0,72),(.5,80),(1,84),(1.5,79),(2,77),(2.5,80),(3,85),(3.5,84)):pluck(t,n,.24,.3*np.sin(t*4))
add(SEND,whoosh(1.2,False),0,.10);add(L,whoosh(1.4),2.6,.16)
# travel groove
add(L,boom(),4,.45)
for i in range(36):
    t=4+i*B;KICKS.append(t);add(L,kick,t,.72);add(L,hat,t+.25,.24,.2);add(L,hat,t+.125,.08,-.3)
    if i%2:add(L,clap,t,.26)
    chord(t+.25,.2,.12,2600);bass(t+.25,.24,.34)
arp(4,22,.15)
for t in(6,10,13.5,15.5,18.5,21):add(L,whoosh(.45),t-.45,.38);add(L,boom(1.1),t,.4)   # pin opens
for t in(8,11.5,14.5,16.5,20):add(L,whoosh(.4,False),t,.22)                             # photo falls into map
for t in(10.5,11,16,19,19.5):add(L,whoosh(.2),t-.2,.2)
# flight to London: strip + build
add(L,boom(),22,.45);chord(22,1.95,.12,1200);arp(22,24,.13);add(L,riser(1.95),22,.2);add(L,whoosh(1.95),22,.4)
for i in range(8):add(L,clap,23+i*.125,.07+.03*i)
# Europe drop
add(L,boom(),24,.75);drop(24,32)
for t in(27,30):add(L,whoosh(.35),t-.35,.3)
# fold, tunnel
add(L,boom(2),32,.6);add(L,clap,33,.4);add(SEND,clap,33,.3);chord(32,1.95,.13,1500);bass(32,1.7,.33);arp(32,34,.13)
add(L,boom(),34,.55)
for t in np.arange(34,37.5,.5):KICKS.append(t);add(L,kick,t,.6)
for i in range(8):add(L,clap,34+i*.25,.08+.012*i);add(L,clap,36+i*.125,.15+.01*i)
for i in range(16):add(L,clap,37+i*.0625,.1+.018*i)
for t in(34,36):chord(t,2 if t<36 else 1.8,.10+.03*(t>34),1500+1500*(t>34))
arp(34,37.75,.13);add(L,riser(3.8,87,1396),34,.2);add(L,whoosh(3.8),34,.35)
# stats: counters tick up
add(L,boom(3),38,.8)
for t in(38,40):chord(t,1.95,.15,3000);bass(t,1.8,.3)
for i in range(16):t=38+i*.25;add(L,hat,t,.22,.3*(-1)**i);(i%2==0) and (KICKS.append(t),add(L,kick,t,.45))
arp(38,42,.14)
# mosaic + loop
add(L,boom(3),42,.6)
for t in(42,44):chord(t,2,.11,1200+(t-42)*900);bass(t,1.9,.28)
arp(42,46,.13);add(L,riser(2.3,110,660),44.05,.1);add(L,whoosh(2.2),44.15,.3)
add(L,boom(3),46.35,.85);add(SEND,clap,46.35,.5)
for t,d in((46.35,1.6),(48,2),(50,1.9)):chord(t,d,.2 if t<47 else .12,5000 if t<47 else 2000);bass(t,d,.32)
arp(47,52,.11);add(L,riser(1.95,110,1100),50.02,.15);add(L,whoosh(1.95),50.02,.42)
exec(s[s.index('# sidechain'):])
