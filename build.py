"""Bina video promosi TikTok rumah sewa. Letak IMG_7473.MOV & IMG_7475.MOV dalam raw/, kemudian:
  python3 build.py         -> HDR (HLG BT.2020 10-bit, macam fail iPhone asal)
  python3 build.py --sdr   -> SDR (sandaran)
  tambah --ijam untuk suara lelaki (asal: Kasih, wanita)
Perlu: ffmpeg (libx265, vidstab), numpy, opencv-python-headless"""
import json, subprocess, wave, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HDR='--sdr' not in sys.argv
VOICE='ijam' if '--ijam' in sys.argv else 'kasih'
os_work=f'work_{VOICE}'
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs(os_work, exist_ok=True)
FPS=30; A,B='7473','7475'; SR=44100
FIX={'Uniza':'UniSZA'}

# ---------- suara (sekali rakam, tak diubah kelajuan) & masa setiap perkataan ----------
T0=0.1; al=json.load(open(f'vo/{VOICE}.json')); words=[]; cur=''; s=None
for c,a,b in zip(al['characters'],al['character_start_times_seconds'],al['character_end_times_seconds']):
    if c.isspace():
        if cur: words.append((FIX.get(cur,cur),T0+s,T0+e)); cur=''; s=None
    else:
        if s is None: s=a
        cur+=c; e=b
if cur: words.append((FIX.get(cur,cur),T0+s,T0+e))
lines=[]; k=0
for l in json.load(open('vo/lines.json')):
    n=len(l.split()); lines.append((words[k][1] if k else 0,words[k:k+n])); k+=n
t=words[-1][2]
END=t+1.3
def at(l,word): return next(w[1] for w in lines[l][1] if w[0].lower().startswith(word))
L=[l[0] for l in lines]

# ---------- senarai shot: (mula di timeline, klip, sumber mula, sumber tamat) ----------
d2=(L[3]-L[2])/4; h=(L[2]-L[1])/3; d6=(L[7]-L[6])/3
shots=[(0,A,24.4,26.4),(at(0,'umt')-.1,B,5.6,8.4),
 (L[1],A,59.7,60.7),(L[1]+h,A,51.2,52.2),(L[1]+2*h,A,64.4,65.4),
 *[(L[2]+k*d2,A,*r) for k,r in enumerate(((5.9,9.0),(14.2,15.9),(24.5,26.5),(40.7,42.6)))],
 (L[3],A,20.8,22.9),(at(3,'laptop')-.1,A,7.0,9.2),
 (L[4],B,16.7,18.2),(at(4,'meja')-.25,A,44.9,46.7),(at(4,'masak')-.4,A,59.5,61.7),
 (at(4,'blender')-.1,A,50.6,52.3),(at(4,'rice')-.1,A,52.6,54.2),
 (L[5],A,63.4,66.6),
 (L[6],A,76.0,77.9),(L[6]+d6,A,80.9,82.9),(L[6]+2*d6,A,85.2,87.6),
 (L[7],A,6.9,9.5)]
SH=[]
for i,s in enumerate(shots):
    f0=round(s[0]*FPS); f1=round((shots[i+1][0] if i+1<len(shots) else END)*FPS)
    assert f1>f0,(i,s); SH.append((i,f1-f0,s[1],s[2],round(min((s[3]-s[2])*FPS/(f1-f0),1.15),3)))
TM="zscale=t=linear:npl=230,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
def run(c): 
    p=subprocess.run(c,capture_output=True,text=True)
    if p.returncode: raise SystemExit(' '.join(c)+p.stderr[-1500:])
def shot(x):
    i,n,src,ss,sp=x; o=f'{os_work}/s{i:02d}'; key=repr(x)
    if os.path.exists(o+'.key') and open(o+'.key').read()==key: return   # guna semula shot yang tak berubah
    last=i==len(SH)-1
    base=['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(n/FPS*sp+.15),'-i',f'raw/IMG_{src}.MOV','-map','0:v:0','-an']
    run(base+['-vf',f'{TM},vidstabdetect=shakiness=6:result={o}.trf','-f','null','-'])
    vf=(f"{TM},vidstabtransform=input={o}.trf:smoothing=15:zoom=3:optzoom=1,setpts=(PTS-STARTPTS)/{sp},fps={FPS},"
        f"eq=saturation=0.88:contrast=1.04,unsharp=5:5:0.5,"
        f"scale=w='trunc(1080*(1+0.05*min(n/{n},1))/2)*2':h=-2:eval=frame,crop=1080:1920,tpad=stop_mode=clone:stop_duration=2")
    if last: vf+=",gblur=sigma=14,eq=brightness=-0.28"
    run(base+['-vf',vf+',setsar=1','-frames:v',str(n),'-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',o+'.mp4'])
    open(o+'.key','w').write(key)

# HDR: penstabilan + zoom dalam 16-bit, tanpa tonemap
def shot_hdr(x):
    import cv2; cv2.setNumThreads(1)
    i,n,src,ss,sp=x; o=f'{os_work}/h{i:02d}'; key=repr(x); last=i==len(SH)-1
    if os.path.exists(o+'.key') and open(o+'.key').read()==key: return
    inp=['ffmpeg','-v','error','-ss',str(ss),'-t',str(n/FPS*sp+.15),'-i',f'raw/IMG_{src}.MOV','-map','0:v:0','-an']
    tm=f'setpts=(PTS-STARTPTS)/{sp},fps={FPS},tpad=stop_mode=clone:stop_duration=2'
    W,H=1080,1920; w,h=360,640
    raw=subprocess.run(inp+['-vf',tm+f',scale={w}:{h},format=gray','-frames:v',str(n),'-f','rawvideo','-'],capture_output=True,check=True).stdout
    G=np.frombuffer(raw,np.uint8).reshape(-1,h,w); T=[np.zeros(3)]
    for a,b in zip(G,G[1:]):
        d=np.zeros(3); p=cv2.goodFeaturesToTrack(a,300,.01,8)
        if p is not None and len(p)>8:
            q,st,_=cv2.calcOpticalFlowPyrLK(a,b,p,None); k=st.ravel()==1
            if k.sum()>8:
                M,_=cv2.estimateAffinePartial2D(p[k],q[k])
                if M is not None:
                    c=M@np.array([w/2,h/2,1])-np.array([w/2,h/2]); d=np.array([c[0]*3,c[1]*3,np.arctan2(M[1,0],M[0,0])])
        T.append(T[-1]+d)
    T=np.array(T); r=np.arange(-30,31); g=np.exp(-r*r/(2*9.**2)); g/=g.sum()
    P=np.pad(T,((30,30),(0,0)),mode='reflect',reflect_type='odd') if len(T)>31 else np.pad(T,((30,30),(0,0)),mode='edge')
    D=np.stack([np.convolve(P[:,j],g,'valid') for j in range(3)],1)-T
    dec=subprocess.Popen(inp+['-vf',tm+',scale=1080:1920:in_color_matrix=bt2020:in_range=tv:flags=lanczos,format=rgb48le','-frames:v',str(n),'-f','rawvideo','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s','1080x1920','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt2020:out_range=tv,format=yuv420p10le','-c:v','libx264','-crf','10','-preset','veryfast',*TAGS,o+'.mp4'],stdin=subprocess.PIPE)
    for k in range(n):
        f=np.frombuffer(dec.stdout.read(W*H*6),'<u2').reshape(H,W,3)
        z=1.07+.04*k/n; mx,my=(z-1)*W/2*.8,(z-1)*H/2*.8
        a=float(np.clip(D[k,2],-.012,.012)); dx=float(np.clip(D[k,0],-mx,mx)); dy=float(np.clip(D[k,1],-my,my))
        M=cv2.getRotationMatrix2D((W/2,H/2),-np.degrees(a),z); M[0,2]+=dx; M[1,2]+=dy
        f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        if last: f=(cv2.GaussianBlur(f,(0,0),14)*.5).astype('<u2')
        enc.stdin.write(f.astype('<u2').tobytes())
    enc.stdin.close()
    if enc.wait() or dec.wait(): raise SystemExit(f'shot {i} gagal')
    open(o+'.key','w').write(key)
TAGS=['-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc','-color_range','tv']
def hlg(rgb):
    """sRGB -> isyarat HLG BT.2020 dengan putih grafik pada ~88%, dinaikkan sebab dinding dalam klip memang terang"""
    c=np.array(rgb)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    c=np.array([[.6274,.3293,.0433],[.0691,.9195,.0114],[.0164,.0880,.8956]])@c*.52
    v=np.where(c<=1/12,np.sqrt(3*c),.17883277*np.log(np.maximum(12*c-.28466892,1e-6))+.55991073)
    return [int(round(float(q)*255)) for q in v]

# ---------- kapsyen & grafik (ASS) ----------
def ts(x): x=max(x,0); return f"{int(x//3600)}:{int(x//60%60):02d}:{x%60:05.2f}"
ev=[]
def add(a,b,st,txt,layer=1): ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},{st},,0,0,0,,{txt}")
for li,(s,ws) in enumerate(lines[:7]):
    groups=[]; g=[]
    for w in ws:
        g.append(w)
        if len(g)==3 or w[0][-1] in ',.?!' or sum(len(q[0]) for q in g)>13: groups.append(g); g=[]
    if g: groups.append(g)
    for gi,g in enumerate(groups):
        ge=groups[gi+1][0][1] if gi+1<len(groups) else (L[li+1] if li<7 else END)
        for k,w in enumerate(g):
            e=g[k+1][1] if k+1<len(g) else ge
            txt='  '.join(('{\\c&H00E1FF&}' if j==k else '{\\c&HFFFFFF&}')+q[0].rstrip('.,').upper() for j,q in enumerate(g))
            pop='{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}' if k==0 else ''
            add(w[1],e,'Cap','{\\pos(540,1330)}'+pop+txt)
P='{\\an8\\pos(540,250)\\fscx70\\fscy70\\t(0,110,\\fscx100\\fscy100)}'
add(0,L[2],'Pill','{\\an8\\pos(540,250)}RUMAH SEWA PELAJAR')
add(0,L[2],'Sub','{\\an8\\pos(540,372)}UniSZA  •  UMT')
for k in range(4): add(L[2]+k*d2,L[2]+(k+1)*d2,'Pill',P+f'BILIK {k+1}'); 
add(L[2],L[3],'Sub','{\\an8\\pos(540,372)}2 katil  •  kipas  •  blind')
add(L[3],L[4],'Pill',P+'BANYAK PLUG')
add(L[4],L[5],'Pill',P+'DAPUR LENGKAP')
add(L[5],L[6],'Pill',P+'MESIN BASUH')
for k,x in enumerate(('TANDAS + MANDI','BILIK MANDI','TANDAS')): add(L[6]+k*d6,L[6]+(k+1)*d6,'Pill',P+x)
def pop(d,y): return '{\\an5\\pos(540,%d)\\alpha&HFF&\\t(%d,%d,\\alpha&H00&)\\fscx80\\fscy80\\t(%d,%d,\\fscx100\\fscy100)}'%(y,d,d+120,d,d+160)
for d,y,st,x in ((0,560,'Big','4 BILIK • 8 KATIL'),(200,700,'List','Dapur lengkap + mesin basuh'),(350,785,'List','3 bilik air / tandas'),(500,870,'List','Untuk pelajar UniSZA & UMT'),(800,1060,'CTA','MESEJ SEKARANG'),(1100,1190,'List','Sebelum orang lain ambil!')):
    add(L[7],END,st,pop(d,y)+x,2)
open(os_work+'/cap.ass','w').write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,Inter Black,84,&HFFFFFF,&HFFFFFF,&H141414,&H80000000,0,0,0,0,100,100,1,0,1,7,3,5,60,60,0,1
Style: Pill,Inter Black,62,&H141414,&H141414,&H00E1FF,&H00E1FF,0,0,0,0,100,100,0,0,3,20,0,8,60,60,0,1
Style: Sub,Inter Black,54,&HFFFFFF,&HFFFFFF,&H141414,&H141414,0,0,0,0,100,100,0,0,1,6,2,8,60,60,0,1
Style: Big,Inter Black,92,&H00E1FF,&HFFFFFF,&H141414,&H80000000,0,0,0,0,100,100,-1,0,1,7,3,5,60,60,0,1
Style: List,Inter Black,52,&HFFFFFF,&HFFFFFF,&H141414,&H80000000,0,0,0,0,100,100,0,0,1,5,2,5,60,60,0,1
Style: CTA,Inter Black,84,&H141414,&H141414,&H00E1FF,&H00E1FF,0,0,0,0,100,100,0,0,3,28,0,5,60,60,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""+'\n'.join(ev)+'\n')
if HDR:
    a=open(os_work+'/cap.ass').read()
    for old in ('FFFFFF','00E1FF','141414'):
        b,g,r_=(int(old[q:q+2],16) for q in (0,2,4)); R_,G_,B_=hlg((r_,g,b)); a=a.replace(old,f'<{B_:02X}{G_:02X}{R_:02X}>')
    open(os_work+'/cap.ass','w').write(a.replace('<','').replace('>',''))

# ---------- muzik asli (disintesis, bebas hak cipta) ----------
def music():
    N=int(END*SR); out=np.zeros(N+SR*3); rng=np.random.default_rng(1); bt=60/112
    def put(x,s,g):
        i=int(s*SR); out[i:i+len(x)]+=(x*g)[:max(0,len(out)-i)]
    def env(d,k): x=np.arange(int(d*SR))/SR; return x,np.exp(-x*k)
    m=lambda n:440*2**((n-69)/12)
    def pl(n,d=.9):
        x,e=env(d,6); f=m(n); return (np.sin(2*np.pi*f*x)+.45*np.sin(4*np.pi*f*x)*np.exp(-x*9)+.2*np.sin(6*np.pi*f*x)*np.exp(-x*14))*e
    x,e=env(.3,14); kick=np.sin(2*np.pi*(48*x+9*(1-np.exp(-x*28))))*e
    x,e=env(.16,28); nz=rng.standard_normal(len(x)); clap=np.diff(nz,prepend=0)*e
    x,e=env(.05,90); hat=np.diff(np.diff(rng.standard_normal(len(x)),prepend=0),prepend=0)*e
    ch=[(48,[64,67,71,74]),(45,[64,67,69,72]),(41,[65,69,72,76]),(43,[62,67,71,74])]
    for b in range(int(END/bt)+1):
        root,c=ch[(b//4)%4]; s=b*bt
        put(kick,s,.75)
        if b%2: put(clap,s,.13)
        put(hat,s+bt/2,.07); put(hat,s+bt*.75,.03)
        xx,ee=env(bt*.9,3); put(np.tanh(1.6*np.sin(2*np.pi*m(root-12+12)*xx))*ee*np.minimum(xx*200,1),s+(bt/2 if b%4==3 else 0),.26)
        for q,o in enumerate((0,.5,.75) if b%2 else (0,.5)): put(pl(c[(b*2+q)%4]+(12 if (b+q)%3==0 else 0)),s+o*bt,.15)
        if b%4==0:
            xx=np.arange(int(4*bt*SR))/SR; pad=sum(np.sin(2*np.pi*m(n-12)*xx)+np.sin(2*np.pi*m(n-12)*1.004*xx) for n in c)
            put(pad*np.minimum(xx*4,1)*np.minimum((xx[-1]-xx)*8,1),s,.018)
    out=out[:N]; out[-int(.7*SR):]*=np.linspace(1,0,int(.7*SR)); out/=abs(out).max()*1.1
    w=wave.open(os_work+'/music.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes()); w.close()

if __name__=='__main__':
    music()
    with ThreadPoolExecutor(4) as ex: list(ex.map(shot_hdr if HDR else shot,SH))
    open(os_work+'/list.txt','w').write(''.join(f"file '{'h' if HDR else 's'}{i:02d}.mp4'\n" for i in range(len(SH))))
    if HDR:
        OUT=f'output/promo_rumah_sewa_{VOICE}_HDR.mp4'
        VENC=['-c:v','libx265','-crf','18','-preset','fast','-tag:v','hvc1',*TAGS,'-x265-params','log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1']
    else:
        OUT=f'output/promo_rumah_sewa_{VOICE}_SDR.mp4'
        VENC=['-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
    cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',os_work+'/list.txt','-i',os_work+'/music.wav']
    fc='[0:v]scale=in_color_matrix=bt2020:in_range=tv,format=gbrp10le,ass='+os_work+'/cap.ass,scale=out_color_matrix=bt2020:out_range=tv,format=yuv420p10le[v];' if HDR else '[0:v]ass='+os_work+'/cap.ass[v];'
    cmd+=['-i',f'vo/{VOICE}.mp3']; fc+=f'[2:a]highpass=f=70,adelay={int(T0*1000)}:all=1,apad=whole_dur={END},asplit[vo][sc];[1:a]volume=0.5[mm];[mm][sc]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=250[m];[vo][m]amix=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]'
    run(cmd+['-filter_complex',fc,'-map','[v]','-map','[a]','-t',f'{sum(s[1] for s in SH)/FPS}',*VENC,'-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart',OUT])
    print('siap',END,[(i,n,ss,sp) for i,n,_,ss,sp in SH])
