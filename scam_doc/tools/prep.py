#!/usr/bin/env python3
"""Media prep for the scam-awareness documentary (HDR kept).
 - interview.mp4: the tightened interview cut (narration untouched inside each kept piece), HLG 10-bit 1080x1920
 - vo.wav: the matching cleaned dialogue; cuts.json: segment map + face positions for reframing
 - story_sdr.mp4: SDR copy of the story section for background removal (cutout layer)
 - ctx_*.mp4: real TIJ100 camp footage (from the earlier jamboree clip) for context frames
Usage: python3 tools/prep.py interview_src.mov clean_interview.mkv jambori_clean.mkv outdir"""
import json, os, subprocess, sys
SRC, CLEAN, JCLEAN, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: raise SystemExit(" ".join(map(str, c))[:300] + "\n" + r.stderr[-2500:])
HLG = ["-c:v","libx265","-preset","medium","-crf","16","-pix_fmt","yuv420p10le","-profile:v","main10",
       "-x265-params","colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:keyint=30:log-level=error",
       "-color_primaries","bt2020","-color_trc","arib-std-b67","-colorspace","bt2020nc","-tag:v","hvc1"]
# (src_in, src_out, face_x, face_y, who)   who: p = presenter, t = teacher
SEG = [(93.78,94.76,.45,.40,"t"),(95.46,97.50,.45,.40,"t"),
 (0.00,2.66,.50,.30,"p"),(4.90,10.40,.50,.30,"p"),(11.20,11.85,.50,.33,"p"),
 (12.70,13.62,.58,.36,"p"),(14.10,16.70,.60,.36,"p"),(17.05,23.56,.60,.36,"p"),(31.15,32.66,.70,.38,"p"),
 (35.02,42.00,.60,.36,"t"),(42.38,46.10,.60,.36,"t"),
 (46.95,48.78,.42,.40,"t"),(49.38,53.48,.42,.40,"t"),(53.86,56.60,.42,.40,"t"),(57.56,58.86,.42,.40,"t"),
 (59.14,61.60,.42,.40,"t"),(62.76,82.02,.42,.40,"t"),(82.56,89.40,.42,.40,"t"),(90.38,92.98,.42,.40,"t"),
 (93.78,94.76,.42,.40,"t"),(95.46,97.52,.42,.40,"t"),
 (99.28,101.62,.55,.38,"p"),
 (121.86,123.24,.65,.35,"t"),(123.68,127.18,.65,.35,"t"),(127.52,134.36,.65,.35,"t"),(134.80,137.34,.65,.35,"t"),(137.80,140.50,.65,.35,"t")]
TAIL = 3.0
outs = []; t = 0.0
for s in SEG: outs.append(round(t, 3)); t += s[1] - s[0]
SPEECH = round(t, 3); DUR = round(t + TAIL, 3)
json.dump({"seg": [dict(src=[a, b], out=outs[i], fx=fx, fy=fy, who=w) for i, (a, b, fx, fy, w) in enumerate(SEG)],
           "speech_end": SPEECH, "dur": DUR}, open(os.path.join(OUT, "cuts.json"), "w"), indent=1)
# interview picture (one input per piece, frame exact from the lossless intermediate)
ins, g = [], []
for i, (a, b, *_ ) in enumerate(SEG):
    ins += ["-ss", f"{a:.3f}", "-t", f"{b-a:.3f}", "-i", CLEAN]
    g.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=30,trim=end_frame={round((b-a)*30)}[v{i}]")
n = len(SEG)
g.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL},"
         "scale=1080:1920:flags=lanczos,cas=strength=0.4,format=yuv420p10le[v]")
run(["ffmpeg","-hide_banner","-y",*ins,"-filter_complex",";".join(g),"-map","[v]",*HLG,"-an",os.path.join(OUT,"interview.mp4")])
# dialogue
g = [f"[0:a]aresample=48000,highpass=f=80,afftdn=nf=-30:nr=6:tn=1,equalizer=f=250:t=q:w=1.2:g=-2,"
     f"equalizer=f=3200:t=q:w=1:g=2.5,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160:makeup=2,asplit={n}"
     + "".join(f"[a{i}]" for i in range(n))]
for i, (a, b, *_ ) in enumerate(SEG):
    g.append(f"[a{i}]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.015:.3f}:d=0.015[c{i}]")
g.append("".join(f"[c{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,apad=whole_dur={DUR}[o]")
run(["ffmpeg","-hide_banner","-y","-i",SRC,"-filter_complex",";".join(g),"-map","[o]","-c:a","pcm_s16le",os.path.join(OUT,"vo.wav")])
# SDR copy of the story section (out 'story_a'..'story_b') for the cutout layer
sa = outs[11]; sb = outs[19]          # "Pengalaman dia" .. just before the RM600 line
TM = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
run(["ffmpeg","-hide_banner","-y","-ss",f"{sa}","-t",f"{sb-sa}","-i",os.path.join(OUT,"interview.mp4"),"-vf",f"{TM},scale=720:1280",
     "-c:v","libx264","-crf","14","-preset","fast","-an","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",
     os.path.join(OUT,"story_sdr.mp4")])
json.dump({"story_a": sa, "story_b": sb}, open(os.path.join(OUT, "story_range.json"), "w"))
# real TIJ100 camp footage for context frames (HLG)
for name, a, d in [("ctx_tents", 17.1, 2.4), ("ctx_gate", 0.3, 2.6), ("ctx_crowd", 3.4, 2.6), ("ctx_stalls", 8.0, 3.0)]:
    run(["ffmpeg","-hide_banner","-y","-ss",f"{a}","-t",f"{d}","-i",JCLEAN,"-vf","scale=720:1280:flags=lanczos,format=yuv420p10le",*HLG,"-an",
         os.path.join(OUT, f"{name}.mp4")])
print("speech", SPEECH, "dur", DUR, "story", sa, sb)
