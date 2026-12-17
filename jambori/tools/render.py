#!/usr/bin/env python3
"""TIJ100 jamboree vlog — HDR (10-bit HLG / BT.2020) end to end, 720p source -> 1080x1920.
 1) watermark in-paint on the whole source (source time) -> lossless FFV1 10-bit intermediate
 2) re-cut to tools/edl.json over the untouched narration, push-ins, upscale, sharpen, captions,
    voice clean-up + ducked original score + 3 whooshes -> HEVC Main10 HLG
Usage: python3 tools/render.py src.mov subs.ass score.wav sfx_dir out.mp4"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, ASS, SCORE, SFX, OUT = sys.argv[1:6]
edl = json.load(open(os.path.join(HERE, "edl.json"))); DUR = edl["dur"]
WORK = os.path.join(HERE, "..", ".work"); os.makedirs(WORK, exist_ok=True)
CLEAN = os.path.join(WORK, "clean.mkv")
def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: raise SystemExit(" ".join(c)[:400] + "\n" + r.stderr[-3000:])

# 1) CapCut mark: icon x40-83/y42-80 for the whole clip, wordmark x80-218 while t<3.3 (720p source coords).
if not os.path.exists(CLEAN): run(["ffmpeg","-hide_banner","-y","-i",SRC,"-filter_complex",
     "[0:v]format=yuv420p10le,split[b][p];"
     "[p]crop=280:130:0:0,format=yuv420p,"
     "delogo=x=36:y=36:w=52:h=48:enable='gte(t,3.3)',"
     "delogo=x=36:y=34:w=190:h=52:enable='lt(t,3.3)',format=yuv420p10le[f];[b][f]overlay=0:0[v]",
     "-map","[v]","-an","-c:v","ffv1","-level","3","-pix_fmt","yuv420p10le",CLEAN])

# 2) picture: one input per shot (FFV1 is intra-only, so -ss is frame exact)
shots = edl["shots"]; ins = []; g = []
for i, s in enumerate(shots):
    a, b = s["src"]; oa, ob = s["out"]
    ins += ["-ss", f"{a:.3f}", "-t", f"{ob-oa:.3f}", "-i", CLEAN]
    g.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=30,trim=end_frame={round((ob-oa)*30)}[s{i}]")
g.append("".join(f"[s{i}]" for i in range(len(shots))) + f"concat=n={len(shots)}:v=1:a=0[cat]")
# punch-in on the hook, then a slow consistent push-in inside every shot
push = "+".join(f"between(t,{s['out'][0]},{s['out'][1]})*0.035*(t-{s['out'][0]})/{s['out'][1]-s['out'][0]:.3f}" for s in shots)
Z = f"1+0.10*pow(max(0,1-t/0.45),2)+{push}"
g.append(f"[cat]scale=w='trunc(1080*({Z})/2)*2':h=-2:eval=frame:flags=lanczos,crop=1080:1920:(iw-ow)/2:(ih-oh)/2,setsar=1,"
         f"cas=strength=0.45,hue=s=1.08,ass='{ASS}':fontsdir=/usr/share/fonts/opentype/inter,format=yuv420p10le[v]")
# audio: narration exactly as recorded (cleaned), score ducked under it, three soft whooshes
n = len(shots); a0 = n; a1 = n + 1
ins += ["-i", SRC, "-i", SCORE, "-i", f"{SFX}/whoosh-short.mp3", "-i", f"{SFX}/whoosh-cinematic.mp3", "-i", f"{SFX}/whoosh.mp3"]
g.append(f"[{a0}:a]aresample=48000,highpass=f=80,afftdn=nf=-30:nr=5:tn=1,equalizer=f=250:t=q:w=1.2:g=-2,"
         f"equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160:makeup=2,"
         f"loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,apad=whole_dur={DUR},asplit=2[vo][key]")
g.append(f"[{a1}:a]aresample=48000,volume=-12dB,volume='if(gte(t,39.6),2.4,1)':eval=frame[mus]")
g.append("[mus][key]sidechaincompress=threshold=0.035:ratio=5:attack=25:release=450[musd]")
for k, (t, v) in enumerate([(2.25, -17), (20.55, -20), (37.9, -20)]):
    g.append(f"[{a1+1+k}:a]aresample=48000,volume={v}dB,adelay={int(t*1000)}|{int(t*1000)}[x{k}]")
g.append(f"[vo][musd][x0][x1][x2]amix=inputs=5:normalize=0:duration=first,atrim=0:{DUR},"
         f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.87:level=false[a]")
script = os.path.join(WORK, "graph.txt"); open(script, "w").write(";\n".join(g))
run(["ffmpeg","-hide_banner","-y",*ins,"-filter_complex_script",script,"-map","[v]","-map","[a]",
     "-c:v","libx265","-preset","slow","-crf","17","-pix_fmt","yuv420p10le","-profile:v","main10",
     "-x265-params","colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:keyint=60:log-level=error",
     "-color_primaries","bt2020","-color_trc","arib-std-b67","-colorspace","bt2020nc","-color_range","tv","-tag:v","hvc1",
     "-c:a","aac","-b:a","192k","-t",str(DUR),"-movflags","+faststart",OUT])
print("done:", OUT)
