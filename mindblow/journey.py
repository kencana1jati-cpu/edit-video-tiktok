"""Journey map x photo recap. usage as render.py: START END OUT | stills OUT.jpg t..."""
import sys,render as r,numpy as np,cv2
from render import W,H,FPS,ease,np,cv2
r.NAMES+=['labuan','pink','macau','hk','jetty','decker'];r.GY=-(-len(r.NAMES)//r.GX)
# (start,end,src_from,src_to,pin where the photo portal opens,pin the last photo falls back into)
MAPS=[(4,6,3.9,6.6,(.60,.40),None),(8,10,8.6,13.2,(.33,.51),(.60,.40)),(11.5,13.5,15.1,18.6,(.47,.56),(.8,.62)),(14.5,15.5,21.2,24,(.765,.585),(.2,.51)),
(16.5,18.5,25.8,29.9,(.65,.55),(.63,.42)),(20,21,32.2,34.8,(.46,.36),(.23,.775)),(22,24,36.6,40.3,(.6,.505),(.62,.465)),(26,27,41.0,42.4,(.56,.615),(.53,.34)),(29,30,42.6,43.3,(.55,.375),(.56,.615))]
PH=[(6,8,None),(10,11.5,[('labuan',(.78,.17),1),('pink',(.4,.17),1),('k_trail',0,1)]),(13.5,14.5,[('jetski',0,2)]),(15.5,16.5,[('sea',(.55,.2),1),('beach',0,1)]),
(18.5,20,[('k_city',(.5,.15),1),('k_hk',(.5,.16),1),('k_macau',0,1)]),(21,22,[('jetty',0,2)]),(24,26,[('decker',(.3,.17),1),('k_autumn',(.5,.15),1),('church',0,2)]),
(27,29,[('hug',(.5,.18),1),('castle',(.36,.19),1),('wave',(.76,.2),1),('smile',0,1)]),(30,32,[('palace',(.5,.17),1),('street',(.32,.22),1),('road',(.45,.17),1),('walk',0,1)])]
FIRST={a:(p[0][0] if p else None) for a,b,p in PH}; LAST={b:(p[-1][0] if p else None) for a,b,p in PH}
TAG=[(10,11.5,'KOMODO'),(13.5,14.5,'LAKE TOBA'),(18.5,19,'SHENZHEN'),(19,19.5,'HONG KONG'),(19.5,20,'MACAU'),(24,26,'LONDON'),(27,29,'GRANADA'),(30,32,'MADRID')]
BURST=['s_09','s_25','s_04','s_30','s_22','s_34']
def mapf(ts): return cv2.imread(f'work2/map/{int(np.clip(round(ts*30)+1,1,1694)):05d}.jpg')
def zoom(i,p,z):
    M=np.float32([[z,0,p[0]*W*(1-z)],[0,z,p[1]*H*(1-z)]]);return cv2.warpAffine(i,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
def put(o,i,c,s,deg,b=14,sh=.5):
    """paste framed photo i, scaled s, centred on c (px)"""
    if s<.004:return o
    h,w=i.shape[:2];i=i.copy();cv2.rectangle(i,(0,0),(w-1,h-1),(255,255,255),b*2)
    if s<.5:i=cv2.resize(i,None,fx=max(s,.02),fy=max(s,.02),interpolation=cv2.INTER_AREA);s=1.*s/max(s,.02)
    h,w=i.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),deg,s);M[:,2]+=np.array(c)-(w/2,h/2)
    a=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H))
    d=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//8,H//8)),(0,0),4),(W,H))[...,None]/255*sh
    a=a[...,None]/255.
    return (o*(1-d))*(1-a)+cv2.warpAffine(i,M,(W,H),borderMode=cv2.BORDER_REPLICATE)*a
def ring(o,p,q,z=1):
    if 0<q<1:
        l=np.zeros((H,W),np.uint8);cv2.circle(l,(int(p[0]*W),int(p[1]*H)),int(20+190*q),255,7,cv2.LINE_AA);k=(l/255.*(1-q))[...,None];o=o*(1-k)+np.array([72,178,255.])*k
    return o
def scMap(t,m):
    a,b,s0,s1,pin,back=m;u=(t-a)/(b-a);D=.45 if b-a>1.5 else .34
    # ease the ramp: map races, then settles on arrival
    v=1-(1-min(u/(1-D/(b-a)*.8),1))**1.6;o=np.float32(mapf(s0+(s1-s0)*v))
    w=np.clip((t-(b-D))/D,0,1)
    o=ring(o,pin,(t-(b-D-.3))/.4)
    if w>0:
        o=np.float32(zoom(np.clip(o,0,255).astype(np.uint8),pin,np.exp(np.log(8)*w**2.2)))
        f=FIRST[b]
        if f:
            s=w**2.4;c=(pin[0]*W+(W/2-pin[0]*W)*w**2,pin[1]*H+(H/2-pin[1]*H)*w**2);o=put(o,r.P(f),c,s,(1-w)*200)
    q=(t-a)/.4
    if back and q<1 and LAST.get(a):
        k=1-(1-q)**2.5;o=put(o,r.P(LAST[a]),(W/2+(back[0]-.5)*W*k,H/2+(back[1]-.5)*H*k),(1-k),-140*k)
    return o
def scPh(t,p):
    a,b,l=p
    if l is None: # home: selfies spill out of the pin
        pin=(.60,.40);o=np.float32(zoom(mapf(6.6),pin,8*np.exp(-ease((t-a)/.5)*np.log(8/1.5))))*(.42+.58*max(0,1-(t-a)*4))
        for k,n in enumerate(BURST):
            q=(t-a-k*.25)/.34
            if q<=0:continue
            q=min(q,1);e=1-(1-q)**3;g=(k%2*.44+.28)*W,((k//2)*.275+.21)*H
            i=r.cover(r.raw(n),450,500);o=put(o,i,(pin[0]*W+(g[0]-pin[0]*W)*e,pin[1]*H+(g[1]-pin[1]*H)*e),e*(1.02+.03*np.sin(t*5+k)),(1-e)*160+[-7,6,5,-6,-4,8,7,-5][k],10)
        # everything rushes the camera on the way out
        x=np.clip((t-(b-.25))/.25,0,1)
        return np.float32(zoom(np.clip(o,0,255).astype(np.uint8),(.5,.5),1+x**2*1.2))*(1-.6*x)
    return portals((t-a)*2,l)
TH=[22,-24,18,-20]
def shot(l,x):
    k=0
    while k<len(l)-1 and x>=l[k][2]:x-=l[k][2];k+=1
    n,p,d=l[k];u=min(x/d,.9999);C=np.eye(3)
    if p==0: return cv2.warpAffine(r.FR(n),cv2.getRotationMatrix2D((W/2,H/2),0,1.0+.07*u),(W,H),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    s,th=.27,np.radians(TH[k%4]);M=r.sim(p,s,th);e=.05*u+.95*u**3.6
    fp=np.linalg.solve(np.eye(2)-M[:2,:2],M[:2,2]);z,q=s**-e,-th*e;c,j=np.cos(q)*z,np.sin(q)*z
    C[:2,:2]=[[c,-j],[j,c]];C[:2,2]=fp-C[:2,:2]@fp
    o=cv2.warpAffine(r.FR(n),C[:2],(W,H),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    g=np.clip(u/.3,0,1);g=1+2.2*(g-1)**3+1.2*(g-1)**2
    Mk=C@r.sim(p,s*g,th+(1-g)*2);sc=np.hypot(Mk[0,0],Mk[1,0]);ctr=(Mk@[W/2,H/2,1])[:2]
    return put(o,r.P(l[k+1][0]),ctr,sc,-np.degrees(np.arctan2(Mk[1,0],Mk[0,0])),12)
def portals(x,l):
    n=6 if (x%1)>.55 and x<sum(i[2] for i in l[:-1]) else 1
    return sum(shot(l,x+j*.034/n) for j in range(n))/n
def scStats(t):
    u=t-38;o=np.float32(mapf(45.0+min(u,2.6)*1.6+max(0,u-2.6)*.3))
    z=1+1.5*max(0,1-u/.3)**3;return np.float32(zoom(o.astype(np.uint8),(.5,.4),z)) if z>1.001 else o
def scene(t):
    if t<4:return r.scA(t)
    for m in MAPS:
        if m[0]<=t<m[1]:return scMap(t,m)
    for p in PH:
        if p[0]<=t<p[1]:return scPh(t,p)
    return r.scC(t-18) if t<34 else r.scE(t-14) if t<38 else scStats(t) if t<42 else r.scG(t-14)
def pill(o,s,u,out):
    if u<0:return o
    from PIL import Image,ImageDraw,ImageFont
    f=ImageFont.truetype(r.FONT[0],58);L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L);w=d.textlength(s,font=f)+130;y=1490+60*max(0,1-u/.12)**2
    d.rounded_rectangle((W/2-w/2,y-52,W/2+w/2,y+52),52,fill=(7,11,28,235));x=W/2-w/2+54;d.ellipse((x-15,y-15,x+15,y+15),fill=(255,178,72,255));d.text((x+34,y),s,font=f,fill=(255,255,255,255),anchor='lm')
    a=np.asarray(L).astype(np.float32);k=a[...,3:]/255*min(1,u/.08)*out;return o*(1-k)+a[...,2::-1]*k
HOOK=[(0,.95,'20,956\nPHOTOS',150,(255,)*3),(1,1.95,'44,849\nKM',190,(255,)*3),(2,3.9,'ONE\nYEAR',200,r.YEL)]
LAND=[p[0] for p in PH]+[k for p in PH if p[2] for k in p[0]+np.cumsum([i[2]*.5 for i in p[2][:-1]])]
def frame(i,post=True):
    t=i/FPS;o=np.float32(scene(t));ismap=any(m[0]<=t<m[1] for m in MAPS) or 38<=t<42
    ca=sum(14*np.exp(-(t-x)*10) for x in LAND if 0<=t-x<.5)+sum(24*np.exp(-(t-x)*9) for x in(2,24,32,34,42) if 0<=t-x<.6)
    if ca>1 and not ismap:
        for ch,s in((2,1+ca/540),(0,1-ca/900)):o[...,ch]=cv2.warpAffine(o[...,ch],cv2.getRotationMatrix2D((W/2,H/2),0,s),(W,H),borderMode=cv2.BORDER_REFLECT)
    n=np.clip(o/255,0,1)
    if ismap:o=np.clip(n*1.12,0,1)*255
    else:
        g=n@np.float32([.114,.587,.299]);n=np.clip(g[...,None]+(n-g[...,None])*1.14,0,1);n=n+.35*(n*n*(3-2*n)-n);o=n*255*r.VIG
    for a,b,s,z,c in HOOK:
        if a<=t<b:o=r.text(o,s,1400,z,t-a+(.2 if a==0 else 0),min(1,(b-t)/.1),c)
    for a,b,s in TAG:
        if a<=t<b:o=pill(o,s,t-a,min(1,(b-t)/.08))
    if 34.05<=t<37.9:
        k=ease((t-34.1)/3.0);o=r.text(o,f'{int(20956*k):,}',430,200,t-34.05,1,r.YEL);o=r.text(o,'MEMORIES',590,96,t-34.05,1)
    if 43<=t<45:o=r.text(o,'KEEP LOOKING…',430,112,t-43,min(1,(45-t)/.2))
    if 46.4<=t<48.4:o=r.text(o,'EVERY MOMENT\nMADE ME',430,118,t-46.4,min(1,(48.4-t)/.1),r.YEL)
    fl=sum(.45*np.exp(-(t-x)*13) for x in(4,24,42) if 0<=t-x<.4)
    return np.clip(o*(1-fl)+255*fl,0,255).astype(np.uint8)
if __name__=='__main__':
    r.frame=frame;s=r.mosaic_setup
    if sys.argv[1]=='stills':
        if max(map(float,sys.argv[3:]))>=42:s()
        r.mosaic_setup=lambda:0
    elif int(sys.argv[2])>42*FPS:s();r.mosaic_setup=lambda:0
    else:r.mosaic_setup=lambda:0
    r.main()
