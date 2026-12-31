import cv2,numpy as np,glob,os
from concurrent.futures import ThreadPoolExecutor as T
S='in/src.bin'
def grab(a):
    n,t=a; c=cv2.VideoCapture(S); c.set(cv2.CAP_PROP_POS_FRAMES,round(t*30)); ok,f=c.read(); return n,f
full=dict(avenue=2.03,selfie=1.93,beach=20.77,hug=39.2,garden=40.4,wall=42.35,bus=43.2,castle=45,wave=48.8,smile=50,palace1=52.8,mirror=54.75,palace=57.6,plaza=58.8,parents=60.6,street=62.8,walk=64.2,church=68.3,road=56.7,cafe=52.35,table=66.2)
cards=dict(sea=(23.1,95,250,620,1030),jetski=(30,105,340,625,945),stairs=(28,105,340,625,945),park=(35.5,105,340,625,945),city=(108.6,130,330,605,790),trail=(105,130,330,605,770),autumn=(73.5,175,390,540,890),rose=(107.2,135,340,600,790),food=(110.2,135,340,600,790))
os.makedirs('work/full',exist_ok=True)
with T(4) as p:
    for n,f in p.map(grab,full.items()): cv2.imwrite(f'work/full/{n}.png',f); cv2.imwrite(f'work/tiles/f_{n}.png',f)
    for n,f in p.map(grab,[(k,v[0]) for k,v in cards.items()]):
        _,x0,y0,x1,y1=cards[n]; cv2.imwrite(f'work/tiles/c_{n}.png',f[y0:y1,x0:x1])
    # photo stack: upright top-card interior
    prev=None;k=0
    for n,f in p.map(grab,[(i,13.4+i*.0667) for i in range(60)]):
        c=f[400:760,245:475]
        if prev is None or np.abs(c.astype(int)-prev).mean()>25: cv2.imwrite(f'work/tiles/s_{k:02d}.png',c);k+=1;prev=c.astype(int)
def sheet(fs,out,cols):
    ims=[]
    for f in fs:
        i=cv2.imread(f);h,w=i.shape[:2]
        tw=min(w,int(h*9/16));th=min(h,int(w*16/9));i=i[(h-th)//2:(h+th)//2,(w-tw)//2:(w+tw)//2]
        i=cv2.resize(i,(180,320));cv2.putText(i,os.path.basename(f)[:-4],(4,20),0,.55,(0,0,255),2);ims.append(i)
    while len(ims)%cols: ims.append(np.zeros((320,180,3),np.uint8))
    cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]))
sheet(sorted(glob.glob('work/tiles/*.png')),'tiles.jpg',11)
