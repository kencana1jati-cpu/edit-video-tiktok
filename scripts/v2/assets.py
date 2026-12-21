import numpy as np, math
from PIL import Image
L='../logos/'
M=np.array([[0.6274,0.3293,0.0433],[0.0691,0.9195,0.0114],[0.0164,0.0880,0.8956]])
def hlg(rgba):
    a=rgba[...,3:4];c=rgba[...,:3].astype(np.float32)/255
    lin=np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
    lin=np.clip(lin@M.T,0,1)*0.2647
    A,B,C=0.17883277,0.28466892,0.55991073
    e=np.where(lin<=1/12,np.sqrt(3*lin),A*np.log(np.maximum(12*lin-B,1e-6))+C)
    return np.concatenate([np.clip(e*255+0.5,0,255).astype(np.uint8),a],-1)
def load(f,box=None):
    im=Image.open(L+f).convert('RGBA')
    if box: im=im.crop(box)
    return im.crop(im.getbbox())
def fitw(im,w):return im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
def fith(im,h):return im.resize((round(im.width*h/im.height),h),Image.LANCZOS)
def back(x):  # easeOutBack 0..1
    c1=1.70158;c3=c1+1;x=min(max(x,0),1);return 1+c3*(x-1)**3+c1*(x-1)**2
def render(name,base,W,H,n,fn):
    out=open(name,'wb')
    for i in range(n):
        t=i/30;s,rot,dx,dy,al=fn(t)
        fr=Image.new('RGBA',(W,H),(0,0,0,0))
        if s>0.01 and al>0.01:
            im=base.resize((max(1,round(base.width*s)),max(1,round(base.height*s))),Image.LANCZOS)
            if rot: im=im.rotate(rot,resample=Image.BICUBIC,expand=True)
            if al<1:
                arr=np.array(im);arr[...,3]=(arr[...,3]*al).astype(np.uint8);im=Image.fromarray(arr)
            fr.alpha_composite(im,(round(W/2-im.width/2+dx),round(H/2-im.height/2+dy)))
        out.write(hlg(np.array(fr)).tobytes())
    out.close();print(name,W,H,n)
# A) intro sting: text logo, white KEMPEN
lg=fitw(load('02.png'),880)
def fA(t):
    if t<0.35: s=0.2+0.8*back(t/0.35)
    elif t<1.55: s=1+0.02*math.sin((t-0.35)*5)
    else: s=1+0.25*(t-1.55)/0.25
    al=1 if t<1.55 else max(0,1-(t-1.55)/0.25)
    rot=-4*(1-min(t/0.35,1))
    return s,rot,0,0,al
render('sting.raw',lg,1000,640,54,fA)
# B) mascot (cut from logo 04)
ms=fith(load('04.png',(60,0,1820,2034)),400)
def fB(t):
    if t<0.35: dx=-460+460*back(t/0.35)
    elif t<1.85: dx=0
    else: dx=-460*min(1,(t-1.85)/0.3)**2
    rot=6*math.sin(t*9)*(1 if 0.3<t<1.9 else 0)
    return 1,rot,dx,0,1
render('mascot.raw',ms,460,460,66,fB)
# C) end card logo with mascot
le=fitw(load('04.png'),980)
def fC(t):
    s=0.3+0.7*back(t/0.4) if t<0.4 else 1+0.015*math.sin((t-0.4)*4)
    return s,0,0,6*math.sin(t*3) if t>0.4 else 0,1
render('endlogo.raw',le,1040,560,135,fC)
