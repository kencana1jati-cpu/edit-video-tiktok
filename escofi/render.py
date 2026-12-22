import cv2,numpy as np,subprocess,sys,math,os
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
cv2.setNumThreads(1)
W,H,F=1080,1920,30; DUR=43.2; BEAT=.6
N={k:len(os.listdir(f"cf/{k}")) for k in os.listdir("cf")}
@lru_cache(12)
def raw(c,i): return cv2.imread(f"cf/{c}/{min(max(i,0),N[c]-1)+1:04d}.jpg")
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def src(c,t,slow):
    x=t*F; i=int(x); a=x-i
    if not slow or a<.08 or i+1>=N[c]: return raw(c,int(round(x)))
    if a>.92: return raw(c,i+1)
    A,B=raw(c,i),raw(c,i+1); s=lambda im:cv2.cvtColor(cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    fl=cv2.resize(dis.calc(s(A),s(B),None),(W,H))*4
    P=cv2.remap(A,gx-a*fl[...,0],gy-a*fl[...,1],1,borderMode=cv2.BORDER_REPLICATE)
    Q=cv2.remap(B,gx+(1-a)*fl[...,0],gy+(1-a)*fl[...,1],1,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(P,1-a,Q,a,0)
lin=lambda u:u
io=lambda u:u*u*(3-2*u)
inn=lambda u:u**3
out=lambda u:1-(1-u)**4
# t0,t1,clip,s0,s1,(cx,cy,z,rot)->(..),ease,opts ; tin/tout = whip dir
S=[
(0,1.8,'7211',2.6,3.5,(600,900,1.0,0),(640,1480,1.75,0),out,dict()),
(1.8,2.7,'7211',3.0,3.3,(640,1450,1.75,0),(700,1500,2.6,0),io,dict(shake=1,red=1)),
(2.7,2.85,'7206',9.2,9.4,(540,960,1.2,0),(540,960,1.4,0),lin,dict(glitch=1)),
(2.85,3.0,'7207',.5,.7,(520,1100,1.6,0),(520,1100,1.8,0),lin,dict(glitch=1)),
(3.0,3.15,'7204',2.0,2.2,(540,1300,1.3,0),(540,1300,1.5,0),lin,dict(glitch=1)),
(3.15,3.3,'7208',.2,.4,(560,1300,1.5,0),(560,1300,1.7,0),lin,dict(glitch=1)),
(3.3,4.6,'7211',3.3,3.9,(660,1450,2.4,0),(600,1000,1.05,0),out,dict()),
(4.6,7.1,'7211',0,2.5,(540,960,1.12,-1),(540,960,1.02,1),lin,dict(old=1)),
(7.1,8.4,'7211',2.8,3.3,(620,1300,1.05,0),(690,1500,7,0),inn,dict(flash=.6)),
(8.4,9.6,'7206',0,3.2,(588,1000,1.0,0),(560,1000,1.35,0),lin,dict(ramp=1,xf=.17)),
(9.6,11.35,'7206',8.6,10.7,(540,700,1.7,-4),(540,760,1.08,0),out,dict(flash=.85,tout='l')),
(11.35,12.0,'7201',0,1.0,(560,1100,1.5,0),(700,1000,1.15,0),out,dict(tin='l',tout='l')),
(12.0,12.7,'7202',0,.8,(400,1250,1.7,3),(480,1150,1.15,0),out,dict(tin='l',tout='u')),
(12.7,14.4,'7203',.7,2.7,(540,1400,1.5,0),(500,560,1.35,0),io,dict(tin='u')),
(14.4,16.0,'7204',.9,2.4,(540,960,1.0,0),(560,1500,1.9,0),out,dict(flash=.7,tout='r')),
(16.0,17.6,'7211',5.25,6.03,(540,960,1.0,0),(800,740,1.75,0),io,dict(tin='r',slow=1)),
(17.6,19.4,'7211',1.5,4.0,(540,960,1.0,0),(540,960,1.15,0),lin,dict(tout='u')),
(19.4,21.0,'7211',2.85,3.4,(630,900,1.3,0),(640,880,2.9,-2),io,dict(tin='u',slow=1)),
(21.0,21.6,'7205',0,.4,(860,830,1.6,0),(880,820,2.1,0),out,dict(flash=.5,slow=1)),
(21.6,22.2,'7208',.1,.9,(560,1300,1.3,-6),(560,1390,2.2,0),out,dict(flash=.5)),
(22.2,23.4,'7202',3.4,5.2,(540,900,1.5,0),(540,960,1.1,0),out,dict(flash=.5,tout='r')),
(23.4,24.6,'7201',2.2,4.7,(540,960,1.3,0),(540,960,1.02,0),out,dict(tin='r')),
(24.6,26.4,'GRID',0,0,(540,960,1,0),(540,960,1,0),lin,dict(tout='u')),
(26.4,28.8,'7207',0,2.0,(520,1160,2.6,-14),(540,1100,1.05,0),out,dict(tin='u',slow=1)),
(28.8,30.0,'7207',2.0,3.0,(560,1080,1.2,0),(500,1040,1.75,6),io,dict(slow=1)),
(30.0,31.2,'7207',.3,.8,(560,1250,1.5,0),(590,1345,3.1,0),out,dict(flash=.5,slow=1)),
(31.2,31.65,'7207',1.0,2.3,(520,1130,1.5,-35),(540,1130,1.7,35),io,dict(tout='u')),
(31.65,32.4,'7207',3.2,3.6,(560,1000,1.6,0),(590,960,3.4,0),inn,dict(tin='u',slow=1)),
(32.4,34.05,'7207',2.5,3.4,(540,1080,2.6,8),(540,1050,1.1,0),out,dict(flash=.8,slow=1)),
(34.05,35.1,'7207',3.85,4.85,(540,800,1.2,0),(600,500,1.75,0),io,dict()),
(35.1,36.85,'7209',2.7,4.6,(560,1150,1.0,0),(600,1230,2.0,0),io,dict(flash=.7)),
(36.85,37.8,'7210',4.2,5.15,(480,900,1.0,0),(480,900,1.12,0),lin,dict()),
(37.8,39.1,'7210',6.0,7.5,(480,900,1.6,0),(480,860,1.15,0),out,dict(flash=.6,tout='l')),
(39.1,40.2,'7206',9.0,10.6,(540,860,1.4,0),(540,960,1.05,0),out,dict(tin='l')),
(40.2,43.2,'7211',3.6,2.6,(690,1500,6,0),(600,900,1.0,0),out,dict(slow=1,xf=.17)),
]
def cam(im,cx,cy,z,r,ox=0,oy=0):
    hw,hh=W/2/z,H/2/z; cx=min(max(cx,hw),W-hw); cy=min(max(cy,hh),H-hh)
    zz=z*(1+abs(math.sin(math.radians(r)))*1.35)
    M=cv2.getRotationMatrix2D((cx,cy),r,zz); M[0,2]+=W/2-cx+ox; M[1,2]+=H/2-cy+oy
    return cv2.warpAffine(im,M,(W,H),flags=1,borderMode=cv2.BORDER_REFLECT)
D={'l':(-1,0),'r':(1,0),'u':(0,-1),'d':(0,1)}; WT=.17
def state(s,t):
    t0,t1,c,s0,s1,a,b,e,o=s; u=min(max((t-t0)/(t1-t0),0),1); k=e(u)
    z=math.exp(math.log(a[2])*(1-k)+math.log(b[2])*k)
    p=[a[i]+(b[i]-a[i])*k for i in range(4)]; p[2]=z
    if t>=9.6 and not 36.85<=t<37.8: p[2]*=1+.045*math.exp(-(t%BEAT)/.1)
    ox=oy=0
    if 'tout' in o and t1-t<WT:
        q=(1-(t1-t)/WT)**2; d=D[o['tout']]; ox+=d[0]*W*.9*q; oy+=d[1]*H*.7*q
    if 'tin' in o and t-t0<WT:
        q=(1-(t-t0)/WT)**2; d=D[o['tin']]; ox-=d[0]*W*.9*q; oy-=d[1]*H*.7*q
    if o.get('shake'):
        ox+=14*math.sin(t*71); oy+=14*math.sin(t*93+1); p[2]*=1.03
    return p+[ox,oy]
G=[('7206',9.2,0,0),('7204',1.9,1,0),('7207',.4,0,1),('7209',2.8,1,1)]
def grid(t):
    im=np.zeros((H,W,3),np.uint8); im[:]=(18,14,12)
    for n,(c,s,x,y) in enumerate(G):
        q=min(max((t-24.6-n*.06)/.2,0),1)
        if q<=0: continue
        q=1+2.2*(q-1)**3+1.2*(q-1)**2
        f=cam(raw(c,int((s+(t-24.6)*.8)*F)),540,960,1.05,0)
        w,h=int(526*q),int(946*q); w,h=max(8,min(w,560)),max(8,min(h,990)); f=cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA)
        X,Y=270+540*x-w//2,480+960*y-h//2; x0,y0=max(X,0),max(Y,0); x1,y1=min(X+w,W),min(Y+h,H)
        im[y0:y1,x0:x1]=f[y0-Y:y1-Y,x0-X:x1-X]
    return im
def shot(s,t):
    t0,t1,c,s0,s1,a,b,e,o=s; u=(t-t0)/(t1-t0)
    if o.get('ramp'): u=.35*u+.65*u**2.5
    im=grid(t) if c=='GRID' else src(c,s0+(s1-s0)*u,o.get('slow'))
    A,B=state(s,max(t-.011,t0)),state(s,min(t+.011,t1-1e-4)); 
    mv=abs(A[4]-B[4])+abs(A[5]-B[5])+abs(A[2]/B[2]-1)*900+abs(A[3]-B[3])*12
    n=1 if mv<8 else min(13,3+int(mv/14))
    if n==1: r=cam(im,*state(s,t))
    else:
        acc=np.zeros((H,W,3),np.float32)
        for i in range(n):
            q=i/(n-1); cv2.accumulate(cam(im,*[A[j]*(1-q)+B[j]*q for j in range(6)]),acc)
        r=(acc/n).astype(np.uint8)
    if o.get('old'):
        g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype(np.float32); rng=np.random.default_rng(int(t*F))
        g=(g-110)*1.12+105+cv2.resize(rng.normal(0,15,(H//2,W//2)).astype(np.float32),(W,H))+6*math.sin(t*40)
        r=np.clip(np.stack([g*.80,g*.95,g*1.06],-1),0,255).astype(np.uint8)
        for _ in range(2): x=int(rng.integers(0,W)); r[:,x:x+2]=200
    if o.get('red'): r=np.clip(r*np.array([.5,.5,1.1]),0,255).astype(np.uint8)
    if o.get('glitch'):
        r=np.dstack([np.roll(r[...,0],26,1),r[...,1],np.roll(r[...,2],-26,1)]); rng=np.random.default_rng(int(t*F))
        for _ in range(7): y=int(rng.integers(0,H-150)); r[y:y+110]=np.roll(r[y:y+110],int(rng.integers(-160,160)),1)
    return r
# ---------- text: (word,start,end) in VO time
def m(t): return t+(0 if t<8.9 else .7 if t<36.17 else 1.6)
C=[ # style,(words) ; h=hero
('n',[('Weh,',0,.8),('mung',.86,1.05),('napok',1.05,1.25),('pitu',1.25,1.5),('ni?',1.5,1.78)]),
('R',[('JANGAN',1.82,2.0),('MASUK',2.0,2.46)]),
('n',[('kalau',2.46,2.8),('mung',2.82,3.0),('dok',3.0,3.14),('ready',3.14,3.48)]),('n',[('nak',3.48,3.66),('lepak',3.66,3.84),('lama.',3.84,4.5)]),
('n',[('Dari',4.68,4.86),('luar,',4.86,5.3)]),('n',[('napok',5.36,5.7),('macam',5.7,6.04)]),('n',[('rumah',6.04,6.3),('kedai',6.3,6.48),('lama',6.48,6.82),('je.',6.82,7.1)]),
('n',[('Tapi',7.18,7.52),('masuk',7.52,7.94),('dalam…',7.94,8.86)]),
('n',[('siap',9.06,9.32),('ada',9.32,9.64)]),('H',[('TANGLUNG',9.66,10.0),('MERAH',10.0,10.64)]),
('H',[('PERABOT',10.72,11.1),('KLASIK',11.1,11.98)]),('H',[('SILING',12.0,12.26),('TINGGI',12.26,12.82),('GILA',12.82,13.65)]),
('H',[('PIANO',13.86,14.2),('PUN ADA?!',14.2,15.2)]),
('n',[('Ni',15.42,15.62),('ESCOFI',15.62,16.18),('Kopitiam,',16.18,16.85)]),('n',[('Kampung',17.0,17.28),('Cina,',17.28,17.6),('Terengganu.',17.62,18.6)]),
('n',[('Nama',18.8,18.94),('pun',18.94,19.32),('tulis',19.32,19.58),('dalam',19.58,19.88),('jawi.',19.88,20.28)]),
('H',[('KOPITIAM',20.3,20.9)]),('H',[('JAWI',20.9,21.44)]),('H',[('KAMPUNG',21.46,21.86),('CINA',21.86,22.5)]),
('n',[('Tu',22.68,23.05),('unik',23.1,23.58),('dia',23.58,23.78),('tu.',23.78,24.2)]),
('H',[('SEMUA',24.28,24.66),('DALAM',24.66,24.96),('SATU',24.96,25.36),('TEMPAT',25.36,25.7)]),
('n',[('Lepas',25.82,26.02),('tu',26.02,26.16),('aku',26.16,26.4),('try',26.4,26.7)]),('n',[('kuey',26.72,26.95),('teow',26.95,27.16),('goreng',27.16,27.44),('ni.',27.44,28.0)]),
('n',[('Memang',28.08,28.66),('jadi.',28.66,29.25)]),('n',[('Kita',29.32,29.52),('perah',29.52,29.76),('limau,',29.76,30.4)]),
('H',[('GAUL',30.45,30.93)]),('n',[('masukkan',30.96,31.38),('mulut…',31.38,31.75)]),('H',[('SEDAP!',31.78,33.2)]),
('n',[('And',33.36,33.44),('then',33.44,33.62),('kita',33.62,33.84),('try',33.84,34.24),('pulak',34.24,34.6)]),('H',[('ESCOFI',34.62,35.3),('LATTE',35.3,36.1)]),
('n',[('So',36.26,36.36),('kalau',36.36,36.48),('sape',36.48,36.68),('pun',36.68,36.82),('nak',36.82,36.94),('try,',36.94,37.45)]),
('n',[('memang',37.54,37.84),('boleh',37.84,38.1),('mari',38.1,38.36),('dekat',38.36,38.58)]),('n',[('ESCOFI',38.6,39.05),('Latte',39.05,39.48)]),('n',[('Kampung',39.48,40.04),('Cina!',40.04,40.75)])]
@lru_cache(99)
def font(k,s): return ImageFont.truetype(f"fonts/{k}.ttf",s)
@lru_cache(400)
def wimg(w,kind,active):
    big=kind in'HR'; f=font('A' if big else 'P',215 if big else 86); st=10
    if big:
        while f.getlength(w)>860: f=font('A',f.size-8)
    b=f.getbbox(w,stroke_width=st); a,d=f.getmetrics(); im=Image.new('RGBA',(int(f.getlength(w))+60,a+d+50),(0,0,0,0))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((30,31),w,font=f,fill=(0,0,0,210),stroke_width=st+2,stroke_fill=(0,0,0,210))
    sa=cv2.GaussianBlur(np.array(sh),(0,0),7); im=Image.alpha_composite(Image.fromarray(sa),im)
    col=(255,45,40,255) if kind=='R' else (255,214,10,255) if active else (255,255,255,255)
    ImageDraw.Draw(im).text((30,22),w,font=f,fill=col,stroke_width=st,stroke_fill=(10,8,8,255)); return np.array(im)[...,[2,1,0,3]]
def paste(im,s,cx,cy,sc=1,al=1,rot=0):
    if rot: 
        h,w=s.shape[:2]; s=cv2.warpAffine(s,cv2.getRotationMatrix2D((w/2,h/2),rot,1),(w,h))
    if abs(sc-1)>.005: s=cv2.resize(s,None,fx=sc,fy=sc,interpolation=1)
    h,w=s.shape[:2]; X,Y=int(cx-w/2),int(cy-h/2); x0,y0,x1,y1=max(X,0),max(Y,0),min(X+w,W),min(Y+h,H)
    if x1<=x0 or y1<=y0: return
    p=s[y0-Y:y1-Y,x0-X:x1-X]; a=p[...,3:]/255.*al; r=im[y0:y1,x0:x1]; im[y0:y1,x0:x1]=(r*(1-a)+p[...,:3]*a).astype(np.uint8)
def pop(x): return 1 if x>.2 else .55+.45*(1+1.9*(x/.2-1)**3+.9*(x/.2-1)**2)/1
def text(im,t):
    for n,(k,ws) in enumerate(C):
        a=m(ws[0][1]); b=m(ws[-1][2]-1e-3); nx=m(C[n+1][1][0][1]) if n+1<len(C) else 99
        if nx-b<.25: b=nx
        if not a<=t<b: continue
        if k=='n':
            I=[wimg(w,k,m(s)<=t<(m(ws[i+1][1]) if i+1<len(ws) else 99)) for i,(w,s,e) in enumerate(ws)]
            rows=[[]]; x=0
            for i,g in enumerate(I):
                w=g.shape[1]-36
                if x+w>880: rows.append([]); x=0
                rows[-1].append((i,g,w)); x+=w
            y=(1530 if 37.8<=a<39.0 else 1330)-(len(rows)-1)*55
            for r in rows:
                x=W/2-sum(q[2] for q in r)/2
                for i,g,w in r:
                    s=m(ws[i][1])
                    on=m(s-0)<0 or s<=t
                    paste(im,g,x+w/2,y,pop(t-a)*(1+.10*max(0,1-(t-s)/.15) if on else 1)); x+=w
                y+=112
        else:
            hh=215 if len(ws)<4 else 205; y=(1400 if a>20.9 and ws[0][0] in('KOPITIAM','JAWI') else 1430 if ws[0][0]=='ESCOFI' else 1010)-(len(ws)-1)*hh/2
            for i,(w,s,e) in enumerate(ws):
                s=m(s)
                if t>=s:
                    q=max(0,1-(t-s)/.14); g=wimg(w,k,i==len(ws)-1); paste(im,g,W/2,y,1+.9*q*q,1-q*.6,-3 if k=='R' else 0)
                y+=hh
@lru_cache(1)
def pill():
    f=font('P',44); s="Kampung Cina, Terengganu"; w=int(f.getlength(s))+130; im=Image.new('RGBA',(w,96),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,95),48,fill=(255,255,255,240)); d.ellipse((32,20,68,56),fill=(225,30,40,255)); d.polygon([(34,46),(66,46),(50,78)],fill=(225,30,40,255)); d.ellipse((43,31,57,45),fill=(255,255,255,255))
    d.text((88,14),s,font=f,fill=(20,16,16,255)); return np.array(im)[...,[2,1,0,3]]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); V=(1-.34*np.clip((((xx-W/2)/W)**2+((yy-H/2)/H)**2)*2-.18,0,1))[...,None].astype(np.float32)
x=np.arange(256)/255.; LUT=np.clip((x+.10*np.sin((x-.5)*2*math.pi)*.55)*255,0,255).astype(np.uint8)
def frame(i):
    t=i/F+1e-5; k=next(j for j,s in enumerate(S) if s[0]<=t<s[1]); s=S[k]; im=shot(s,t); o=s[8]
    if 'xf' in o and t-s[0]<o['xf']:
        q=(t-s[0])/o['xf']; p=S[k-1]; im=cv2.addWeighted(shot(p,p[1]-1e-3),1-q,im,q,0)
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); h,sa,v=[hsv[...,q].astype(np.float32) for q in range(3)]
    w=np.clip((h-84)/6,0,1)*np.clip((114-h)/5,0,1)*np.clip((v-110)/60,0,1); w=cv2.GaussianBlur(w,(0,0),3)
    hsv[...,1]=(sa*(.95-.62*w)).astype(np.uint8); im=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
    im=cv2.LUT(im,LUT); im=(im*V).astype(np.uint8)
    if 'flash' in o:
        q=o['flash']*math.exp(-(t-s[0])/.07)
        if q>.02: im=cv2.addWeighted(im,1-q,np.full_like(im,255),q,0)
    text(im,t)
    for a,b in((17.6,19.4),(40.9,43.2)):
        if a<=t<b:
            q=min((t-a)/.25,1); paste(im,pill(),W/2,330-150*(1-q)**3,1,q)
    return im
if __name__=="__main__":
    if sys.argv[1]=='still':
        L=[frame(int(float(a)*F)) for a in sys.argv[3:]]; L=[cv2.resize(l,(270,480),interpolation=3) for l in L]
        while len(L)%8: L.append(np.zeros_like(L[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[i:i+8]) for i in range(0,len(L),8)]))
    else:
        a,b,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 12 -threads 1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {f}".split(),stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); sys.exit(p.wait())
