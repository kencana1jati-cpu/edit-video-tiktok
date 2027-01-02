"""Bina video promo. Guna: build.py <src_dir> <font_dir> <work_dir> <out.mp4> [--stills | --audio]"""
import subprocess,sys,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SRC,FD,WK,OUT=sys.argv[1:5]; W,H,FPS=1080,1920,30
def find(n): return next(os.path.join(r,n) for r,_,f in os.walk(FD) if n in f)
LIL,POP,POX=find('LilitaOne_400Regular.ttf'),find('Poppins_700Bold.ttf'),find('Poppins_800ExtraBold.ttf')
YEL,WHT,NAVY,PINK,TEAL,PUR=(255,214,10),(255,255,255),(12,26,84),(240,40,120),(0,160,170),(96,28,140)
# (klip, mula dlm klip, tempoh, kelajuan)
CUTS=[(7689,0,2,.8),(7563,1.6,1,1),(7678,4.9,1.5,1),(7690,.6,1,1.5),(7677,.3,1.5,1),
 (7679,4.3,1,1),(7680,.6,1,1),(7685,0,.5,1),(7686,4.6,.75,1),(7682,.3,.75,1),(7681,.2,.75,1),(7683,.3,1,1),(7684,3.6,1.25,1.5),
 (7688,1.6,2,.8),(7687,6.5,.5,.7),(7687,27.6,1.5,1),
 (7561,5,1.5,1),(7563,2.9,1.5,1.2),(7561,9.8,1,1),
 (7679,4.4,4,.8),(7678,5.2,4,.7),
 (7689,1.2,4,.5)]
TOT=sum(c[2] for c in CUTS); print('tempoh',TOT); assert TOT==34
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.5,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
def cut(i):
    n,ss,d,sp=CUTS[i]; o=f'{WK}/c{i:02d}.mp4'; t0=sum(c[2] for c in CUTS[:i]); nf=int((t0+d)*FPS+.5)-int(t0*FPS+.5)
    key=o+'.key'; k=repr((CUTS[i],nf))
    if os.path.exists(key) and open(key).read()==k: return o
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-ss',str(ss),'-i',f'{SRC}/IMG_{n}.MOV','-an','-vf',
      f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},{TM},scale={W}:{H}",'-frames:v',str(nf),'-c:v','libx264','-preset','veryfast','-crf','12',o],check=True)
    c=int(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',o],capture_output=True,text=True).stdout)
    assert c==nf,(CUTS[i],c,nf)
    open(key,'w').write(k); return o
with ThreadPoolExecutor(4) as e: files=list(e.map(cut,range(len(CUTS))))
# ---------- sprite ----------
def text(s,font,size,fill,stroke=0,sc=NAVY,maxw=900):
    while True:
        F=ImageFont.truetype(font,size); b=F.getbbox(s,stroke_width=stroke)
        if b[2]-b[0]<=maxw: break
        size-=2
    p=24; im=Image.new('RGBA',(b[2]-b[0]+2*p,b[3]-b[1]+2*p)); q=(p-b[0],p-b[1])
    sh=Image.new('RGBA',im.size); ImageDraw.Draw(sh).text((q[0],q[1]+8),s,font=F,fill=(0,0,0,150),stroke_width=stroke,stroke_fill=(0,0,0,150))
    im=sh.filter(ImageFilter.GaussianBlur(6)); ImageDraw.Draw(im).text(q,s,font=F,fill=fill,stroke_width=stroke,stroke_fill=sc); return im
def pill(s,bg,fg=WHT,size=50,font=POP,maxw=860):
    while True:
        F=ImageFont.truetype(font,size); w=F.getlength(s)
        if w<=maxw-80: break
        size-=2
    h=int(size*1.75); im=Image.new('RGBA',(int(w)+80,h)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,im.width-1,h-1),h//2,fill=bg); d.text((im.width/2,h/2),s,font=F,fill=fg,anchor='mm'); return im
def row(a,b,col):
    w,h=850,150; im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,h-1),30,fill=(255,255,255,245)); d.rounded_rectangle((0,0,290,h-1),30,fill=col); d.rectangle((250,0,290,h),fill=col)
    for s,x,mw,f,c in((a,145,255,LIL,WHT),(b,570,510,POX,NAVY)):
        z=56
        while ImageFont.truetype(f,z).getlength(s)>mw: z-=1
        d.text((x,h/2),s,font=ImageFont.truetype(f,z),fill=c,anchor='mm')
    return im
P=Image.open(f'{SRC}/poster.jpg').convert('RGB')
def card(box,w):
    c=P.crop(box); c=c.resize((w,int(c.height*w/c.width)),Image.LANCZOS).convert('RGBA')
    m=Image.new('L',c.size); ImageDraw.Draw(m).rounded_rectangle((0,0,c.width-1,c.height-1),40,fill=255); c.putalpha(m); return c
def logo(): return card((27,148,214,302),420)
def title(): return card((290,8,805,404),850)
E=[]  # sprite,cx,cy,mula,tamat,anim
def add(im,cy,a,b,an='pop',cx=520): E.append((im,cx,cy,a,b,an))
add(text('TERENGGANU',LIL,170,YEL,12),400,.0,3,'pop0'); add(text('TENGAH MERIAH!',LIL,120,WHT,11),550,.25,3); add(pill('SAMPAI 5 JANUARI JE!',PINK),690,.75,3)
add(text('KARNIVAL',LIL,130,WHT,11),330,3,7); add(text('TRULY TERENGGANU',LIL,112,YEL,11),460,3.25,7)
add(pill('1 – 5 JANUARI 2027',PINK,size=56),600,4,7); add(pill('Dataran Shahbandar, Kuala Terengganu',NAVY,size=42),710,5.25,7)
add(text('LAPAR? JOM SERBU!',LIL,110,YEL,11),330,7,14)
for i,(s,a,b) in enumerate([('Food Hunter',7.25,9),('Kerang gasi',9,9.5),('Shawarma',9.5,10.25),('Buah potong',10.25,11),('Gummy viral',11,11.75),('Gula-gula viral',11.75,12.75),('Jeruk pun ada!',12.75,14)]): add(pill(s,[PINK,TEAL,PUR][i%3],size=62,font=POX),470,a,b)
add(text('RANCANG CUTI',LIL,120,WHT,11),330,14,18); add(text('TERUS DI SINI',LIL,120,YEL,11),465,14.25,18)
for s,a,b,c in(('Pulau & pantai',14.5,16,TEAL),('Kenyir Geopark',16,16.5,PUR),('Pelancongan Islam',16.5,18,PINK)): add(pill(s,c,size=58,font=POX),610,a,b)
add(text('SENI BUDAYA',LIL,135,YEL,12),330,18,22); add(text('yang memukau!',LIL,100,WHT,10),460,18.5,22)
add(logo(),330,22,30); add(text('166 ACARA',LIL,165,YEL,12),610,22.25,30); add(text('SEPANJANG TAHUN 2027',LIL,78,WHT,9),735,22.5,30)
for i,(a,b,c) in enumerate([('FEB','Pelita Raya',PINK),('APR – MEI','Candat Sotong',TEAL),('30 APR – 1 MEI','Terengganu Marathon',PUR),('SEPT','Karnival Pantai',(232,110,0))]): add(row(a,b,c),880+i*172,(25,25.75,26.75,28)[i],30,'slide')
add(title(),560,30,34.1); add(text('JOM DATANG!',LIL,150,YEL,12),1010,30.5,34.1); add(pill('Ajak family, ajak geng',PINK,size=54),1150,31,34.1)
add(pill('Ikuti: Truly Terengganu',NAVY,size=46),1265,31.5,34.1); add(text('*Tertakluk pada perubahan',POP,30,WHT,3),1365,31.5,34.1)
DIM=[(22,30,.55),(30,34.1,.5)]
def comp(fr,t,fi):
    for a,b,k in DIM:
        if a<=t<b:
            s=Image.fromarray(fr).resize((W//8,H//8)).filter(ImageFilter.GaussianBlur(3)).resize((W,H),Image.BILINEAR); fr=(np.asarray(s)*k+np.array([0,8,26])*(1-k)).astype('uint8')
    im=Image.fromarray(fr)
    for sp,cx,cy,a,b,an in E:
        if not a-1e-6<=t<b-1e-6: continue
        u=min(1,(t-a+1/FPS)/.27); s=1;dx=0;op=min(1,u*2.2)
        if an=='pop': c=1.9; s=1+(c+1)*(u-1)**3+c*(u-1)**2; s=.55+.45*s
        elif an=='slide': dx=-700*(1-u)**3
        else: op=1; s=1+.12*(1-u)**2
        g=sp if abs(s-1)<1e-3 else sp.resize((max(1,int(sp.width*s)),max(1,int(sp.height*s))),Image.BILINEAR)
        m=g.getchannel('A'); m=m if op>=1 else m.point(lambda v:int(v*op))
        im.paste(g.convert('RGB'),(int(cx+dx-g.width/2),int(cy-g.height/2)),m)
    return im
open(f'{WK}/l.txt','w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in files))
NF=round(TOT*FPS)
if '--stills' in sys.argv:
    subprocess.run(f"ffmpeg -v error -y -f concat -safe 0 -i {WK}/l.txt -c copy {WK}/base.mp4",shell=True,check=True)
    ts=[0,1.8,2.6,5.5,7.5,8.5,9.5,10.5,11.5,12.5,13.5,15.3,16.6,17.6,19.2,21.6,27.5,33]
    sh=Image.new('RGB',(9*300,2*534))
    for i,t in enumerate(ts):
        r=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f'{WK}/base.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        sh.paste(comp(np.frombuffer(r,'uint8').reshape(H,W,3),t,0).resize((300,534)),(i%9*300,i//9*534))
    sh.save(f'{WK}/stills.jpg'); sys.exit()
# render 4 bahagian serentak
def part(k):
    a,b=NF*k//4,NF*(k+1)//4
    d=subprocess.Popen(['ffmpeg','-v','error','-f','concat','-safe','0','-i',f'{WK}/l.txt','-vf',f'trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-preset','fast','-crf','19','-maxrate','14M','-bufsize','20M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{WK}/p{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b): e.stdin.write(comp(np.frombuffer(d.stdout.read(W*H*3),'uint8').reshape(H,W,3),i/FPS,i).tobytes())
    e.stdin.close(); d.stdout.close(); assert e.wait()==0; d.wait()
from multiprocessing import Process
ps=[Process(target=part,args=(k,)) for k in range(0 if '--audio' in sys.argv else 4)]; [p.start() for p in ps]; [p.join() for p in ps]; assert all(p.exitcode==0 for p in ps)
open(f'{WK}/p.txt','w').write(''.join(f"file '{os.path.abspath(WK)}/p{k}.mp4'\n" for k in range(4)))
# suara: (mula, tamat dlm vo.mp3, letak pada video, tempo); muzik direndahkan bila suara bercakap
VO=[(0,1.9,.2,1),(1.98,6.25,2.5,1),(6.38,14.24,6.85,1.05),(14.4,19.08,14.4,1.05),(19.25,22.05,18.95,1),(22.14,29.3,22.05,1),(29.45,32.75,30.15,1)]
fc=''.join(f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-.04:.3f}:d=0.04,atempo={k},adelay={int(t*1000)}:all=1[v{i}];" for i,(a,b,t,k) in enumerate(VO))
fc+=''.join(f'[v{i}]' for i in range(len(VO)))+f"amix={len(VO)}:normalize=0,aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.6,apad=whole_dur={TOT},asplit[vo][key];"
fc+="[0:a]aresample=48000,volume=-7dB[m];[m][key]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[md];[vo]aformat=channel_layouts=stereo,volume=3dB[vs];[vs][md]amix=2:normalize=0"
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{WK}/music.wav','-i',f'{WK}/vo.mp3','-filter_complex',fc+f',atrim=0:{TOT}[o]','-map','[o]','-c:a','pcm_f32le',f'{WK}/mix.wav'],check=True)
import re
lo=subprocess.run(['ffmpeg','-hide_banner','-i',f'{WK}/mix.wav','-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
g=-14-float(re.findall(r'I:\s+(-?[\d.]+) LUFS',lo)[-1])
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{WK}/p.txt','-i',f'{WK}/mix.wav','-c:v','copy','-af',f'volume={g}dB,alimiter=limit=0.8:level=false','-ar','48000','-c:a','aac','-b:a','192k','-t',str(TOT),'-movflags','+faststart',OUT],check=True)
