"""Journey map x photo recap. usage as render.py: START END OUT | stills OUT.jpg t..."""
import sys,render as r,numpy as np,cv2
from render import W,H,FPS,ease,np,cv2
# everyone stays except the older couples; no close-up at the end
r.NAMES[:]=[n for n in r.NAMES if n not in('park','parents','church','hug','selfie')]+['labuan','pink','macau','hk','jetty','decker']
r.HERO=('sea',(.5,.19));r.TARGET='avenue';r.OPEN='castle';r.HOLD=2;r.PLAZA=(58.55,59.9)
r.SCENIC=['pink','avenue','walk','sea','rose','decker','stairs','autumn','palace','food']
r.FRAME0=r.P('sea')
r.GY=-(-len(r.NAMES)//r.GX)
# (start,end,src_from,src_to,pin where the photo portal opens,pin the last photo falls back into)
MAPS=[(4,6,3.9,6.6,(.60,.40),(.45,.45)),(8,10,8.6,13.2,(.33,.51),(.60,.40)),(11.5,13.5,15.1,18.6,(.47,.56),(.8,.62)),(14.5,15.5,21.2,24,(.765,.585),(.2,.51)),
(16.5,18.5,25.8,29.9,(.65,.55),(.63,.42)),(20,21,32.2,34.8,(.46,.36),(.23,.775)),(22,24,36.6,40.3,(.6,.505),(.62,.465)),(26,27,41.0,42.4,(.56,.615),(.53,.34)),(29,30,42.6,43.3,(.55,.375),(.56,.615))]
PH=[(6,8,None),(10,11.5,[('labuan',(.78,.17),1),('pink',(.4,.17),1),('k_trail',0,1)]),(13.5,14.5,[('jetski',0,2)]),(15.5,16.5,[('sea',(.55,.2),1),('beach',0,1)]),
(18.5,20,[('k_city',(.5,.15),1),('k_hk',(.5,.16),1),('k_macau',0,1)]),(21,22,[('jetty',0,2)]),(24,26,[('decker',(.3,.17),2),('k_autumn',0,2)]),
(27,29,[('castle',(.36,.19),2),('wave',(.76,.2),1),('smile',0,1)]),(30,32,[('palace',(.5,.17),1),('street',(.32,.22),1),('road',(.45,.17),1),('walk',0,1)])]
FIRST={a:(p[0][0] if p else None) for a,b,p in PH}; LAST={b:(p[-1][0] if p else None) for a,b,p in PH};LAST[4]='palace'
TAG=[(10,11.5,'KOMODO'),(13.5,14.5,'LAKE TOBA'),(18.5,19,'SHENZHEN'),(19,19.5,'HONG KONG'),(19.5,20,'MACAU'),(24,26,'LONDON'),(27,29,'GRANADA'),(30,32,'MADRID')]
BURST=['s_09','s_25','s_04','s_20','s_22','s_34']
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
# ---------- opening: slow, filmic ----------
def push(i,z,cx=.5,cy=.5): return cv2.warpAffine(i,np.float32([[z,0,cx*W*(1-z)],[0,z,cy*H*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC).astype(np.float32)
def scOpen(t):
    a=push(r.P('sea'),1+.05*t,.6,.62)
    if t>1.15:
        c=r.clip('walk');x=np.clip((t-1.15)*21,0,len(c)-1.01);k=int(x)
        b=push(cv2.addWeighted(c[k],1-(x-k),c[k+1],x-k,0),1.0+.05*(t-1.15),.5,.6);q=ease((t-1.15)/.55);a=a*(1-q)+b*q
    if t>2.45: q=ease((t-2.45)/.55);a=a*(1-q)+push(r.P('palace'),1.09-.058*(t-2.45),.5,.6)*q
    return a
def film(o,t):
    """faded blacks, warm highlights, bloom, drifting light leak, fine grain"""
    n=np.clip(o/255,0,1);b=cv2.resize(cv2.GaussianBlur(cv2.resize(n,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),7),(W,H))
    n=1-(1-n)*(1-.22*b*b);g=(n@np.float32([.114,.587,.299]))[...,None];n=g+(n-g)*.86
    n=.055+n*.92;n=n*np.float32([.93,.985,1.035])+(1-g)*np.float32([.022,.012,0])
    leak=np.exp(-(((r.X-W*(1.15-.32*t))/520)**2+((r.Y-H*.18)/900)**2))*(.16+.26*max(np.exp(-((t-1.42)/.28)**2),np.exp(-((t-2.72)/.28)**2)))
    n=1-(1-n)*(1-leak[...,None]*np.float32([.25,.58,1.]))
    gr=np.random.default_rng(int(t*30)).normal(0,.016,(H//2,W//2)).astype(np.float32);n+=cv2.resize(gr,(W,H))[...,None]
    return np.clip(n,0,1)*255*(1-(1-r.VIG)*.7)
def lyric(o,t):
    from PIL import Image,ImageDraw,ImageFont
    for a,b,big,small in((.12,1.3,'one year','T W E N T Y   T W E N T Y - S I X'),(1.5,2.6,'20,956 photos','E V E R Y   O N E   A   M E M O R Y'),(2.8,3.95,'44,849 km','E V E R Y   S T E P   A   S T O R Y')):
        if not a<=t<b:continue
        k=ease((t-a)/.35)*(1-ease((t-b+.25)/.25));L=Image.new('L',(W,H),0);d=ImageDraw.Draw(L);y=(430 if t<2.7 else 300)-18*(1-ease((t-a)/.6))
        d.text((W/2,y),big,font=ImageFont.truetype('work/serif.ttf',196 if len(big)<10 else 168),fill=255,anchor='mm')
        d.text((W/2,y+142),small,font=ImageFont.truetype('work/sans.ttf',35),fill=255,anchor='mm')
        m=np.asarray(L).astype(np.float32)/255;sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),7),(W,H))
        o=o*(1-.72*k*np.clip(sh*2.4,0,1)[...,None]);o=o*(1-k*m[...,None])+np.float32([236,248,255])*k*m[...,None]
    return o
def scene(t):
    if t<4:return scOpen(t)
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
# ---------- finale: 2026 burns, 2027 lights up ----------
T0=52-77/30                                    # clip frame 77 (ignition) lands on the 52 s downbeat
def clipf(t): return cv2.imread(f'work2/clip/{int(np.clip(round((t-T0)*30),0,299)):04d}.jpg').astype(np.float32)
def noise(w,h,seed):
    g=np.random.default_rng(seed);n=np.zeros((h,w),np.float32)
    for c,a in((4,1.),(9,.6),(22,.35),(55,.2),(130,.1)):n+=a*cv2.resize(g.random((max(2,c*h//w),c)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    n-=n.min();return n/n.max()
CARDS=['sea','avenue','palace','beach','pink','autumn','decker','labuan','walk','castle','macau','smile','rose','wave','jetski','city','hk','trail','food','jetty','stairs','wall','street','sea','avenue','palace','autumn','pink']
_g=np.random.default_rng(11);ANG=(np.linspace(-.18,1.18,len(CARDS))+_g.uniform(-.02,.02,len(CARDS)))*np.pi;_g.shuffle(ANG)  # fan above the horizon
SPD=_g.uniform(.75,1.35,len(CARDS));ROT=_g.uniform(-1,1,len(CARDS));DEL=_g.uniform(0,.38,len(CARDS));_cd={}
def card(k):
    if k not in _cd:
        i=r.cover(r.raw(CARDS[k]),300,430);i=cv2.copyMakeBorder(i,11,11,11,11,cv2.BORDER_CONSTANT,value=(255,255,255));_cd[k]=(i.astype(np.float32),noise(322,452,100+k))
    return _cd[k]
def cards(o,t):
    for k in np.argsort(-DEL):
        v=t-52.12-DEL[k]
        if v<=0 or v>2.6:continue
        # blast out, hang in slow motion, then drift and burn up
        p=1-np.exp(-v*3.4);rad=250+SPD[k]*(430*p+120*v);s=(.16+.52*p+.10*v)*(.8+.35*SPD[k]);x=W/2+np.cos(ANG[k])*rad*.92;y=800-np.sin(ANG[k])*rad*1.12+55*v*v
        i,n=card(k);out=max(0,v-.9);s*=1+.55*out*out;x=W/2+(x-W/2)*(1+.75*out*out);y=800+(y-800)*(1+.75*out*out)
        a=np.full(n.shape,1-ease((v-1.7)/.7),np.float32)
        lit=.92+.45*np.exp(-v*4);im=i*np.float32([.80,.93,1.06])*lit
        h,w=n.shape;tilt=np.cos(ROT[k]*3+v*ROT[k]*2.6);th=ROT[k]*.9+v*ROT[k]*.8;c,j=np.cos(th),np.sin(th);sx=s*(.35+.65*abs(tilt))
        M=np.float32([[c*sx,-j*s,x-(c*sx*w/2-j*s*h/2)],[j*sx,c*s,y-(j*sx*w/2+c*s*h/2)]]);wp=lambda z:cv2.warpAffine(z,M,(W,H),flags=cv2.INTER_LINEAR)
        A=wp(a*min(1,v/.06))[...,None];o=o*(1-A)+wp(im*a[...,None])*min(1,v/.06)
    return o
_e=np.random.default_rng(21);EM=np.stack([_e.uniform(0,W,260),_e.uniform(0,H*1.2,260),_e.uniform(60,330,260),_e.uniform(0,6.28,260),_e.uniform(1.2,4.6,260)],1)
def embers(o,t,g):
    if g<=0:return o
    l=np.zeros((H,W),np.float32)
    for x,y,v,p,z in EM:
        yy=(y-v*(t-49))%(H*1.2);xx=(x+38*np.sin(t*1.7+p))%W;f=.55+.45*np.sin(t*9+p*5)
        cv2.circle(l,(int(xx*8),int(yy*8)),int(z*8),float(f),-1,cv2.LINE_AA,3)
    b=cv2.GaussianBlur(l,(0,0),7)*2.2;return o+(np.stack([l*70,l*170,l*255],-1)+np.stack([b*10,b*80,b*220],-1))*g
def finale(t):
    c=clipf(t);x=t-52
    if x>=0:  # impact: punch-in and shake, settling
        z=1+.10*np.exp(-x*3.2)+.012*min(x,5.5);k=20*np.exp(-x*3.6)
        M=np.float32([[z,0,W/2*(1-z)+k*np.sin(x*71)],[0,z,820*(1-z)+k*np.cos(x*83)]]);c=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
        if x<.5:  # radial heat streaks
            q=np.exp(-x*7);bl=sum(cv2.warpAffine(c,cv2.getRotationMatrix2D((W/2,800),0,1+.035*n),(W,H)) for n in range(1,6))/5;c=c*(1-.6*q)+bl*.6*q
    o=c
    if t<50.75:
        p=cv2.warpAffine(r.P(r.TARGET),cv2.getRotationMatrix2D((W/2,H*.55),0,1+.05*(t-46.75)/3),(W,H)).astype(np.float32)
        n=np.clip(p/255,0,1);g=n@np.float32([.114,.587,.299]);n=np.clip(g[...,None]+(n-g[...,None])*1.14,0,1);n=n+.35*(n*n*(3-2*n)-n);p=n*255*r.VIG
        q=np.clip((t-49.35)/1.3,0,1);d=np.hypot((r.X-W*.47)/W,(r.Y-H*.56)/H*1.2);v=np.clip((1.25-1.5*q-d)/.3,0,1)[...,None];v=v*v*(3-2*v)
        o=p*v*(1-.35*q)*(1+q*np.float32([-.35,-.08,.10]))+c*ease((q-.45)/.55)
    if 0<x<3.2:o=cards(o,t)
    o=embers(o,t,.55*ease((t-49.6)/.8) if t<52 else (1.*np.exp(-x*.35)+.25)*(1-ease((t-56.9)/.6)))
    if x>=0:o=o+np.float32([60,150,235])*.55*np.exp(-x*9)
    o=np.clip(o,0,255)
    if t>57.2:  # golden light blooms out of 2027 and opens onto the two of you
        q=ease((t-57.2)/.85);z=1.09-.045*ease((t-57.2)/2.8)
        w=cv2.warpAffine(r.P(r.TARGET),cv2.getRotationMatrix2D((W/2,H*.55),0,z),(W,H)).astype(np.float32)*r.VIG
        d=np.hypot((r.X-W/2)/W,(r.Y-800)/H*1.3);a=ease((q*1.75-d)/.45)[...,None];g=4*q*(1-q)
        o=np.clip(o,0,255)*(1-a)+w*a+np.float32([70,165,240])*.75*g*np.exp(-((d-q*1.5)/.35)**2)[...,None]
        o=embers(o,t,.45*ease((t-57.6)/.5))
    if t>57.9:
        from PIL import Image,ImageDraw,ImageFont
        k=ease((t-57.9)/.5);L=Image.new('L',(W,H),0);d=ImageDraw.Draw(L)
        d.text((W/2,330),'hello, 2027',font=ImageFont.truetype('work/serif.ttf',186),fill=255,anchor='mm');d.text((W/2,470),'N E X T   C H A P T E R ,   T O G E T H E R',font=ImageFont.truetype('work/sans.ttf',40),fill=255,anchor='mm')
        m=np.asarray(L).astype(np.float32)/255;sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4)),(0,0),9),(W,H));o=np.clip(o,0,255)*(1-.62*k*np.exp(-((r.Y-400)/190)**2)[...,None])*(1-.6*k*np.clip(sh*2.6,0,1)[...,None]);o=o*(1-k*m[...,None])+np.float32([235,248,255])*k*m[...,None]
    return np.clip(o,0,255).astype(np.uint8)
LAND=[p[0] for p in PH]+[k for p in PH if p[2] for k in p[0]+np.cumsum([i[2]*.5 for i in p[2][:-1]])]
def frame(i,post=True):
    t=i/FPS
    if t>=49.3:return finale(t)
    o=np.float32(scene(t))
    if t<4:return np.clip(lyric(film(o,t),t),0,255).astype(np.uint8)
    ismap=any(m[0]<=t<m[1] for m in MAPS) or 38<=t<42
    ca=sum(14*np.exp(-(t-x)*10) for x in LAND if 0<=t-x<.5)+sum(24*np.exp(-(t-x)*9) for x in(24,32,34,42) if 0<=t-x<.6)
    if ca>1 and not ismap:
        for ch,s in((2,1+ca/540),(0,1-ca/900)):o[...,ch]=cv2.warpAffine(o[...,ch],cv2.getRotationMatrix2D((W/2,H/2),0,s),(W,H),borderMode=cv2.BORDER_REFLECT)
    n=np.clip(o/255,0,1)
    if ismap:o=np.clip(n*1.12,0,1)*255
    else:
        g=n@np.float32([.114,.587,.299]);n=np.clip(g[...,None]+(n-g[...,None])*1.14,0,1);n=n+.35*(n*n*(3-2*n)-n);o=n*255*r.VIG
    for a,b,s in TAG:
        if a<=t<b:o=pill(o,s,t-a,min(1,(b-t)/.08))
    if 34.05<=t<37.9:
        k=ease((t-34.1)/3.0);o=r.text(o,f'{int(20956*k):,}',430,200,t-34.05,1,r.YEL);o=r.text(o,'MEMORIES',590,96,t-34.05,1)
    if 43<=t<45:o=r.text(o,'KEEP LOOKING…',430,112,t-43,min(1,(45-t)/.2))
    if 47.2<=t<49.35:o=r.text(o,'OUR 2026',330,170,t-47.2,min(1,(49.35-t)/.2),r.YEL)
    fl=sum(.45*np.exp(-(t-x)*13) for x in(24,42) if 0<=t-x<.4)
    o=o*(1-fl)+255*fl
    return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    r.frame=frame;s=r.mosaic_setup
    if sys.argv[1]=='stills':
        if max(map(float,sys.argv[3:]))>=42:s()
        r.mosaic_setup=lambda:0
    elif int(sys.argv[2])>42*FPS:s();r.mosaic_setup=lambda:0
    else:r.mosaic_setup=lambda:0
    r.main()
