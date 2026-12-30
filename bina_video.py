"""Guna: python3 bina_video.py <folder_kerja> <nama suara, cth. hadi>
Folder kerja perlu ada src/7553-7556.mov, src/7559.mov, src/poster.jpg, <suara>.mp3 dan <suara>.json."""
import json,re,subprocess,sys
W,V=sys.argv[1:3]; DRY='--masa' in sys.argv; TEMPO=1.0; GAP=.3
def run(*a): return subprocess.run(a,check=True,capture_output=True,text=True,cwd=W)
dur=float(run("ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",V+".mp3").stdout)
log=run("ffmpeg","-hide_banner","-i",V+".mp3","-af","silencedetect=-35dB:d=0.25","-f","null","-").stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",log)]
en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",log)]
keep=[];c=0
for a,b in zip(st,en+[dur]):
    if a>c: keep.append((c,a+GAP/2))
    c=b-GAP/2
if c<dur-.15: keep.append((c,dur))
def m(t):
    o=0
    for a,b in keep:
        if t<=a: return o/TEMPO
        if t<=b: return (o+t-a)/TEMPO
        o+=b-a
    return o/TEMPO
sel="+".join(f"between(t,{a:.3f},{b:.3f})" for a,b in keep)
run("ffmpeg","-v","error","-y","-i",V+".mp3","-af",f"aselect='{sel}',asetpts=N/SR/TB,atempo={TEMPO},loudnorm=I=-15:TP=-1.5,aresample=48000",V+"_vo.wav")
total=float(run("ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",V+"_vo.wav").stdout)
# perkataan + masa
al=json.load(open(f"{W}/{V}.json")); ch=al["characters"]; txt="".join(ch)
words=[]; tagspans=[x.span() for x in re.finditer(r"\[[^\]]*\]",txt)]
for w in re.finditer(r"\S+",txt):
    if any(a<=w.start()<b for a,b in tagspans): continue
    words.append((w.group(),m(al["character_start_times_seconds"][w.start()]),m(al["character_end_times_seconds"][w.end()-1])))
def at(s): return next(t for w,t,_ in words if w.startswith(s))
# ruang tanpa voiceover: bunyi latar sahaja (sebelum perkataan, saat)
JEDA=[("Pentas",1.0),("Satu",1.8)]; OUTRO=2.0
cuts=[(at(w)-.08,g) for w,g in JEDA]; gaps=[]; f=[]; c=0; off=0
for k,(t,g) in enumerate(cuts+[(total,OUTRO)]):
    f.append(f"[0:a]atrim={c:.3f}:{t:.3f},asetpts=PTS-STARTPTS,apad=pad_dur={g}[s{k}]")
    gaps.append((t+off,t+off+g)); off+=g; c=t
run("ffmpeg","-v","error","-y","-i",V+"_vo.wav","-filter_complex",";".join(f)+";"+"".join(f"[s{k}]" for k in range(len(f)))+f"concat=n={len(f)}:v=0:a=1[o]","-map","[o]",V+"_voj.wav")
def sh(t): return t+sum(g for x,g in cuts if t>=x)
words=[(w,sh(a),sh(b)) for w,a,b in words]; vend=total; total+=off
# lagu/bunyi latar asal: (klip, mula, tempoh) dipilih supaya bahagian lagu yang kuat jatuh pada JEDA
LATAR=[(7556,0,9.9),(7555,0,2.4),(7554,0,8.5),(7553,0,6.3),(7556,1.2,8.7)]
ff=[f"[{k}:a:0]aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[l{k}]" for k in range(len(LATAR))]; prev="l0"
for k in range(1,len(LATAR)): ff.append(f"[{prev}][l{k}]acrossfade=d=0.5[m{k}]"); prev=f"m{k}"
run("ffmpeg","-v","error","-y",*sum((["-ss",str(a),"-t",str(d),"-i",f"src/{c}.mov"] for c,a,d in LATAR),[]),"-filter_complex",
 ";".join(ff)+f";[{prev}]loudnorm=I=-16:TP=-1.5,aresample=48000[o]","-map","[o]","latar.wav")
# (sumber, mula, zum, pusat-x, pusat-y) bermula pada masa t
P=None
shots=[(0,"7559",0,1.3,.3,.8),(at("sebelum"),"7554",0,1,.5,.5),(at("Pentas"),"7555",.2,1.15,.5,.55),(at("Penari"),"7556",3,1.9,.55,.66),
(at("Gendang?"),"7554",1.4,1.35,.45,.85),(at("Satu"),"poster",0,1,.5,.5),(at("Hari"),"7553",0,1.25,.5,.6),
(at("demonstrasi"),"7559",2.6,1.5,.45,.72),(at("sampailah"),"7553",3.6,1.2,.6,.7),(at("So"),"7555",6,1.1,.5,.65),(gaps[-1][0],"7556",0,1.9,.55,.66)]
if DRY: print(round(total,2),[(round(a,2),round(b,2)) for a,b in gaps],[(round(x[0],2),x[1]) for x in shots]); sys.exit()
ins=[];fc=[];n=len(shots)
for i,(t,s,ss,z,x,y) in enumerate(shots):
    f0=round(t*30); f1=round((shots[i+1][0] if i+1<n else total)*30); d=(f1-f0)/30
    if s=="poster":
        ins+=["-loop","1","-framerate","30","-t",f"{d:.4f}","-i","src/poster.jpg"]
        fc.append(f"[{i}:v]split[a][b];[a]scale=1920:1920,crop=1080:1920,gblur=35,eq=brightness=-0.12[bg];[b]scale=1040:-2[p];[bg][p]overlay=(W-w)/2:'300-24*min(t/0.25,1)',fps=30,setsar=1,format=gbrpf32le,zscale=pin=bt709:tin=iec61966-2-1:min=gbr:rin=pc:p=bt2020:t=arib-std-b67:m=bt2020nc:r=tv:npl=320,format=yuv420p10le,trim=end_frame={f1-f0},setpts=PTS-STARTPTS[v{i}]")
    else:
        ins+=["-ss",str(ss),"-t",f"{d+.2:.4f}","-i",f"src/{s}.mov"]
        fc.append(f"[{i}:v]crop='iw/{z}':'ih/{z}':'(iw-ow)*{x}':'(ih-oh)*{y}',scale=1080:1920:flags=lanczos,format=yuv420p10le,fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=2,trim=end_frame={f1-f0},setpts=PTS-STARTPTS[v{i}]")
fc.append("".join(f"[v{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0[vc]")
# sari kata: 1-3 perkataan
def ts(t): return f"0:{int(t//60):02}:{t%60:05.2f}"
ass="""[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: C,Inter Black,88,&H00D2D2D2,&H00101010,&H80000000,0,1,8,3,5,110,150,0
Style: H,Inter Black,66,&H00101010,&H004DC4CE,&H004DC4CE,0,3,20,0,8,110,150,240
[Events]
Format: Layer,Start,End,Style,Text
"""
ass+=f"Dialogue: 1,{ts(0)},{ts(at('Pentas'))},H,2 HARI SEBELUM KARNIVAL\n"
groups=[];g=[]
for w in words:
    g.append(w)
    if len(g)==3 or re.search(r"[.!?,]$",w[0]) or len(" ".join(x[0] for x in g))>15: groups.append(g);g=[]
if g: groups.append(g)
for i,g in enumerate(groups):
    e=min(groups[i+1][0][1] if i+1<len(groups) else total, g[-1][2]+.35)
    y=1480 if at("Satu")-.01<=g[0][1]<at("Hari") else (740 if g[0][1]<at("Pentas") else 1270)
    long=len(' '.join(x[0] for x in g))>16
    for k,w in enumerate(g):   # perkataan aktif = kuning
        a=w[1]; b=g[k+1][1] if k+1<len(g) else e
        t="".join(("" if j==0 else "\\N" if long and j==len(g)-1 else " ")+("{\\c&H4DC4CE&}" if j==k else "{\\c&HD2D2D2&}")+x[0].upper().strip(".,") for j,x in enumerate(g))
        pop="{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}" if k==0 else ""
        ass+=f"Dialogue: 0,{ts(a)},{ts(b)},C,{{\\pos(520,{y})}}{pop}{t}\n"
open(f"{W}/{V}.ass","w").write(ass)
fc.append(f"[vc]ass={V}.ass[vo]")
up="+".join(f"clip((t-{a:.2f})/0.25,0,1)*clip(({b:.2f}-t)/0.25,0,1)" for a,b in gaps[:-1])+f"+clip((t-{gaps[-1][0]:.2f})/0.25,0,1)"
fc.append(f"[{n}:a]aformat=channel_layouts=stereo,apad,atrim=0:{total:.3f}[vx];[{n+1}:a]atrim=0:{total:.3f},volume='0.32+0.58*({up})':eval=frame,afade=t=out:st={total-.5:.2f}:d=0.5[am];[vx][am]amix=inputs=2:normalize=0,volume=1.1,alimiter=limit=0.84:level=0,aresample=48000[ao]")
run("ffmpeg","-v","error","-y",*ins,"-i",V+"_voj.wav","-i","latar.wav","-filter_complex",";".join(fc),"-map","[vo]","-map","[ao]","-t",f"{total:.3f}","-c:v","libx265","-preset","veryfast","-crf","20","-pix_fmt","yuv420p10le","-tag:v","hvc1","-x265-params","log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited","-c:a","aac","-b:a","192k","-movflags","+faststart","-color_primaries","bt2020","-color_trc","arib-std-b67","-colorspace","bt2020nc",f"tiktok_{V}.mp4")
print(V,round(total,2),"ruang latar",[(round(a,2),round(b,2)) for a,b in gaps],[(round(s[0],2),s[1]) for s in shots])
