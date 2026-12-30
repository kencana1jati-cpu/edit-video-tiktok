"""Versi pendek & laju. Guna: python3 bina_pendek.py <folder_kerja>
Perlu src/7553-7556.mov, src/7559.mov, src/poster.jpg, hook.mp3/json, aisyah2.mp3/json. Output HDR (HLG)."""
import json,re,subprocess,sys
W=sys.argv[1]; END=17.0
def run(*a):
    r=subprocess.run(a,capture_output=True,text=True,cwd=W)
    if r.returncode: sys.exit(r.stderr[-1500:])
# suara: (fail, mula, tamat, masa dalam video)
VO=[("hook",0,3.70,0),("aisyah2",9.72,11.66,4.7),("aisyah2",11.72,13.72,6.7),("aisyah2",13.80,18.16,9.3),("hook",3.74,6.0,13.85)]
GAPS=[(3.7,4.7),(8.7,9.35),(16.15,END)]          # lagu latar sahaja
# (masa, klip, mula, laju, zum, pusat-x, pusat-y)
SH=[(0,"7559",0,1,1.35,.3,.82),(1.4,"7559",.9,1,2.0,.3,.84),(2.6,"7559",2.0,1,1.7,.75,.76),(3.6,"7559",2.9,1.4,1.5,.45,.72),
(4.7,"7556",3,1.2,1.9,.55,.66),(5.7,"7556",6.5,1.2,2.1,.5,.66),(6.7,"7554",1.2,1,1.5,.4,.9),(7.7,"7553",5,1,1.5,.7,.88),(8.6,"7555",.2,2.5,1.15,.5,.55),
(9.3,"poster",0,1,1,0,0),(10.45,"tarikh",0,1,1,0,0),(11.35,"7554",0,1,1,.5,.5),(12.2,"7553",0,2,1.6,.5,.62),(13.0,"7555",6.5,2,1.2,.5,.7),
(13.85,"7559",.2,1,1.6,.3,.84),(15.0,"7559",2.2,1,1.5,.65,.76),(16.1,"7559",.9,1,1.8,.3,.84)]
HDR="format=gbrpf32le,zscale=pin=bt709:tin=iec61966-2-1:min=gbr:rin=pc:p=bt2020:t=arib-std-b67:m=bt2020nc:r=tv:npl=320,format=yuv420p10le"
Z="(1+0.13*exp(-9*t)+0.035*t)"
PUSH=f"scale=w='2*trunc(540*{Z})':h='2*trunc(960*{Z})':eval=frame:flags=bicubic,crop=1080:1920:'(2*trunc(540*{Z})-1080)/2':'(2*trunc(960*{Z})-1920)/2'"
ins=[];fc=[];n=len(SH)
for i,(t,c,ss,sp,z,x,y) in enumerate(SH):
    nf=round((SH[i+1][0] if i+1<n else END)*30)-round(t*30); d=nf/30
    if c in("poster","tarikh"):
        ins+=["-loop","1","-framerate","30","-t",f"{d+.1:.3f}","-i","src/poster.jpg"]
        fg="scale=1040:-2" if c=="poster" else "crop=540:400:265:20,scale=1080:-2"
        yy=300 if c=="poster" else 480
        g=f"split[a{i}][b{i}];[a{i}]scale=1920:1920,crop=1080:1920,gblur=35,eq=brightness=-0.12[c{i}];[b{i}]{fg}[d{i}];[c{i}][d{i}]overlay=(W-w)/2:{yy},{HDR}"
    else:
        ins+=["-ss",str(ss),"-t",f"{d*sp+.2:.3f}","-i",f"src/{c}.mov"]
        g=f"crop='iw/{z}':'ih/{z}':'(iw-ow)*{x}':'(ih-oh)*{y}',scale=1080:1920:flags=lanczos,format=yuv420p10le,setpts=(PTS-STARTPTS)/{sp}"
    fc.append(f"[{i}:v]{g},fps=30,setpts=PTS-STARTPTS,{PUSH},setsar=1,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={nf},setpts=PTS-STARTPTS[v{i}]")
fc.append("".join(f"[v{i}]" for i in range(n))+f"concat=n={n}:v=1[vc];[vc]ass=pendek.ass[vo]")
# sari kata
words=[]
for f,a,b,o in VO:
    al=json.load(open(f"{W}/{f}.json")); tx="".join(al["characters"])
    for m in re.finditer(r"\S+",tx):
        p,q=al["character_start_times_seconds"][m.start()],al["character_end_times_seconds"][m.end()-1]
        if m.group()[0]!="[" and p>=a-.1 and q<=b+.1: words.append((m.group(),p-a+o,min(q-a+o,END)))
def ts(t): return f"0:00:{max(t,0):05.2f}"
KUN="{\\c&H4DC4CE&}"; PUT="{\\c&HD2D2D2&}"
ass="""[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: C,Inter Black,100,&H00D2D2D2,&H00101010,&H80000000,0,1,9,3,5,60,60,0
Style: H,Inter Black,68,&H00101010,&H004DC4CE,&H004DC4CE,0,3,20,0,8,60,60,240
[Events]
Format: Layer,Start,End,Style,Text
"""
for a,b,t in[(0,4.7,"APA BENDA NI?"),(9.3,13.85,"1-5 JAN, KUALA TERENGGANU"),(13.85,END,"TEKA KAT KOMEN")]:
    ass+=f"Dialogue: 1,{ts(a)},{ts(b)},H,{t}\n"
groups=[];g=[]
for w in words:
    g.append(w)
    if len(g)==3 or re.search(r"[.!?,]$",w[0]) or len(" ".join(x[0] for x in g))>13: groups.append(g);g=[]
if g: groups.append(g)
for i,g in enumerate(groups):
    e=min(groups[i+1][0][1] if i+1<len(groups) else END,g[-1][2]+.3); y=1470 if 9.2<g[0][1]<11.3 else 780 if g[0][1]<4 or g[0][1]>13.8 or 11.3<=g[0][1]<12.2 else 1270
    lng=len(" ".join(x[0] for x in g))>15
    for k,w in enumerate(g):
        t="".join(("" if j==0 else "\\N" if lng and j==len(g)-1 else " ")+(KUN if j==k else PUT)+x[0].upper().strip(".,") for j,x in enumerate(g))
        ass+=f"Dialogue: 0,{ts(w[1])},{ts(g[k+1][1] if k+1<len(g) else e)},C,{{\\pos(520,{y})}}"+("{\\fscx125\\fscy125\\t(0,110,\\fscx100\\fscy100)}" if k==0 else "")+t+"\n"
open(f"{W}/pendek.ass","w").write(ass)
# audio
ai=[x for f in("hook","aisyah2") for x in("-i",f+".mp3")]+["-ss","0","-t","9.9","-i","src/7556.mov","-t","6.2","-i","src/7556.mov","-t","3","-i","src/7556.mov"]
af=[]
for k,(f,a,b,o) in enumerate(VO):
    af.append(f"[{n+(f!='hook')}:a]aresample=48000,aformat=channel_layouts=stereo,"+f"atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-.04:.2f}:d=0.04,adelay={int(o*1000)}:all=1[q{k}]")
# satu input tak boleh diguna dua kali tanpa asplit
cnt={0:0,1:0}; tot={0:sum(v[0]=="hook" for v in VO),1:sum(v[0]!="hook" for v in VO)}; pre=[f"[{n+j}:a]asplit={tot[j]}"+"".join(f"[u{j}_{m}]" for m in range(tot[j])) for j in(0,1)]
for k,v in enumerate(VO):
    j=int(v[0]!="hook"); af[k]=af[k].replace(f"[{n+j}:a]",f"[u{j}_{cnt[j]}]",1); cnt[j]+=1
up="+".join(f"clip((t-{a})/0.12,0,1)*clip(({b}-t)/0.12,0,1)" for a,b in GAPS)
af=pre+af+["".join(f"[q{k}]" for k in range(len(VO)))+f"amix=inputs={len(VO)}:normalize=0,apad,atrim=0:{END},volume=VOLdB[vx]",
f"[{n+2}:a:0][{n+3}:a:0]acrossfade=d=0.4[z1];[z1][{n+4}:a:0]acrossfade=d=0.3,aformat=channel_layouts=stereo,dynaudnorm=f=250:g=9:p=0.6:m=6,aresample=48000,atrim=0:{END},volume='0.36+0.6*({up})':eval=frame,afade=t=out:st={END-.15}:d=0.15[am]",
"[vx][am]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0,aresample=48000[ao]"]
r=subprocess.run(["ffmpeg","-hide_banner","-i","aisyah2.mp3","-af","ebur128","-f","null","-"],cwd=W,capture_output=True,text=True).stderr
vol=-14.5-float(re.findall(r"I:\s+(-[\d.]+) LUFS",r)[-1]); af=[x.replace("VOL",f"{vol:.1f}") for x in af]
run("ffmpeg","-v","error","-y",*ins,*ai,"-filter_complex",";".join(fc+af),"-map","[vo]","-map","[ao]","-t",str(END),"-c:v","libx265","-preset","veryfast","-crf","20","-pix_fmt","yuv420p10le","-tag:v","hvc1","-x265-params","log-level=error:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited","-color_primaries","bt2020","-color_trc","arib-std-b67","-colorspace","bt2020nc","-c:a","aac","-b:a","192k","-movflags","+faststart","tiktok_pendek.mp4")
