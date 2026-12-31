#!/usr/bin/env python3
"""Bina video TikTok Kediaman Pelajar Sejati (1080x1920, 30fps).
  python src/build.py --clips DIR_SDR --work DIR_KERJA --out output/video.mp4 [--still 3.2,8]
Jika vo/01.mp3 ... vo/15.mp3 wujud, babak dipanjangkan ikut suara dan muzik di-duck automatik."""
import argparse, math, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,B=1080,1920,30,0.625
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IV=(250,245,235); GOLD=(233,200,136); INK=np.array([17,14,12],np.float32)
FN={'s':'CG','i':'CGI','m':'M5','b':'M7'}
MOODY=os.environ.get('GAYA')=='moody'   # GAYA=moody: gelap, sinematik, font tebal, muzik lo-fi
FS=dict(s=1.0,i=1.0)
if MOODY: GOLD=(244,168,88); IV=(240,244,247); INK=np.array([7,10,14],np.float32); FN.update(s='BN',i='M5'); FS=dict(s=1.14,i=.58)
def font(k,s): return ImageFont.truetype(f'{ROOT}/fonts/{FN[k]}.ttf',int(s*FS.get(k,1)))

# (id, klip, mula, tamat, beat, transisi, zum(dari,ke,cx,cy), teks)
S=[
 ('hook','7573',.3,3.6,5,None,(1.30,1.16,.5,.25),dict(eye='UMT  •  UNISZA',head=['Masih cari','rumah sewa?'],sub='Tinggal 6 kekosongan sahaja')),
 ('title','7589',.4,5.6,7,'zoom',(1.04,1.10,.5,.5),dict(kind='title')),
 ('bilik','7590',.35,3.5,6,'wipe',(1.05,1.12,.5,.6),dict(eye='RUANG PERIBADI',head=['4 bilik tidur'],sub='2 katil setiap bilik  •  8 pelajar')),
 ('katil','7588',.1,2.05,4,'zoom',(1.12,1.04,.5,.6),dict(eye='SERBA BAHARU',head=['Katil & tilam','baharu'],sub='Kipas siling  •  Bidai tingkap')),
 ('makan','7594',10.0,12.5,5,'wipe',(1.03,1.10,.5,.6),dict(eye='RUANG BERSAMA',head=['Dapur &','ruang makan'],sub='Meja makan dan kerusi disediakan')),
 ('dapur','7581',.1,2.4,4,'zoom',(1.66,1.74,.95,.60),dict(eye='DAPUR LENGKAP',head=['Tinggal masuk,','terus masak'],sub='Air fryer  •  Microwave  •  Blender')),
 ('gas','7582',.1,2.2,3,'zoom',(1.18,1.26,.7,.6),dict(eye='DAPUR LENGKAP',head=['Dapur gas'],sub='Peti ais  •  Periuk nasi')),
 ('sinki','7583',.1,2.0,3,'zoom',(1.10,1.18,.4,.65),dict(eye='DAPUR LENGKAP',head=['Sinki berkembar'],sub='Rak pinggan  •  Peralatan memasak')),
 ('basuh','7586',2.6,4.2,3,'wipe',(1.05,1.12,.5,.5),dict(eye='KEMUDAHAN',head=['Mesin basuh'],sub='Disediakan di dalam rumah')),
 ('bilikair','7585',.5,2.4,3,'zoom',(1.10,1.16,.6,.5),dict(eye='KEMUDAHAN',head=['2 tandas','1 bilik mandi'],sub='')),
 ('parking','7574',.1,1.7,4,'wipe',(1.55,1.45,.25,.48),dict(eye='KEMUDAHAN',head=['Parking','berbumbung'],sub='Pintu dan tingkap bergril')),
 ('jarak','7573',1.6,3.8,6,'wipe',(1.3,1.4,.5,.2),dict(kind='jarak')),
 ('harga','7588',.2,1.9,6,'zoom',(1.2,1.3,.5,.6),dict(kind='harga')),
 ('kosong','7590',.4,3.0,5,'zoom',(1.25,1.35,.5,.6),dict(kind='kosong')),
 ('cta','7589',.3,3.8,8,'wipe',(1.1,1.2,.5,.5),dict(kind='cta')),
]
FE=['lnum','kern']
def ease(x): x=min(max(x,0),1); return 1-(1-x)**4
def ss(x): x=min(max(x,0),1); return x*x*(3-2*x)
def probe(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
MINB=dict(kosong=6,cta=8)
def timeline():
    t=0; out=[]
    for i,s in enumerate(S):
        n=s[4]; vo=f'{ROOT}/vo/{i+1:02d}.mp3'; vo=vo if os.path.exists(vo) else None
        if vo: n=max(MINB.get(s[0],3),math.ceil((probe(vo)+.28)/B*2)/2)  # cut pada separuh beat
        a=round(t*FPS); t+=n*B; out.append((a,round(t*FPS),vo))
    return out

# ---------- teks ----------
def sprite(txt,fn,color,track=0):
    if track: w=int(sum(fn.getlength(c)+track for c in txt))
    else: w=int(fn.getlength(txt,features=FE))
    a,d=fn.getmetrics(); im=Image.new('L',(w+40,a+d+20)); dr=ImageDraw.Draw(im); x=20
    if track:
        for c in txt: dr.text((x,10),c,font=fn,fill=255); x+=fn.getlength(c)+track
    else: dr.text((20,10),txt,font=fn,fill=255,features=FE)
    al=np.asarray(im,np.float32)/255
    if color=='gold':
        h=al.shape[0]; y=np.linspace(0,1,h)[:,None]
        c=np.stack([np.interp(y[:,0],[0,.35,.62,1],v) for v in(([255,250,206,235],[255,252,218,242],[255,254,230,248]) if MOODY else ([252,238,196,240],[236,204,150,214],[196,140,84,160]))],1)
        rgb=np.repeat(c[:,None],al.shape[1],1).astype(np.float32)
    else: rgb=np.broadcast_to(np.array(color,np.float32),al.shape+(3,)).copy()
    return rgb,al
_c={}
def sp(*k):
    if k not in _c: _c[k]=sprite(*(k[0],font(k[1],k[2]),k[3],k[4] if len(k)>4 else 0))
    return _c[k]
def blit(f,s,x,y,o=1.,rise=0.,shine=None,shadow=True):
    """rise: 0..1 bahagian yang masih tersembunyi (reveal dari bawah garisan)"""
    if o<=.004: return
    rgb,al=s; h,w=al.shape; off=int(rise*h)
    al=al[:h-off]*o; rgb=rgb[:h-off]; y=int(y)+off; x=int(x)
    if shine is not None:
        yy,xx=np.mgrid[0:al.shape[0],0:w]; g=np.exp(-((xx+yy*.5-shine*(w+260)+60)/46)**2)[...,None]
        rgb=rgb+(255-rgb)*g*.85
    if al.shape[0]<2: return
    if shadow:
        m=cv2.GaussianBlur(np.pad(al,24),(0,0),9)*.42; comp(f,INK[None,None],m,x-24,y-18)
    comp(f,rgb,al,x,y)
def comp(f,rgb,a,x,y):
    h,w=a.shape; x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    a=a[y0-y:y1-y,x0-x:x1-x,None]
    if rgb.shape[0]>1: rgb=rgb[y0-y:y1-y,x0-x:x1-x]
    r=f[y0:y1,x0:x1]; r+= (rgb-r)*a
def wid(s): return s[1].shape[1]-40
def cx(s): return (W-wid(s))/2-20
def line(f,x0,x1,y,o=1,t=2):
    x0,x1=int(x0),int(x1)
    if x1>x0: r=f[y:y+t,x0:x1]; r+=(np.array(GOLD,np.float32)-r)*o
def rrect(f,x0,y0,x1,y1,r,col,o,stroke=0):
    im=Image.new('L',(x1-x0+4,y1-y0+4)); d=ImageDraw.Draw(im); b=(2,2,x1-x0,y1-y0)
    d.rounded_rectangle(b,r,fill=None if stroke else 255,outline=255 if stroke else None,width=stroke or 1)
    comp(f,np.array(col,np.float32)[None,None],np.asarray(im,np.float32)/255*o,x0-2,y0-2)

yy=np.linspace(0,1,H)[:,None,None].astype(np.float32)
GRAD=np.clip((yy-.52)/.26,0,1)**1.2*.70; TOP=np.clip(1-yy/.16,0,1)*.22
XX,YY=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)); VIG=(1-(.62 if MOODY else .16)*np.clip(XX**2*.6+YY**2*.6-.35,0,1))[...,None].astype(np.float32)
rng=np.random.default_rng(11); D=rng.random((70,5))
def dust(f,t,o):
    if MOODY: return
    lay=np.zeros((H//4,W//4),np.float32)
    for a,b,c,d,e in D:
        x=(a+.03*math.sin(t*(.4+c)+d*6))%1*W/4; y=(b-t*(.012+.03*c))%1*H/4
        cv2.circle(lay,(int(x*8),int(y*8)),int((.5+e*1.1)*8),(.35+.65*abs(math.sin(t*(1+c*2)+d*9))),-1,cv2.LINE_AA,3)
    lay=cv2.resize(cv2.GaussianBlur(lay,(0,0),.8),(W,H))[...,None]*o
    f+=(np.array([255,216,150],np.float32)-f)*np.clip(lay,0,1)*.75

def lower(f,t,d,T):
    out=1-ss((t-(d-.22))/.2) if d>1 else 1
    hs=[sp(h,'s',124,IV) for h in T['head']]; lh=122
    y=1470-lh*len(hs)-(0 if T['sub'] else -30)
    k=ease((t-.12)/.5); line(f,90,90+90*k,y-18,out); blit(f,sp(T['eye'],'b',30,GOLD,6),70,y-86,k*out,shadow=True)
    for i,h in enumerate(hs): blit(f,h,70,y+i*lh,out*min(1,t*8),1-ease((t-.18-.12*i)/.6))
    if T['sub']: blit(f,sp(T['sub'],'m',38,IV),70,1512,ease((t-.5)/.5)*out)
def frame_lines(f,k,o=.8,m=54,top=150,bot=1560):
    L=(W-2*m); Hh=bot-top
    line(f,W/2-L/2*k,W/2+L/2*k,top,o); line(f,W/2-L/2*k,W/2+L/2*k,bot,o)
    c=(top+bot)//2; a,b=int(c-Hh/2*k),int(c+Hh/2*k); g=np.array(GOLD,np.float32)
    for x in(m,W-m-2): r=f[a:b,x:x+2]; r+=(g-r)*o
def dim(f,k): f+=(INK-f)*k
def center(f,s,y,o,rise=0,shine=None): blit(f,s,cx(s),y,o,rise,shine)
def title(f,t,d,T):
    dim(f,.50*ss(t/.5)); frame_lines(f,ease((t-.15)/1.1)); dust(f,t,ss(t/.8))
    center(f,sp('KENALI','b',32,GOLD,12),600,ease((t-.3)/.6))
    for i,w in enumerate(['Kediaman','Pelajar','Sejati']):
        center(f,sp(w,'s',196,'gold'),660+i*176,min(1,t*4),1-ease((t-.42-.16*i)/.8),(t-1.5-.12*i)/1.0 if t>1.4 else None)
    line(f,W/2-110*ease((t-1.2)/.6),W/2+110*ease((t-1.2)/.6),1256)
    center(f,sp('Kampung Jati, Gong Badak','m',42,IV),1286,ease((t-1.3)/.6))
    center(f,sp('Kuala Nerus','m',36,IV),1346,ease((t-1.45)/.6))
def jarak(f,t,d,T):
    dim(f,.72); dust(f,t,.6)
    center(f,sp('LOKASI STRATEGIK','b',32,GOLD,8),270,ease((t-.1)/.5))
    center(f,sp('6 minit','s',220,'gold'),320,1,1-ease((t-.2)/.7),(t-1)/.9 if t>.9 else None)
    center(f,sp('anggaran memandu ke kampus','m',42,IV),580,ease((t-.5)/.5))
    X=[250,250]; rows=[('UMT',2.8,790,.7),('UniSZA',2.9,1070,1.0)]
    for n,km,y,t0 in rows:
        k=ease((t-t0)/1.1); o=ease((t-t0)/.4)
        blit(f,sp(n,'s',118,IV),70,y,o); s=sp(f'{km*k:.1f} km','s',118,'gold'); blit(f,s,W-110-wid(s),y,o)
        ly=y+168; line(f,90,W-110,ly,.28*o,3); line(f,90,90+(W-200)*k,ly-1,o,5)
        px=int(90+(W-200)*k); rrect(f,px-15,ly-14,px+17,ly+18,16,GOLD,o); rrect(f,px-7,ly-6,px+9,ly+10,8,(30,25,20),o)
    center(f,sp('Kampung Jati, Gong Badak','m',38,IV),1370,ease((t-1.4)/.5))
def harga(f,t,d,T):
    dim(f,.70); frame_lines(f,ease((t-.05)/.8),top=360,bot=1420); dust(f,t,1)
    center(f,sp('KADAR SEWA','b',34,GOLD,12),500,ease((t-.1)/.5))
    k=ease((t-.15)/.7); s=sp('RM200','s',300,'gold')
    center(f,s,560,min(1,t*5),1-k,(t-.9)/.9 if t>.8 else None)
    center(f,sp('seorang / sebulan','i',84,IV),950,ease((t-.6)/.5))
    line(f,W/2-110*ease((t-.9)/.5),W/2+110*ease((t-.9)/.5),1110)
    center(f,sp('Bil elektrik dan air tidak termasuk,','m',38,IV),1160,ease((t-1.0)/.5))
    center(f,sp('dikongsi sama rata antara penyewa','m',38,IV),1216,ease((t-1.1)/.5))
def bed(f,x,y,col,o,fill):
    im=Image.new('L',(360,280)); q=ImageDraw.Draw(im); g=255
    if fill:
        q.rounded_rectangle((20,20,44,250),10,fill=g); q.rounded_rectangle((20,150,340,215),16,fill=g); q.rounded_rectangle((316,150,340,250),10,fill=g); q.rounded_rectangle((60,92,150,140),20,fill=g); q.rounded_rectangle((162,92,340,140),20,fill=g)
    else:
        for b,r in(((20,20,44,250),10),((20,150,340,215),16),((60,92,150,140),20),((162,92,340,140),20)): q.rounded_rectangle(b,r,outline=g,width=7)
    a=np.asarray(im.resize((180,140),Image.LANCZOS),np.float32)/255
    if fill: comp(f,np.array(GOLD,np.float32)[None,None],cv2.GaussianBlur(np.pad(a,30),(0,0),14)*.35*o,x-30,y-30)
    comp(f,np.array(col,np.float32)[None,None],a*o,x,y)
def kosong(f,t,d,T):
    dim(f,.72); dust(f,t,.7)
    center(f,sp('KEKOSONGAN TERHAD','b',32,GOLD,8),330,ease((t-.05)/.4))
    center(f,sp('Tinggal 6','s',216,'gold'),380,1,1-ease((t-.12)/.6),(t-.9)/.9 if t>.8 else None)
    center(f,sp('daripada 8 tempat','i',80,IV),630,ease((t-.45)/.5))
    for i in range(8):
        k=ease((t-.45-.09*i)/.4); x=115+(i%4)*224; y=860+(i//4)*210+int(24*(1-k)); full=i>=2
        bed(f,x,y,GOLD if full else (150,142,132),k*(1 if full else .7),full)
    center(f,sp('2 orang sudah menyewa','m',42,IV),1300,ease((t-1.2)/.5))
def cta(f,t,d,T):
    dim(f,.66); frame_lines(f,ease(t/.9)); dust(f,t,1)
    center(f,sp('Tempah','s',190,'gold'),330,1,1-ease((t-.15)/.6),(t-1)/.9 if t>.9 else None)
    center(f,sp('sebelum penuh','i',104,IV),540,ease((t-.4)/.5))
    line(f,W/2-110*ease((t-.7)/.5),W/2+110*ease((t-.7)/.5),710)
    k=ease((t-.7)/.5); p=1+.018*max(0,math.sin((t-1.2)*2*math.pi/(2*B))) if t>1.2 else 1
    w,h=int(400*p),int(100*p); c=850
    rrect(f,W//2-w,c-h,W//2+w,c+h,h,GOLD,k)
    s=sp('WHATSAPP','b',30,(40,30,18),8); blit(f,s,cx(s),c-76,k,shadow=False)
    s=sp('014-319 8422','b',80,(24,18,12)); blit(f,s,cx(s),c-40,k,shadow=False)
    for i,x in enumerate(['RM200 seorang / sebulan','UMT 2.8 km  •  UniSZA 2.9 km','Tinggal 6 kekosongan']):
        center(f,sp(x,'m',42,IV),1024+i*66,ease((t-1.1-.15*i)/.5))
    center(f,sp('Kediaman Pelajar Sejati','s',72,'gold'),1290,ease((t-1.6)/.6)); center(f,sp('Kampung Jati, Gong Badak','m',36,IV),1392,ease((t-1.75)/.6))
KIND=dict(title=title,jarak=jarak,harga=harga,kosong=kosong,cta=cta)

# ---------- imej ----------
def grade(f):
    if MOODY:
        x=(f.astype(np.float32)/255)**1.42; l=x.mean(2,keepdims=True); x=l+(x-l)*.80
        x=x+(x*x*(3-2*x)-x)*.45; x=x*.84
        l=np.clip(x.mean(2,keepdims=True),0,1); x=x+(1-l)**2*np.array([-.008,.012,.034],np.float32)
        x=x*(1+l*np.array([-.035,.0,.05],np.float32))
        b=cv2.GaussianBlur(cv2.resize(np.clip(x-.62,0,1),(W//8,H//8)),(0,0),9); x=x+cv2.resize(b,(W,H))*.55
        return np.clip(x,0,1)*255*VIG
    f=f.astype(np.float32); x=f/255; x=np.clip(x,0,1)**.92; x=x+(x*x*(3-2*x)-x)*.35
    l=x.mean(2,keepdims=True); x=l+(x-l)*1.10
    x*=np.array([1.035,1.0,.945],np.float32); x+=np.array([.004,.002,.006],np.float32)
    return np.clip(x,0,1)*255*VIG
def zoom(f,z,cxx,cyy,blur=0):
    w,h=W/z,H/z; x0=(W-w)*cxx; y0=(H-h)*cyy
    f=cv2.warpAffine(f,np.float32([[z,0,-x0*z],[0,z,-y0*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return f
def zblur(f,a):
    if a<.01: return f
    g=f.copy()
    for i in range(1,6): g+=zoom(f,1+a*i/5,.5,.5)
    return g/6
def segment(i,n,A,last=False):
    """Potongan dikira sekali sahaja dan disimpan dalam folder kerja."""
    _,c,a,b,*_=S[i]; r=(n/FPS)/(b-a); fast=bool(A.still)
    p=f'{A.work}/seg_{c}_{a}_{b}_{n}{"_f" if fast else ""}.mp4'
    if not os.path.exists(p):
        vf=f'trim={a}:{b},setpts=(PTS-STARTPTS)*{r:.5f}'+(',minterpolate=fps=30:mi_mode=mci' if r>1.08 and not fast else ',fps=30')
        q=f'{p}.{os.getpid()}.tmp.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'{A.clips}/{c}.mp4','-vf',vf,'-c:v','libx264','-crf','10','-preset','ultrafast','-threads','1',q],check=True); os.replace(q,p)
    raw=subprocess.run(['ffmpeg','-v','error']+(['-sseof','-0.4'] if last else [])+['-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,check=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
def warm(job):
    i,n,A=job; segment(i,n,A,True)
def picture(i,k,n,fr):
    z0,z1,x,y=S[i][6]; T=S[i][7]; g=k/max(1,n-1)
    z=z0+(z1-z0)*g
    if MOODY and T.get('kind') in(None,'title'):   # zum tersentak pada beat
        bt=B*FPS; nb=n/bt; h=round(nb/2)*bt
        if nb>=3 and k>=h and S[i][0]!='dapur': z*=1+.13*ease((k-h)/7)
        z*=1+.012*math.exp(-(k%bt)/4)
    f=grade(zoom(fr[min(k,len(fr)-1)],z,x,y))
    if T.get('kind') in('jarak','harga','kosong','cta'): f=cv2.GaussianBlur(cv2.resize(f,(W//4,H//4)),(0,0),5); f=cv2.resize(f,(W,H))
    f+=(INK-f)*TOP
    if 'head' in T: f+=(INK-f)*GRAD
    return f
def full(i,k,n,fr):
    f=picture(i,k,n,fr); T=S[i][7]; t=k/FPS; KIND.get(T.get('kind'),lower)(f,t,n/FPS,T); return f
def render(job):
    i,tl,A,stills=job; cv2.setNumThreads(1); a,b,_=tl[i]; n=b-a
    if stills and not any(a<=s<b for s in stills): return
    fr=segment(i,n,A); tr=S[i][5]
    if tr=='wipe' or tr=='zoom':
        pn=tl[i-1][1]-tl[i-1][0]; pf=segment(i-1,pn,A,True)[-1:]; prev=picture(i-1,pn-1,pn,pf); del pf
    out=f'{A.work}/s{i:02d}.mp4'
    if not stills: ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','12','-preset','veryfast','-threads','1',out],stdin=subprocess.PIPE)
    g=np.random.default_rng(i)
    for k in range(n):
        if stills and a+k not in stills: continue
        f=full(i,k,n,fr)
        if tr=='zoom' and k<10:
            p=ease((k+1)/11); f=zblur(zoom(f,1+.28*(1-p),.5,.5),.16*(1-p))
            if k<5: q=(k+1)/6; pv=zblur(zoom(prev,1+.35*q,.5,.5),.14*q); f=pv+(f-pv)*ss(q)
            f+=np.array([150,190,225] if MOODY else [255,214,150],np.float32)*.20*(1-p)
        if tr=='wipe' and k<16:
            p=ss((k+1)/17); e=p*(W+520)-260; X=np.arange(W)[None]+(np.arange(H)[:,None]-H/2)*.18
            m=np.clip((e-X)/3+.5,0,1)[...,None].astype(np.float32); pv=np.roll(prev,int(60*p),1); f=pv+(f-pv)*m
            gl=(np.exp(-((X-e)/5)**2)+.35*np.exp(-((X-e)/60)**2))[...,None].astype(np.float32); f+=(np.array([205,228,245] if MOODY else [255,222,160],np.float32)-f)*np.clip(gl,0,1)
        if i==len(S)-1: f*=1-ss((k-(n-10))/10)
        if i==0: pass
        f+=cv2.resize(g.normal(0,4.2 if MOODY else 1.6,(H//2,W//2)).astype(np.float32),(W,H))[...,None]
        u=np.clip(f,0,255).astype(np.uint8)
        if stills: Image.fromarray(u).save(f'{A.work}/still_{(a+k)/FPS:05.2f}.png')
        else: ff.stdin.write(u.tobytes())
    if not stills:
        ff.stdin.close(); assert ff.wait()==0
def main():
    P=argparse.ArgumentParser(); P.add_argument('--clips',required=True); P.add_argument('--work',required=True); P.add_argument('--out'); P.add_argument('--still'); P.add_argument('--scenes'); A=P.parse_args()
    os.makedirs(A.work,exist_ok=True); tl=timeline(); dur=tl[-1][1]/FPS
    print('durasi',dur,[(S[i][0],round(a/FPS,2)) for i,(a,_,_) in enumerate(tl)])
    st=[round(float(x)*FPS) for x in A.still.split(',')] if A.still else None
    ids=[int(x) for x in A.scenes.split(',')] if A.scenes else range(len(S))
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(warm,[(i,tl[i][1]-tl[i][0],A) for i in range(len(S))]))
        list(ex.map(render,[(i,tl,A,st) for i in ids]))
    if st or not A.out: return
    mus=f'{A.work}/music.wav'
    subprocess.run([sys.executable,f'{ROOT}/src/{"music_moody" if MOODY else "music"}.py',mus,str(dur),','.join(str(a/FPS) for a,_,_ in tl[1:]),','.join(str(tl[i][0]/FPS) for i in(1,12,14))],check=True)
    open(f'{A.work}/l.txt','w').write(''.join(f"file 's{i:02d}.mp4'\n" for i in range(len(S))))
    cmd=['ffmpeg','-v','error','-y','-f','concat','-i',f'{A.work}/l.txt','-i',mus]; vs=[(a,v) for a,_,v in tl if v]
    fc=''
    for j,(a,v) in enumerate(vs): cmd+=['-i',v]; ms=int(a/FPS*1000+130); fc+=f'[{j+2}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{j}];'
    if vs: fc+=''.join(f'[v{j}]' for j in range(len(vs)))+f'amix={len(vs)}:normalize=0,apad=whole_dur={dur},asplit[vo][sc];[1:a]volume=.55[mu];[mu][sc]sidechaincompress=threshold=.03:ratio=6:attack=30:release=350[d];[d][vo]amix=2:normalize=0,'
    else: fc+='[1:a]'
    fc+=f'loudnorm=I=-14:TP=-1.5:LRA=9,aresample=44100,atrim=0:{dur}[a]'
    cmd+=['-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','libx264','-crf','19','-maxrate','8M','-bufsize','16M','-preset','medium','-profile:v','high','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',A.out]
    subprocess.run(cmd,check=True)
if __name__=='__main__': main()
