import sys,subprocess,cv2,numpy as np
sys.path.insert(0,'..')
import render as R
from render import *
CUT=[(3.36,5.10),(7.05,7.33),(15.14,15.42),(24.34,24.60),(42.96,43.20),(43.92,44.40)]
def m(t): return t-sum(min(max(t-a,0),b-a) for a,b in CUT)
DUR=46.6
S=[(0,3.36,'7216',5.6,7.3,(550,1000,1.0),(550,1000,1.12),{}),
(3.36,7.1,'7212',0,3.1,(540,960,1.0),(540,960,1.03),{}),
(7.1,9.95,'7213',.6,3.2,(540,960,1.0),(540,960,1.05),{}),
(9.95,13.25,'7212',7.5,7.501,(480,760,1.9),(460,745,2.05),{}),
(13.25,15.1,'7215',.1,1.1,(540,1000,1.05),(540,1000,1.1),{}),
(15.1,17.05,'7216',0,1.1,(560,1000,1.05),(560,1000,1.12),{}),
(17.05,22.05,'7216',5.2,7.35,None,None,dict(tilt=1)),
(22.05,24.0,'7215',4.7,5.9,(540,1000,1.05),(560,1000,1.12),{}),
(24.0,26.0,'7216',1.3,2.7,(600,950,1.15),(600,900,1.3),{}),
(26.0,29.15,'7216',3.9,5.2,(540,850,1.45),(540,830,1.6),{}),
(29.15,31.95,'7213',3.0,4.7,(540,1100,1.05),(540,1150,1.12),{}),
(31.95,35.8,'7216',5.4,7.3,(550,1050,1.35),(550,1080,1.5),{}),
(35.8,38.1,'7213',4.9,6.6,(540,1050,1.05),(540,1050,1.1),{}),
(38.1,40.45,'7215',1.2,2.9,(540,1200,1.15),(540,1250,1.25),{}),
(40.45,42.35,'7212',12.7,14.3,(540,900,1.05),(540,900,1.1),{}),
(42.35,DUR,'7216',2.9,5.6,(550,1000,1.12),(550,1000,1.0),dict(xf=.3))]
KY=[(17.05,1330),(17.75,1330),(18.5,930),(19.0,930),(19.7,800),(22.05,790)]
def ease(t):
    for (a,x),(b,y) in zip(KY,KY[1:]):
        if t<=b: q=(t-a)/(b-a); return x+(y-x)*q*q*(3-2*q)
    return KY[-1][1]
def shot(s,t):
    t0,t1,c,s0,s1,a,b,o=s; u=min(max((t-t0)/(t1-t0),0),1); k=.35*u+.65*u*u*(3-2*u); im=src(c,s0+(s1-s0)*u,True)
    if o.get('tilt'): return cam(im,550,ease(t),1.65,0)
    return cam(im,*[a[i]+(b[i]-a[i])*k for i in range(3)],0)
C=[('n',0,1.46,'Spanish latte selalunya manis.'),('n',1.48,3.36,'Yang ni aku uji'),('h',2.68,3.36,'TIGA BENDA'),
('n',5.12,7.05,'Ni Sip, dekat Terengganu.'),('n',7.55,9.1,'Luar bangunan lama.'),('n',9.16,10.42,'Tapi dalam konkrit,'),('n',10.42,12.0,'lampu neon ungu.'),
('n',12.28,13.5,'Kat cermin dia tulis,'),('h',13.56,15.3,'“We serve matcha and coffee.”'),('n',15.5,16.2,'Berani.'),('n',16.26,17.3,'Jom kita test.'),
('n',17.5,19.3,'Ujian satu, aku tengok dekat rupa.'),('n',19.44,20.2,'Susu dekat bawah,'),('n',20.22,21.4,'kopi dekat tengah,'),('n',21.5,22.5,'foam dekat atas.'),('h',22.62,23.14,'Cantik.'),('h',23.14,24.3,'LULUS ujian satu.'),
('n',24.62,26.26,'Okay, ujian dua, aku rasa.'),('n',26.9,28.3,'Sedut sekali.'),('n',28.44,29.9,'Fuhh, rasa lemak tu ada'),('h',29.9,31.6,'dan SEDAP.'),
('n',31.84,33.95,'And then, ujian ketiga aku,'),('h',33.95,34.58,'MANIS.'),('n',34.6,36.9,'Yang ni aku minta Spanish latte'),('h',36.9,38.3,'terpaling KURANG MANIS.'),
('n',38.32,39.6,'Dan dia boleh bagi'),('n',39.6,41.24,'Spanish latte yang'),('h',41.24,42.95,'paling kurang manis.'),('n',43.2,45.6,'So, korang team mana?'),
('h',45.84,47.2,'Team KURANG MANIS'),('h',47.2,48.55,'atau team MANIS?'),('n',48.58,50.5,'Cuba komen.')]
P=[(3.5,7.0,'Sip, Terengganu',1),(15.25,20.9,'UJIAN 1/3: RUPA',0),(20.9,22.05,'RUPA: LULUS',0),(22.15,29.1,'UJIAN 2/3: RASA',0),(29.3,40.4,'UJIAN 3/3: MANIS',0)]
@lru_cache(9)
def pill(s,pin):
    f=font('P',44); x=88 if pin else 44; w=int(f.getlength(s))+x+44; im=Image.new('RGBA',(w,96),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,95),48,fill=(255,255,255,240))
    if pin: d.ellipse((32,20,68,56),fill=(225,30,40,255)); d.polygon([(34,46),(66,46),(50,78)],fill=(225,30,40,255)); d.ellipse((43,31,57,45),fill=(255,255,255,255))
    d.text((x,14),s,font=f,fill=(20,16,16,255)); return np.array(im)[...,[2,1,0,3]]
def text(im,t):
    for n,(k,a,b,s) in enumerate(C):
        a=m(a); b=m(b); 
        if n+1<len(C) and m(C[n+1][1])-b<.25: b=m(C[n+1][1])
        if not a<=t<b: continue
        rows=[[]]; x=0
        for w in s.split():
            g=wimg(w,'n',k=='h'); q=(g.shape[1]-36)*.86
            if x+q>820: rows.append([]); x=0
            rows[-1].append((g,q)); x+=q
        y=1550-(len(rows)-1)*50
        for r in rows:
            x=W/2-sum(q for _,q in r)/2
            for g,q in r: paste(im,g,x+q/2,y,.86,min(1,(t-a)/.08+.4)); x+=q
            y+=100
    for a,b,s,p in P:
        if a<=t<b: paste(im,pill(s,p),W/2,330,1,min((t-a)/.2,1))
def fr(i):
    t=i/F+1e-5; k=next(j for j,s in enumerate(S) if s[0]<=t<s[1]); s=S[k]; im=shot(s,t); x=s[7].get('xf',0)
    if x and t-s[0]<x: q=(t-s[0])/x; im=cv2.addWeighted(shot(S[k-1],s[0]-1e-3),1-q,im,q,0)
    im=im.copy(); text(im,t); return im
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
