#!/usr/bin/env python3
"""Cut, blur, stabilise, reframe, grade and retime every shot in edl.json
into assets/clips/<id>.mp4 (1080x1920, 30 fps, H.264, no audio).
Usage: python3 tools/prep_clips.py <source.mp4> [ids...]"""
import json, subprocess, sys, os, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = sys.argv[1]
ONLY = set(sys.argv[2:])
edl = json.load(open(os.path.join(HERE, "edl.json")))
OUT = os.path.join(ROOT, "assets", "clips"); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(ROOT, ".work"); os.makedirs(TMP, exist_ok=True)

# Premium corporate grade: deep but natural contrast, cooler shadows, clean highlights.
LOOKS = {
  "in":  "eq=contrast=1.06:brightness=-0.015:saturation=1.03:gamma=0.97,"
         "colorbalance=rs=-0.03:gs=-0.005:bs=0.045:rm=0.0:bm=0.01:rh=0.015:bh=-0.01,"
         "curves=master='0/0.015 0.22/0.19 0.55/0.55 0.85/0.86 1/0.955'",
  "out": "eq=contrast=1.10:brightness=-0.02:saturation=1.05:gamma=0.96,"
         "colorbalance=rs=-0.035:gs=-0.01:bs=0.05:rh=0.02:gh=0.005:bh=-0.015,"
         "curves=master='0/0.02 0.2/0.16 0.5/0.49 0.8/0.82 1/0.94'",
}
# Source is iPhone HLG (BT.2020, 10-bit): tone-map to SDR BT.709 before anything else.
TONEMAP = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,"
           "zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
SHARP = "unsharp=5:5:0.55:5:5:0.0"

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(" ".join(cmd) + "\n" + r.stderr[-3000:])

def build(s):
    sid = s["id"]; fps = edl["fps"]
    nframes = int(-(-s["out_dur"] * fps // 1)) + 3  # a few spare frames past the cut
    speed = s["src_dur"] / s["out_dur"]
    # read a little extra so interpolation/trim never runs short
    t_in, t_dur = s["src_in"], s["src_dur"] + 0.2
    pre = "[0:v]setpts=PTS-STARTPTS"
    chain = [pre]
    g = []
    lbl = "v0"
    g.append(f"[0:v]setpts=PTS-STARTPTS,{TONEMAP}[{lbl}]")
    D = s["src_dur"]
    for i, box in enumerate(s.get("blur") or []):
        x, y, w, h = box[:4]; x1, y1 = (box[4], box[5]) if len(box) > 4 else (x, y)
        a, b, bb, m, o = f"ba{i}", f"bb{i}", f"bc{i}", f"bm{i}", f"bo{i}"
        g.append(f"color=black:s=1080x1920:r={fps}:d={t_dur},format=gray,"
                 f"drawbox=x='{x}+({x1 - x})*min(t/{D},1)':y='{y}+({y1 - y})*min(t/{D},1)':w={w}:h={h}:color=white:t=fill,"
                 f"gblur=sigma=26[{m}]")
        g.append(f"[{lbl}]split[{a}][{b}];[{b}]boxblur=30:3,format=yuva420p[{bb}];[{bb}][{m}]alphamerge[{bb}m];"
                 f"[{a}][{bb}m]overlay=shortest=1,format=yuv420p[{o}]")
        lbl = o
    trf = os.path.join(TMP, f"{sid}.trf")
    if s.get("stab"):
        detect = ";".join(g) + f";[{lbl}]vidstabdetect=shakiness=6:accuracy=15:stepsize=6:result={trf}[d]"
        run(["ffmpeg","-hide_banner","-y","-ss",str(t_in),"-t",str(t_dur),"-i",SRC,
             "-filter_complex",detect,"-map","[d]","-f","null","-"])
    f = []
    if s.get("stab"):
        f.append(f"vidstabtransform=input={trf}:smoothing=14:optzoom=1:zoomspeed=0.15:interpol=bicubic")
    if s.get("crop"):
        x, y, w, h = s["crop"]; f.append(f"crop={w}:{h}:{x}:{y}")
    f.append("scale=1080:1920:flags=lanczos")
    f.append(LOOKS[s["look"]])
    f.append(SHARP)
    if speed < 0.97:
        f.append(f"setpts=PTS*{1/speed:.5f}")
        f.append(f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    elif speed > 1.03:
        f.append(f"setpts=PTS/{speed:.5f}")
    f.append(f"fps={fps},format=yuv420p")
    graph = ";".join(g) + f";[{lbl}]" + ",".join(f) + "[out]"
    out = os.path.join(OUT, f"{sid}.mp4")
    run(["ffmpeg","-hide_banner","-y","-ss",str(t_in),"-t",str(t_dur),"-i",SRC,
         "-filter_complex",graph,"-map","[out]","-an","-frames:v",str(nframes),
         "-c:v","libx264","-preset","slow","-crf","15","-g","15","-bf","0",
         "-profile:v","high","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-color_range","tv","-movflags","+faststart","-r",str(fps),out])
    return sid, nframes

shots = [s for s in edl["shots"] if not ONLY or s["id"] in ONLY]
with cf.ThreadPoolExecutor(4) as ex:
    for fut in cf.as_completed([ex.submit(build, s) for s in shots]):
        try: print("done", *fut.result(), flush=True)
        except Exception as e: print("FAIL", e, flush=True)
