"""Clean the corner logo off the owner's own generated clip and dump frames to work2/clip."""
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
c=cv2.VideoCapture('in3/c.mov');F=[]
while (q:=c.read())[0]:F.append(q[1])
# logo box: rebuild the dark sky by blending from the rows above/below and columns either side
Y0,Y1,X0,X1=16,96,12,258
def do(k):
    f=F[k].astype(np.float32);e=cv2.morphologyEx(F[k][:150,:320],cv2.MORPH_OPEN,np.ones((13,13),np.uint8)).astype(np.float32);bl=lambda s:cv2.GaussianBlur(s.astype(np.float32),(0,0),22)
    up=bl(e[Y0-8:Y0,X0:X1].mean(0,keepdims=True));dn=bl(e[Y1:Y1+8,X0:X1].mean(0,keepdims=True))
    lf=bl(e[Y0:Y1,X0-8:X0].mean(1,keepdims=True));rt=bl(e[Y0:Y1,X1:X1+8].mean(1,keepdims=True))
    h,w=Y1-Y0,X1-X0;v=((np.arange(h)+.5)/h)[:,None,None];u=((np.arange(w)+.5)/w)[None,:,None]
    wv=1/(np.minimum(v,1-v)*h+1);wu=1/(np.minimum(u,1-u)*w+1)
    fill=((up*(1-v)+dn*v)*wv+(lf*(1-u)+rt*u)*wu)/(wv+wu)
    fill+=np.random.default_rng(k).normal(0,.3,(h,w,1));f[Y0:Y1,X0:X1]=fill
    F[k]=np.clip(f+.5,0,255).astype(np.uint8);cv2.imwrite(f'work2/clip/{k:04d}.jpg',F[k],[1,98])
with ThreadPoolExecutor(4) as p:list(p.map(do,range(len(F))))
L=np.array([f[500:1000].mean() for f in F]);k=np.argmax(np.diff(L));print('explosion frame',k+1,L[60:90].round(0))
cv2.imwrite('clean.jpg',np.vstack([np.clip((F[k][:260,:540]/255.)**.5*330,0,255).astype(np.uint8) for k in(0,110,150,290)]))
