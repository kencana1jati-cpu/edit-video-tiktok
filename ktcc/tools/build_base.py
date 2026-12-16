#!/usr/bin/env python3
"""Cut, tone-map (iPhone HLG -> SDR BT.709), stabilise, re-time, grade and upscale
every shot in tools/edl.json, then join them into one 1080x1920 picture track.
Usage: python3 tools/build_base.py /path/src.mov out.mp4 [only,these,ids]"""
import json, os, subprocess, sys, math
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
edl = json.load(open(os.path.join(HERE, "edl.json"))); FPS = edl["fps"]
SRC, OUTF = sys.argv[1], sys.argv[2]
WORK = os.path.join(HERE, "..", ".work"); os.makedirs(WORK, exist_ok=True)
TONEMAP = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,"
           "zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
# Natural coastal grade: denser sky, cleaner blue-grey water, true greens, no crushed blacks.
GRADE = ("eq=contrast=1.07:brightness=-0.02:saturation=1.16:gamma=0.97,"
         "colorbalance=rs=-0.02:bs=0.035:rm=-0.01:bm=0.02:rh=-0.01:bh=0.03,"
         "curves=master='0/0.02 0.25/0.22 0.6/0.6 0.88/0.86 1/0.95',vibrance=intensity=0.12")
SCALE = "scale=1080:1920:flags=lanczos,unsharp=5:5:0.7:5:5:0.0"
TAGS = ["-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709"]

def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(" ".join(c) + "\n" + r.stderr[-2500:])

def build(s):
    a, b = s["src"]; oa, ob = s["out"]; out_dur = ob - oa
    speed = (b - a) / out_dur
    pad = 0.5; t0 = max(0.0, a - pad); lead = a - t0
    pre = os.path.join(WORK, f"{s['id']}_pre.mp4"); dst = os.path.join(WORK, f"{s['id']}.mp4")
    # 1) tone-map + trim to an intermediate (with handles for stabilisation)
    run(["ffmpeg","-hide_banner","-y","-ss",f"{t0}","-t",f"{b-a+2*pad}","-i",SRC,"-vf",TONEMAP,
         "-an","-c:v","libx264","-preset","fast","-crf","12",*TAGS,pre])
    f = []
    # every shot is stabilised: tripod = locked-off (static framing), walk = heavy smoothing
    # of walking bob, pan = lighter smoothing that keeps the intended camera move
    mode = s.get("stab", "walk"); trf = os.path.join(WORK, f"{s['id']}.trf")
    if mode == "none":  # already steady in the source (locked-off sea shots): water motion fools the tracker
        f.append("null")
    else:
      det = "vidstabdetect=shakiness=10:accuracy=15:stepsize=6" 
      run(["ffmpeg","-hide_banner","-y","-i",pre,"-vf",f"{det}:result={trf}","-f","null","-"])
      smooth = {"walk": 40, "pan": 22}[mode]
      f.append(f"vidstabtransform=input={trf}:interpol=bicubic:optzoom=1:maxshift=56:maxangle=0.05:crop=black:smoothing={smooth}")
    f.append(f"trim=start={lead}:duration={b-a},setpts=PTS-STARTPTS")
    f += [GRADE, SCALE]
    if speed < 0.97:
        f.append(f"setpts=PTS*{1/speed:.5f}")
        f.append(f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    elif speed > 1.03:
        f.append(f"setpts=PTS/{speed:.5f}")
    f.append(f"fps={FPS},format=yuv420p")
    n = round(out_dur * FPS)
    run(["ffmpeg","-hide_banner","-y","-i",pre,"-vf",",".join(f),"-frames:v",str(n),"-an",
         "-c:v","libx264","-preset","slow","-crf","14",*TAGS,dst])
    got = int(subprocess.run(["ffprobe","-v","error","-count_frames","-select_streams","v","-show_entries",
          "stream=nb_read_frames","-of","csv=p=0",dst],capture_output=True,text=True).stdout.strip())
    if got < n:  # hold the last frame if a shot runs short
        tmp = dst + ".tmp.mp4"
        run(["ffmpeg","-hide_banner","-y","-i",dst,"-vf",f"tpad=stop_mode=clone:stop={n-got}","-frames:v",str(n),
             "-c:v","libx264","-preset","slow","-crf","14",*TAGS,tmp]); os.replace(tmp, dst)
    return s["id"], speed, n

ONLY = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
with ThreadPoolExecutor(4) as ex:
    for sid, sp, n in ex.map(build, [s for s in edl['shots'] if not ONLY or s['id'] in ONLY]): print(f"{sid}: speed {sp:.2f}x, {n} frames", flush=True)
lst = os.path.join(WORK, "concat.txt")
open(lst, "w").write("".join(f"file '{os.path.abspath(os.path.join(WORK, s['id'] + '.mp4'))}'\n" for s in edl["shots"]))
run(["ffmpeg","-hide_banner","-y","-f","concat","-safe","0","-i",lst,"-c:v","libx264","-preset","slow","-crf","14",
     "-g","15","-bf","0","-movflags","+faststart",*TAGS,OUTF])
print("base:", OUTF)
