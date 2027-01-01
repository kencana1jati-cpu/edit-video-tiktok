"""Standalone 10 s walking clip: every photo bursts out at 2026's explosion and again as 2027 lights up.
solo.py stills OUT.jpg t... | solo.py START END OUT.mp4   (t = clip seconds)"""
import sys,subprocess,cv2,numpy as np
import journey as j
r=j.r;W,H=r.W,r.H;cv2.setNumThreads(1)
N=[n for n in r.NAMES if n[:2]!='s_']+['s_09','s_20','s_22','s_25','s_32']      # owner + wife, no close-up selfies or other people
T1=77/30;T2=5.1;g=np.random.default_rng(4);K=len(N);_c={}
def card(k):
    if k not in _c:_c[k]=cv2.copyMakeBorder(r.cover(r.raw(N[k]),360,516),13,13,13,13,cv2.BORDER_CONSTANT,value=(255,255,255)).astype(np.float32)
    return _c[k]
def put(o,k,x,y,s,th,flip,a,lit):
    i=card(k);h,w=i.shape[:2];c,q=np.cos(th)*s,np.sin(th)*s;f=.3+.7*abs(flip)
    M=np.float32([[c*f,-q,x-(c*f*w/2-q*h/2)],[q*f,c,y-(q*f*w/2+c*h/2)]])
    R=np.hypot(w,h)*s/2+3;x0,x1=int(max(0,x-R)),int(min(W,x+R));y0,y1=int(max(0,y-R)),int(min(H,y+R))
    if x1-x0<2 or y1-y0<2:return
    M[0,2]-=x0;M[1,2]-=y0;sz=(x1-x0,y1-y0);fl=cv2.INTER_AREA if s<.5 else cv2.INTER_LINEAR
    A=cv2.warpAffine(np.full((h,w),a,np.float32),M,sz,flags=cv2.INTER_LINEAR)[...,None];I=cv2.warpAffine(i,M,sz,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-A)+I*np.float32([.80,.93,1.06])*lit*A
# wave 1: fan out of the blast, hang, then sail past the lens
a1=np.linspace(-.20,1.20,K)+g.uniform(-.02,.02,K);g.shuffle(a1);a1*=np.pi;sp=g.uniform(.6,1.4,K);d1=np.sort(g.uniform(0,.75,K))[::-1];ro=g.uniform(-1,1,K)
def wave1(o,t):
    for k in range(K):
        v=t-T1-.08-d1[k]
        if v<=0 or v>2.3:continue
        p=1-np.exp(-v*3.6);u=max(0,v-.8);R=(240+sp[k]*(480*p+110*v))*(1+.9*u*u);s=(.12+.48*p+.08*v)*(.75+.35*sp[k])*(1+.6*u*u)
        put(o,k,W/2+np.cos(a1[k])*R*.92,800-np.sin(a1[k])*R*1.12+50*v*v,s,ro[k]*.8+v*ro[k]*.8,np.cos(ro[k]*3+v*ro[k]*2.6),min(1,v/.06)*(1-j.ease((v-1.6)/.6)),.92+.5*np.exp(-v*4))
# wave 2: fountain up from 2027, then flutter down either side of him
C=[N.index(n) for n in('avenue','palace','autumn','garden','mirror','wall','decker','smile','wave','city')]   # the two of them go in front
o2=np.array([k for k in g.permutation(K) if k not in C]+C[::-1]);z=np.linspace(.24,.56,K)
side=np.where(np.arange(K)%2,1,-1);U=lambda q:np.random.default_rng(q).permutation(K)/K;tx=(130+420*U(1))*(.8+.35*z/.56)+60;d2=.9*U(2);top=70+680*U(3)
def wave2(o,t):
    for n in range(K):
        v=t-T2-d2[n]
        if v<=0:continue
        p=1-np.exp(-v*2.6);x=W/2+side[n]*(130+(tx[n]-130)*p)+22*np.sin(v*2.2+n)*p;y=760+(top[n]-760)*p+(150+330*z[n])*max(0,v-.55)**1.55
        put(o,o2[n],x,y,z[n]*(.25+.75*p),ro[n]*.7+.28*np.sin(v*1.9+n),np.cos(.9*np.sin(v*1.6+n*1.7)),min(1,v/.08),.9+.45*np.exp(-v*3))
def frame(i):
    t=i/30;c=cv2.imread(f'work2/clip/{min(i,299):04d}.jpg').astype(np.float32);x=t-T1;y=t-T2
    if x>=0:
        zz=1+.10*np.exp(-x*3.2)+.012*x+(.045*np.exp(-y*4) if y>=0 else 0);k=20*np.exp(-x*3.6)+(9*np.exp(-y*5) if y>=0 else 0)
        c=cv2.warpAffine(c,np.float32([[zz,0,W/2*(1-zz)+k*np.sin(x*71)],[0,zz,820*(1-zz)+k*np.cos(x*83)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
        if x<.5:
            q=np.exp(-x*7);b=sum(cv2.warpAffine(c,cv2.getRotationMatrix2D((W/2,800),0,1+.035*n),(W,H)) for n in range(1,6))/5;c=c*(1-.6*q)+b*.6*q
    o=np.clip(c,0,255);wave1(o,t);wave2(o,t)
    o=j.embers(o,t+49.433,.5*j.ease(t/.6) if x<0 else np.exp(-x*.35)+.25)
    if x>=0:o=o+np.float32([60,150,235])*.55*np.exp(-x*9)
    if y>=0:o=o+np.float32([40,110,180])*.30*np.exp(-y*7)
    return np.clip(o,0,255).astype(np.uint8)
if sys.argv[1]=='stills':
    cv2.imwrite(sys.argv[2],np.hstack([cv2.resize(frame(round(float(t)*30)),(360,640),interpolation=cv2.INTER_AREA) for t in sys.argv[3:]]))
else:
    a,b=int(sys.argv[1]),int(sys.argv[2]);p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p -threads 1 {sys.argv[3]}'.split(),stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(frame(i).tobytes())
    p.stdin.close();sys.exit(p.wait())
