"""extra place-matched stills for journey.py (crops are fractions of the 720x1280 recap frame)"""
import cv2,numpy as np
def g(t):
    c=cv2.VideoCapture('in/src.bin');c.set(1,round(t*30));return c.read()[1]
C=dict(labuan=(82.6,.085,.005,.61,.53),pink=(83.4,.005,.01,.535,.53),macau=(82.6,.625,.0,.995,.365),hk=(94.5,.395,.625,.995,.895),jetty=(22.05,.12,.185,.88,.82),decker=(70.75,0,0,1,1))
for n,(t,a,b,c,d) in C.items():
    f=g(t);cv2.imwrite(f'work/tiles/c_{n}.png',f[int(b*1280):int(d*1280),int(a*720):int(c*720)])
# low-res / landscape shots: framed card over a blurred fill instead of a mushy full-screen crop
for n in('hk','city','trail','macau','autumn'):
    i=cv2.imread(f'work/tiles/c_{n}.png');h,w=i.shape[:2]
    s=max(1080/w,1920/h);b=cv2.resize(i,None,fx=s,fy=s);y,x=(b.shape[0]-1920)//2,(b.shape[1]-1080)//2
    b=(cv2.GaussianBlur(b[y:y+1920,x:x+1080],(0,0),38)*.6).astype(np.uint8)
    s=min(940/w,1250/h);k=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4);k=cv2.copyMakeBorder(k,14,14,14,14,cv2.BORDER_CONSTANT,value=(255,255,255))
    y,x=(1920-k.shape[0])//2,(1080-k.shape[1])//2;b[y:y+k.shape[0],x:x+k.shape[1]]=k;cv2.imwrite(f'work/tiles/k_{n}.png',b)
