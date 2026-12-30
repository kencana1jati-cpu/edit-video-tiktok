"""Guna: python3 bina_video.py <folder_kerja> <nama suara, cth. hadi>
Folder kerja perlu ada src/755[3-6].mov, src/poster.jpg, <suara>.mp3 dan <suara>.json."""
import json,re,subprocess,sys
W,V=sys.argv[1:3]; TEMPO=1.0; GAP=.3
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
total=float(run("ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",V+"_vo.wav").stdout)+.5
# perkataan + masa
al=json.load(open(f"{W}/{V}.json")); ch=al["characters"]; txt="".join(ch)
words=[]; tagspans=[x.span() for x in re.finditer(r"\[[^\]]*\]",txt)]
for w in re.finditer(r"\S+",txt):
    if any(a<=w.start()<b for a,b in tagspans): continue
    words.append((w.group(),m(al["character_start_times_seconds"][w.start()]),m(al["character_end_times_seconds"][w.end()-1])))
def at(s): return next(t for w,t,_ in words if w.startswith(s))
# (sumber, mula, zum, pusat-x, pusat-y) bermula pada masa t
P=None
shots=[(0,"7554",0,1,.5,.5),(at("Pentas"),"7555",.2,1.15,.5,.55),(at("Penari"),"7556",3,1.9,.55,.66),
(at("Gendang?"),"7554",1.4,1.35,.45,.85),(at("Satu"),"poster",0,1,.5,.5),(at("Hari"),"7553",0,1.25,.5,.6),
(at("demonstrasi"),"7556",6,1.8,.55,.68),(at("sampailah"),"7553",3.6,1.2,.6,.7),(at("So"),"7555",6,1.1,.5,.65)]
ins=[];fc=[];n=len(shots)
for i,(t,s,ss,z,x,y) in enumerate(shots):
    f0=round(t*30); f1=round((shots[i+1][0] if i+1<n else total)*30); d=(f1-f0)/30
    if s=="poster":
        ins+=["-loop","1","-framerate","30","-t",f"{d:.4f}","-i","src/poster.jpg"]
        fc.append(f"[{i}:v]split[a][b];[a]scale=1920:1920,crop=1080:1920,gblur=35,eq=brightness=-0.12[bg];[b]scale=1040:-2[p];[bg][p]overlay=(W-w)/2:'300-24*min(t/0.25,1)',fps=30,setsar=1,format=yuv420p,trim=end_frame={f1-f0},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.4f}[a{i}]")
    else:
        ins+=["-ss",str(ss),"-t",f"{d+.2:.4f}","-i",f"src/{s}.mov"]
        fc.append(f"[{i}:v]crop='iw/{z}':'ih/{z}':'(iw-ow)*{x}':'(ih-oh)*{y}',zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=2,zscale=t=bt709:m=bt709:r=tv:d=error_diffusion,format=yuv420p,scale=1080:1920:flags=lanczos,eq=contrast=1.08:saturation=1.08:gamma=1.12,unsharp=5:5:0.4,fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=2,trim=end_frame={f1-f0},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{d:.4f},afade=t=in:d=0.06,afade=t=out:st={d-.08:.3f}:d=0.08[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[vc][amb]")
# sari kata: 1-3 perkataan
def ts(t): return f"0:{int(t//60):02}:{t%60:05.2f}"
ass="""[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: C,Inter Black,88,&H00FFFFFF,&H00101010,&H80000000,0,1,8,3,5,110,150,0
Style: H,Inter Black,66,&H00101010,&H0000D7FF,&H0000D7FF,0,3,20,0,8,110,150,240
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
    y=1480 if at("Satu")-.01<=g[0][1]<at("Hari") else (740 if g[0][1]<.85 else 1270)
    long=len(' '.join(x[0] for x in g))>16
    for k,w in enumerate(g):   # perkataan aktif = kuning
        a=w[1]; b=g[k+1][1] if k+1<len(g) else e
        t="".join(("" if j==0 else "\\N" if long and j==len(g)-1 else " ")+("{\\c&H00D7FF&}" if j==k else "{\\c&HFFFFFF&}")+x[0].upper().strip(".,") for j,x in enumerate(g))
        pop="{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}" if k==0 else ""
        ass+=f"Dialogue: 0,{ts(a)},{ts(b)},C,{{\\pos(520,{y})}}{pop}{t}\n"
open(f"{W}/{V}.ass","w").write(ass)
fc.append(f"[vc]ass={V}.ass[vo]")
fc.append(f"[{n}:a]aformat=channel_layouts=stereo,apad,atrim=0:{total:.3f},asplit[vx][sc];[amb]volume=0.22[am];[am][sc]sidechaincompress=threshold=0.03:ratio=5:release=300[ad];[vx][ad]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[ao]")
run("ffmpeg","-v","error","-y",*ins,"-i",V+"_vo.wav","-filter_complex",";".join(fc),"-map","[vo]","-map","[ao]","-t",f"{total:.3f}","-c:v","libx264","-preset","veryfast","-crf","19","-maxrate","12M","-bufsize","20M","-c:a","aac","-b:a","192k","-movflags","+faststart","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",f"tiktok_{V}.mp4")
print(V,round(total,2),[(round(s[0],2),s[1]) for s in shots])
