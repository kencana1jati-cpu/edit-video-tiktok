import sys,subprocess,cv2,numpy as np
import render as R
from render import *
# t0,t1,clip,s0,s1,(cx,cy,zoom)->(..),opts
S=[(0,4.6,'7211',2.3,3.9,(580,1050,1.0),(620,1200,1.10),{}),
(4.6,7.2,'7211',0,1.5,(540,960,1.03),(540,960,1.03),dict(old=1)),
(7.2,9.6,'7206',0,2.2,(580,1000,1.0),(580,1000,1.05),dict(xf=.3)),
(9.6,11.4,'7206',9.3,10.6,(540,900,1.0),(540,860,1.06),{}),
(11.4,12.7,'7201',0,.75,(560,1000,1.03),(560,1000,1.06),{}),
(12.7,14.4,'7203',1.5,2.7,(540,960,1.0),(540,800,1.05),{}),
(14.4,16.0,'7204',1.2,2.1,(540,1100,1.05),(540,1200,1.12),{}),
(16.0,17.6,'7211',5.35,6.03,(600,900,1.04),(700,800,1.12),{}),
(17.6,21.0,'7211',2.6,3.7,(600,900,1.08),(620,890,1.25),dict(xf=.25)),
(21.0,22.2,'7208',.1,1.0,(560,1100,1.05),(560,1200,1.12),{}),
(22.2,24.6,'7202',4.0,5.3,(540,960,1.0),(540,960,1.05),{}),
(24.6,26.4,'7204',2.7,3.9,(540,960,1.0),(540,960,1.05),{}),
(26.4,30.0,'7207',0,1.05,(530,1100,1.0),(530,1120,1.12),dict(xf=.25)),
(30.0,32.4,'7207',.1,.6,(590,1300,1.9),(590,1300,2.05),{}),
(32.4,34.05,'7207',2.9,3.65,(540,1050,1.05),(540,1050,1.12),{}),
(34.05,35.1,'7207',3.9,4.85,(540,900,1.0),(540,850,1.04),{}),
(35.1,36.85,'7209',.6,1.7,(540,1100,1.03),(560,1180,1.13),{}),
(36.85,39.1,'7210',4.5,7.1,(500,900,1.0),(490,900,1.06),{}),
(39.1,43.2,'7211',2.0,3.8,(560,960,1.10),(560,960,1.0),dict(xf=.3))]
def shot(s,t):
    t0,t1,c,s0,s1,a,b,o=s; u=(t-t0)/(t1-t0); k=.35*u+.65*u*u*(3-2*u)
    im=cam(src(c,s0+(s1-s0)*u,True),*[a[i]+(b[i]-a[i])*k for i in range(3)],0)
    if o.get('old'):
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); rng=np.random.default_rng(int(t*F))
        g=(g-110)*1.05+108+rng.normal(0,5,(H,W)).astype(np.float32)
        im=np.clip(np.stack([g*.84,g*.96,g*1.05],-1),0,255).astype(np.uint8)
    return im
def text(im,t):
    for n,(k,ws) in enumerate(C):
        a=m(ws[0][1]); b=m(ws[-1][2]-1e-3); nx=m(C[n+1][1][0][1]) if n+1<len(C) else 99
        if nx-b<.25: b=nx
        if not a<=t<b: continue
        I=[wimg(w,'n',k!='n') for w,_,_ in ws]; rows=[[]]; x=0
        for g in I:
            w=(g.shape[1]-36)*.86
            if x+w>820: rows.append([]); x=0
            rows[-1].append((g,w)); x+=w
        y=(1560 if 36.8<=t<39.1 else 1620 if 20.98<=t<22.2 else 1400)-(len(rows)-1)*50
        for r in rows:
            x=W/2-sum(q[1] for q in r)/2
            for g,w in r: paste(im,g,x+w/2,y,.86,min(1,(t-a)/.08+.4)); x+=w
            y+=100
R.S=[(s[0],s[1],s[2],s[3],s[4],0,0,0,s[7]) for s in S]; T_=S
def shot_(s,t): return shot(next(q for q in T_ if q[0]==s[0]),t)
R.shot=shot_; R.text=text
def fr(i): return R.frame(i)
if __name__=="__main__":
    if sys.argv[1]=='still':
        L=[cv2.resize(fr(int(float(a)*F)),(216,384),interpolation=3) for a in sys.argv[3:]]
        while len(L)%10: L.append(np.zeros_like(L[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[i:i+10]) for i in range(0,len(L),10)]))
    else:
        a,b,f=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 12 -threads 1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {f}".split(),stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(fr(i).tobytes())
        p.stdin.close(); sys.exit(p.wait())
