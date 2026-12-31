"""usage: render.py START END OUT.mp4   |  render.py stills OUT.jpg t1 t2 ...   (run where in/ and work/ live)"""
import cv2,numpy as np,glob,sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS,DUR=1080,1920,30,36
rng=np.random.default_rng(26)
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
CX,CY=X-W/2+.5,Y-H/2+.5
R=np.hypot(CX,CY);TH=np.arctan2(CY,CX)
VIG=(1-.32*np.clip(R/1100,0,1)**2.5)[...,None].astype(np.float32)
def cover(i,w=W,h=H):
    ih,iw=i.shape[:2];s=max(w/iw,h/ih);cw,ch=w/s,h/s;x,y=int((iw-cw)/2),int((ih-ch)/2)
    i=i[y:y+int(round(ch)),x:x+int(round(cw))]
    return cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LANCZOS4)
def sharp(i): return cv2.addWeighted(i,1.45,cv2.GaussianBlur(i,(0,0),2.2),-.45,0)
def raw(n):
    i=cv2.imread((glob.glob(f'work/tiles/[fc]_{n}.png')+glob.glob(f'work/tiles/{n}.png'))[0])
    if n=='beach': i=i[150:1120,25:695]
    if n=='hug': i=i[70:1197,28:662]
    if n=='selfie': i=i[30:1100,50:652]
    if n in('garden','mirror'): i=i[0:1050,60:650]
    return i
_c={}
def P(n):
    if n not in _c:_c[n]=sharp(cover(raw(n)))
    return _c[n]
_cl={}
def clip(n):
    a,b=dict(street=(61.6,63.45),walk=(63.6,64.95),wave=(48.0,49.35),plaza=PLAZA)[n]
    if n not in _cl:
        if n=='street': # 4x motion-interpolated so the time-warp stays smooth
            if not os.path.exists('work/street.mp4'):
                subprocess.check_call(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(b-a),'-i','in/src.bin','-an','-vf','minterpolate=fps=120:mi_mode=mci:mc_mode=aobmc:vsbmc=1','-crf','10','work/street.mp4'])
            v=cv2.VideoCapture('work/street.mp4');fs=[]
            while (q:=v.read())[0]:fs.append(cover(q[1]))
            _cl[n]=np.stack(fs);return _cl[n]
        c=cv2.VideoCapture('in/src.bin');c.set(cv2.CAP_PROP_POS_FRAMES,round(a*30))
        _cl[n]=np.stack([cover(c.read()[1]) for _ in range(int((b-a)*30))])
    return _cl[n]
def rm(i,x,y,b=cv2.BORDER_REFLECT_101,m=cv2.INTER_LINEAR): return cv2.remap(i,x.astype(np.float32),y.astype(np.float32),m,borderMode=b)
def ease(u): u=np.clip(u,0,1);return u*u*(3-2*u)
def framed(i,b=16):
    i=i.copy();cv2.rectangle(i,(0,0),(W-1,H-1),(255,255,255),b*2);return i
# ---------- A: droste ----------
HERO=('castle',(.36,.2));TARGET='selfie';OPEN='selfie';SCENIC=None;HOLD=0;PLAZA=(58.55,59.9)
def droste(name,p,S,phase,twist,rot=0):
    src=framed(P(name),14);blur=cv2.GaussianBlur(src,(0,0),1.8)
    px,py=p[0]*W,p[1]*H
    # view centre slides from photo framing to the vortex centre when twisted
    ox,oy=(W/2,H*.5) if twist else (px,py)
    zx,zy=X-ox,Y-oy
    L=np.log(np.hypot(zx,zy)+1e-3);A=np.arctan2(zy,zx)+rot
    if twist:
        k=np.log(S)/(2*np.pi); L,A=L+k*A,A-k*L
    L=L-phase*np.log(S)
    x,y=np.exp(L)*np.cos(A),np.exp(L)*np.sin(A)
    # n such that point/S^n lies in outer rect but not inner
    q=np.maximum(np.maximum(x/(W-px),-x/px),np.maximum(y/(H-py),-y/py))
    n=np.ceil(np.log(np.maximum(q,1e-9))/np.log(S)); f=S**(-n)
    x,y=x*f+px,y*f+py
    a=rm(src,x,y,cv2.BORDER_REPLICATE);b=rm(blur,x,y,cv2.BORDER_REPLICATE)
    return np.where((np.hypot(zx,zy)<W*.17)[...,None],b,a)
def scA(t):
    if t<2: # one smooth dive per beat-pair, eased
        u=t; ph=np.floor(u)+ (lambda v:.15*v+.85*v**3)(u%1)
        return droste(*HERO,3.4,ph,False)
    u=t-2
    return droste(*HERO,3.4,u*.6+u*u*.35,True,rot=u*.5)
# ---------- B: portal zoom ----------
SEQ=[('beach',(.35,.17)),('sea',(.55,.2)),('hug',(.5,.18)),('street',(.32,.22)),('church',(.5,.2)),('castle',(.36,.19)),('avenue',(.62,.18)),('jetski',(.5,.15)),
('palace',(.5,.17)),('bus',(.5,.18)),('wave',(.76,.2)),('road',(.45,.17)),('parents',(.62,.15)),('smile',(.22,.2)),('wall',(.3,.18)),('table',(.3,.22)),('selfie',(.5,.17))]
def sim(p,s,th): # child px -> parent px
    c,n=np.cos(th)*s,np.sin(th)*s
    return np.array([[c,-n,p[0]*W-(c*W/2-n*H/2)],[n,c,p[1]*H-(n*W/2+c*H/2)],[0,0,1.]])
_f={}
def FR(n):
    if n not in _f:_f[n]=framed(P(n),12)
    return _f[n]
def portal(tb):
    k=min(int(tb),15);u=tb-k
    s,th=.27,np.radians([22,-28,16,-20][k%4])
    M=sim(SEQ[k][1],s,th)
    e=.05*u+.95*u**3.6
    # similarity log-interpolation about its fixed point
    A=M[:2,:2];fp=np.linalg.solve(np.eye(2)-A,M[:2,2])
    z,r=s**-e,-th*e
    C=np.eye(3);c,n=np.cos(r)*z,np.sin(r)*z
    C[:2,:2]=[[c,-n],[n,c]];C[:2,2]=fp-C[:2,:2]@fp
    out=cv2.warpAffine(P(SEQ[k][0]) if k==0 else FR(SEQ[k][0]),C[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    g=np.clip(u/.3,0,1);g=1+2.2*(g-1)**3+1.2*(g-1)**2 if g<1 else 1
    if g>.02:
        Mk=C@sim(SEQ[k][1],s*g,th+(1-g)*2)
        src=FR(SEQ[k+1][0]);sc=np.hypot(Mk[0,0],Mk[1,0])
        if sc<.6: # half-res mip
            src=cv2.resize(src,(W//2,H//2),interpolation=cv2.INTER_AREA);D=np.diag([2,2,1.]);Mk2=Mk@D;w,h=W//2,H//2
        else: Mk2,w,h=Mk,W,H
        x,y=[np.int32(v) for v in (Mk@np.array([[0,W,W,0],[0,0,H,H],[1,1,1,1]]))[:2]]
        m=np.zeros((H,W),np.uint8);cv2.fillConvexPoly(m,np.stack([x,y],1),255,cv2.LINE_AA)
        im=cv2.warpAffine(src,Mk2[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//8,H//8)),(0,0),5),(W,H))[...,None]/255.
        a=m[...,None]/255.
        out=(out*(1-.55*sh))*(1-a)+im*a
    return np.float32(out)
def scB(t):
    tb=(t-4)*2;u=tb%1;n=8 if u>.55 else 1
    return sum(portal(min(tb+j*.034/n,int(tb)+.9999)) for j in range(n))/n
# ---------- C: planet, folding city ----------
def scC(t):
    u=(t-12)/2
    if u<1:
        c=clip('walk');i=c[min(int(u*len(c)),len(c)-1)]
        rot=u*2.2+.6*(1-u)**3*6; sc=170*np.exp(1.1*(1-ease(u*1.6))*1.0+ (max(0,u-.8)*9)**1.5)
        v=2*np.arctan(R/sc/1.5)/np.pi
        tr=((TH+rot)/(2*np.pi))%1; x=np.abs(2*tr-1)
        return rm(i,(.04+x*.92)*W,(1-.99*np.clip(v*1.02,0,1))*H*.97)
    u-=1;c=clip('plaza');i=c[min(int(u*len(c)),len(c)-1)]
    ang=ease(u*1.05)*np.pi; z=1.12-.15*ease(u)
    cs,sn=np.cos(ang)*z,np.sin(ang)*z
    x,y=CX*cs-CY*sn,CX*sn+CY*cs
    drop=(1-ease(u*2.2))*1100; side=(1-ease(u*2-.75))*1100
    def city(xx,yy,off): return rm(i,np.abs((xx*.8+W/2)%(2*W)-W)*-1+W,yy+H*.44+off,cv2.BORDER_CONSTANT)
    o=np.maximum(city(x,y,0),city(-x,-y,-drop))
    if side<1090:o=np.maximum(np.maximum(o,city(y,-x+420,-side)),city(-y,x+420,-side))
    return np.clip(o.astype(np.float32)*1.35,0,255)
# ---------- D: time ----------
def slit(c,T):
    T=np.clip(T,0,len(c)-1.001);k=T.astype(int);f=(T-k)[...,None].astype(np.float32)
    yy,xx=np.mgrid[0:H,0:W]
    return c[k,yy,xx]*(1-f)+c[k+1,yy,xx]*f
def scD(t):
    u=(t-16)/2
    if u<1:
        c=clip('street');b=u*len(c)*.75+20
        amp=.2*len(c)*np.sin(np.pi*u)
        o=slit(c,b+amp*np.sin(Y/H*9-u*7))
        return o
    u-=1;c=clip('wave');rw=95
    ring=np.floor(R/rw);e=1-ease(u*1.25)
    a=e*(ring+1)*.55*np.where(ring%2,1,-1)
    zx,zy=np.cos(a),np.sin(a);sc=1/(1+.12*e*ring%.5)
    i=c[min(int(u*len(c)),len(c)-1)]
    o=rm(i,(CX*zx-CY*zy)*sc+W/2,(CX*zy+CY*zx)*sc+H/2).astype(np.float32)
    edge=np.clip(1-np.abs((R%rw)-2)/3,0,1)*min(1,e*4)
    return o*(1-.8*edge[...,None])+255*.8*edge[...,None]
# ---------- tiles ----------
S_KEEP=[0,2,4,6,9,11,13,17,20,22,25,27,30,32,34,36,38,40]
NAMES=['castle','beach','sea','hug','street','church','avenue','jetski','palace','bus','wave','road','parents','smile','wall','table','walk','selfie','plaza','cafe','garden','mirror','autumn','city','trail','park','stairs','rose','food']+[f's_{k:02d}' for k in S_KEEP]
GX=7;GY=-(-len(NAMES)//GX);AT={}
def atlas(tw):
    if tw not in AT:
        th=tw*16//9;a=np.zeros((GY*th,GX*tw,3),np.uint8)
        for k,n in enumerate(NAMES):
            i=FRAME0 if n==HERO[0] else P(n);r,c=divmod(k,GX);a[r*th:r*th+th,c*tw:c*tw+tw]=cv2.resize(i,(tw,th),interpolation=cv2.INTER_AREA)
        AT[tw]=a
    return AT[tw]
def tex(idx,u,v,tw):
    a=atlas(tw);th=tw*16//9
    return rm(a,idx%GX*tw+np.clip(u*tw-.5,0,tw-1),idx//GX*th+np.clip(v*th-.5,0,th-1))
# ---------- E: photo tunnel ----------
def scE(t):
    u=(t-20)/4
    z0=u*10+u**3*42; roll=.5*np.sin(u*5)+u*u*3.2
    c,s=np.cos(roll),np.sin(roll);x,y=(CX*c-CY*s)/W*2,(CX*s+CY*c)/W*2
    x=x+.28*np.sin(u*9);y=y+.28*np.cos(u*7)
    m=np.maximum(np.abs(x),np.abs(y))+1e-4;d=1.05/m
    side=np.where(np.abs(x)>np.abs(y),np.where(x>0,0,1),np.where(y>0,2,3))
    lat=np.where(side<2,y,x)/m; z=d*1.7+z0
    uu=(lat+1)*1.0 ; vv=z/ (16/9*.62)
    ci,ri=np.floor(uu),np.floor(vv);fu,fv=uu-ci,vv-ri
    # deterministic hash keeps tiles stuck to walls between frames
    h=((side*31+ci*17+ri*13+(ri*ri)%23*5)%len(NAMES)).astype(int)
    tw=216
    near=tex(h,fu,fv,360);far=tex(h,fu,fv,90)
    o=np.where((d>2.6)[...,None],far,near).astype(np.float32)
    g=(np.minimum(np.minimum(fu,1-fu),np.minimum(fv,1-fv)*1.1)<.03)[...,None]
    hue=(ri*17+side*40)%180
    neon=cv2.cvtColor(np.dstack([hue,np.full_like(hue,170),np.full_like(hue,255)]).astype(np.uint8),cv2.COLOR_HSV2BGR)
    o=np.where(g,neon,o)
    fog=np.exp(-d*.13)[...,None]*1.12
    glow=np.exp(-(R/ (70+260*u**3))**2)[...,None]*(.4+.6*u)
    return np.clip(o*fog,0,255)*(1-glow)+255*glow
# ---------- F: kaleidoscope ----------
KS=['church','beach','wall','jetski','plaza','avenue','hug','smile']
def scF(t):
    b=(t-24)*2;k=min(int(b),7);u=b-k
    if k%2==0:
        n=[6,0,8,0,10,0,12,0][k];w=2*np.pi/n;a=np.abs((TH+u*.9+b*.3)%w-w/2)
        i=P(KS[k]);r=R*(.95-.4*u)*(.42 if KS[k]=='wall' else 1)+60*np.sin(R/90-u*8)*.25
        x=r*np.cos(a+u*1.2+.4)+W*.5;y=r*np.sin(a+u*1.2+.4)+H*.35
        return rm(i,x,y,cv2.BORDER_REFLECT).astype(np.float32)
    # clean hit: photo slams in, echo-trails scale behind it
    i=P(KS[k]);z=1.0+.9*(1-min(u/.3,1))**3+.06*u
    o=np.zeros((H,W,3),np.float32)
    for j,zz in enumerate([1.9,1.55,1.25]):
        m=cv2.getRotationMatrix2D((W/2,H/2),(3-j)*7*(1-u),zz+.25*u);o=cv2.warpAffine(i,m,(W,H)).astype(np.float32)*(.45+.12*j) if j==0 else paste(o,cv2.getRotationMatrix2D((W/2,H/2),(3-j)*7*(1-u),[0,1.0,.86][j]+.1*(1-u)),i,.6+.15*j)
    return paste(o,cv2.getRotationMatrix2D((W/2,H/2),0,z*.74),i,1)
def paste(o,m,i,g):
    a=cv2.warpAffine(np.full((H,W),255,np.uint8),m,(W,H))[...,None]/255.
    return (o*(1-a)+cv2.warpAffine(framed(i,12),m,(W,H))*a*g).astype(np.float32)
# ---------- G: mosaic ----------
N=54;START=(23,24);END=(32,37)
def mosaic_setup():
    global TI,TGT,MEAN
    tgt=P(TARGET);TGT=cv2.GaussianBlur(cv2.resize(tgt,(540,960),interpolation=cv2.INTER_AREA),(0,0),2.2)
    cell=cv2.resize(tgt,(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)
    MEAN=np.array([cv2.resize(atlas(90)[k//GX*160:k//GX*160+160,k%GX*90:k%GX*90+90],(1,1),interpolation=cv2.INTER_AREA)[0,0] for k in range(len(NAMES))],np.float32)
    TI=np.zeros((N,N),int)
    for r in range(N):
        for c in range(N):
            d=np.abs(MEAN-cell[r,c]).sum(1)+rng.random(len(NAMES))*110
            for q in ((r,c-1),(r-1,c),(r-1,c-1),(r-1,c+1),(r,c-2),(r-2,c)):
                if min(q)>=0 and q[1]<N:d[TI[q]]+=300
            TI[r,c]=np.argmin(d)
    TI[START[1],START[0]]=NAMES.index(OPEN)
    if SCENIC: # keep close-up faces away from the two dive points
        for cx,cy in(START,END):
            for r in range(cy-5,cy+6):
                for c in range(cx-5,cx+6):TI[r,c]=NAMES.index(SCENIC[(r*3+c*5+(r*c)%3)%len(SCENIC)])
        TI[START[1],START[0]]=NAMES.index(OPEN)
    TI[END[1],END[0]]=NAMES.index(HERO[0])
def scG(t):
    u=t-28
    if u<5.6+HOLD: e=ease(np.clip((u-.35)/4.0,0,1));cell=START
    else: e=1-np.clip((u-5.6-HOLD)/2.37,0,1)**1.7;cell=END
    lh=-np.log(N)*(1-e);h=np.exp(lh)
    c0=(np.array(cell)+.5)/N;c=c0+(.5-c0)*(h-1/N)/(1-1/N)
    mx,my=(X+.5)/W-.5,(Y+.5)/H-.5;mx,my=c[0]+mx*h,c[1]+my*h
    ax,ay=np.clip(mx*N,0,N-1e-3),np.clip(my*N,0,N-1e-3);ix,iy=ax.astype(int),ay.astype(int)
    idx=TI[iy,ix];px=W/(h*N)
    tw=720 if px>380 else 360 if px>120 else 90 if px>45 else 27
    o=tex(idx,ax-ix,ay-iy,tw).astype(np.float32)
    k=ease((h-1/N)*7)
    if k>0:
        tg=rm(TGT,mx*540,my*960).astype(np.float32)
        q=.88*k;o=o+(tg-MEAN[idx])*q
        m=.42*ease((h-.25)/.75);o=o*(1-m)+tg*m
    if HOLD: # mosaic resolves into the real photo
        q=ease((u-4.75)/.7)*(1-ease((u-5.6-HOLD)/.35))
        if q>0:
            z=1+.05*max(0,u-4.75)/(1+HOLD);o=o*(1-q)+cv2.warpAffine(P(TARGET),cv2.getRotationMatrix2D((W/2,H*.55),0,z),(W,H))*q
    return o
# ---------- text ----------
FONT=[f for f in subprocess.check_output(['fc-list',':family=Inter Display:style=Black','file'],text=True).replace(': ','').split('\n') if f]+[f for f in subprocess.check_output(['fc-list',':family=Inter:style=Black','file'],text=True).replace(': ','').split('\n') if f]
def text(img,s,cy,size,u,out=1.,col=(255,255,255)):
    """u: seconds since appearing; out: 0..1 opacity"""
    if u<0 or out<=0:return img
    f=ImageFont.truetype(FONT[0],size);lay=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(lay)
    d.text((W/2,cy),s,font=f,fill=col+(255,),anchor='mm',align='center',stroke_width=max(3,size//22),stroke_fill=(0,0,0,255))
    a=np.asarray(lay).astype(np.float32);z=1+.5*max(0,1-u/.13)**2
    m=cv2.getRotationMatrix2D((W/2,cy),0,z);a=cv2.warpAffine(a,m,(W,H))
    al=a[...,3:]/255*out;sh=np.roll(cv2.GaussianBlur(al,(0,0),14),10,0)[...,None]*.6
    return img*(1-sh)*(1-al)+a[...,2::-1]*al
YEL=(255,238,60)
CAP=[(0,.95,'20,956\nPHOTOS',150,1400),(1,1.95,'ONE\nYEAR',190,1400),(2,3.9,"DON'T\nBLINK",190,1400),(12.05,13.85,'MY WORLD',150),(14.05,15.85,'BENDS',190),(16.05,17.85,'TIME\nMELTS',190),(18.05,19.8,'THEN\nREWINDS',165),(32.4,34.4,'EVERY MOMENT\nMADE ME',118)]
def captions(o,t):
    for a,b,s,z,*yy in CAP:
        if a<=t<b:
            cy=yy[0] if yy else 960 if s=='BENDS' else 430
            o=text(o,s,cy,z,t-a+(.2 if a==0 else 0),min(1,(b-t)/.1),YEL if s in("DON'T\nBLINK",'EVERY MOMENT\nMADE ME') else (255,255,255))
    if 20.3<=t<23.9: o=text(o,f'{int(20956*ease((t-20.3)/3.0)):,}',430,200,t-20.3,1,YEL);o=text(o,'MEMORIES',590,96,t-20.3,1)
    if 29.0<=t<31: o=text(o,'KEEP LOOKING…',430,112,t-29.0,min(1,(31-t)/.2))
    return o
SC=[(4,scA),(12,scB),(16,scC),(20,scD),(24,scE),(28,scF),(99,scG)]
def frame(i,post=True):
    t=i/FPS
    o=np.float32(next(f for e,f in SC if t<e)(t))
    if post is None:return o
    # chroma split pulse on energetic beats
    bp=(t*2)%1; hot=4<=t<12 or 24<=t<28; imp=[2,4,12,14,16,18,20,24,28]
    ca=(13*np.exp(-bp*7) if hot else 0)+sum(26*np.exp(-(t-x)*9) for x in imp if 0<=t-x<.6)
    if ca>1:
        for ch,s in((2,1+ca/540),(0,1-ca/900)):
            o[...,ch]=cv2.warpAffine(o[...,ch],cv2.getRotationMatrix2D((W/2,H/2),0,s),(W,H),borderMode=cv2.BORDER_REFLECT)
    fl=sum(.55*np.exp(-(t-x)*13) for x in(4,16,24,28) if 0<=t-x<.4)
    n=np.clip(o/255,0,1);g=n@np.float32([.114,.587,.299]);n=g[...,None]+(n-g[...,None])*1.14
    n=np.clip(n,0,1);n=n+.10*(n*n*(3-2*n)-n)/.1*.35
    o=n*255*VIG
    o=captions(o,t);o=o*(1-fl)+255*fl
    return np.clip(o,0,255).astype(np.uint8)
# the tile we dive into at the end is the opening shot, so the video loops
FRAME0=np.clip(droste(*HERO,3.4,0,False),0,255).astype(np.uint8)
def main():
    if sys.argv[1]=='stills':
        ts=list(map(float,sys.argv[3:]))
        if max(ts)>=28:mosaic_setup()
        ims=[]
        for t in ts:
            im=cv2.resize(frame(round(t*FPS)),(360,640),interpolation=cv2.INTER_AREA);cv2.putText(im,f'{t:g}',(5,630),0,.7,(0,255,0),2);ims.append(im)
        while len(ims)%6:ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)]));return
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    if b>28*FPS:mosaic_setup()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','12','-threads','1',out],stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(frame(i).tobytes())
    p.stdin.close();sys.exit(p.wait())
if __name__=="__main__": main()
