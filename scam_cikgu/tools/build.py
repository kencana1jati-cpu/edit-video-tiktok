#!/usr/bin/env python3
"""'Pernah kena scam?' - TIJ100 street interview, HDR (HLG 10-bit) end to end, 720p -> 1080x1920.
Cuts retakes/stumbles/long pauses, opens on the RM600 payoff, explains the teacher's story with
step-by-step graphics in the top band (above the faces), captions, original score, -14 LUFS.
Usage: python3 tools/build.py src.mov transcript.json sfx_dir workdir out.mp4"""
import json, os, subprocess, sys, math
SRC, TR, SFX, WORK, OUT = sys.argv[1:6]
HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(WORK, exist_ok=True)
def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: raise SystemExit(" ".join(map(str, c))[:300] + "\n" + r.stderr[-3000:])

# ---------- 1. watermark in-paint on the whole source (source time) ----------
CLEAN = os.path.join(WORK, "clean.mkv")
if not os.path.exists(CLEAN):
    run(["ffmpeg","-hide_banner","-y","-i",SRC,"-filter_complex",
         "[0:v]format=yuv420p10le,split[b][p];[p]crop=280:130:0:0,format=yuv420p,"
         "delogo=x=36:y=36:w=52:h=48:enable='gte(t,3.3)',delogo=x=36:y=34:w=190:h=52:enable='lt(t,3.3)',"
         "format=yuv420p10le[f];[b][f]overlay=0:0[v]","-map","[v]","-an","-c:v","ffv1","-level","3",CLEAN])

# ---------- 2. cut list: (src_in, src_out, zoom, face_x, face_y) ----------
SEG = [  # HOOK: the payoff first
 (93.78,94.76,1.38,.45,.58),(95.46,97.50,1.22,.45,.58),
 (0.00,2.66,1.00,.50,.48),                          # TIJ100 monument (recognition); retake 2.7-4.8 dropped
 (4.90,10.40,1.00,.50,.45),(11.20,11.85,1.10,.50,.50),
 (12.70,13.62,1.00,.50,.55),(14.10,16.70,1.20,.60,.55),(17.05,23.56,1.00,.50,.55),  # 23.9-31.2 repeated intro dropped
 (31.15,32.66,1.12,.55,.56),
 (35.02,42.00,1.00,.60,.54),(42.38,46.10,1.25,.60,.54),
 (46.95,48.78,1.12,.42,.59),(49.38,53.48,1.32,.42,.59),(53.86,56.60,1.12,.42,.59),  # "uni." slip dropped
 (57.56,58.86,1.32,.42,.59),(59.14,61.60,1.12,.42,.59),(62.76,73.80,1.15,.42,.59),(73.80,82.02,1.32,.42,.59),
 (82.56,89.40,1.15,.42,.59),(90.38,92.98,1.32,.42,.59),(93.78,94.76,1.15,.42,.59),(95.46,97.52,1.38,.42,.59),
 (99.28,101.62,1.00,.55,.55),                       # 101.7-121.8 stumbles + repeated question dropped
 (121.86,123.24,1.10,.65,.53),(123.68,127.18,1.28,.65,.53),(127.52,131.25,1.10,.65,.53),(131.25,134.36,1.30,.65,.53),
 (134.80,137.34,1.10,.65,.53),(137.80,140.50,1.25,.65,.53)]
TAIL = 1.8                                          # hold the last frame for the end card
outs = []; t = 0.0
for s in SEG: outs.append(t); t += s[1] - s[0]
DUR = round(t + TAIL, 3)
def at(src, occ=-1):
    """output time of a source time; occ=-1 -> last occurrence (the hook repeats 93.8-97.5)"""
    hits = [outs[i] + src - s[0] for i, s in enumerate(SEG) if s[0] - 1e-6 <= src <= s[1] + 1e-6]
    if not hits: raise SystemExit(f"src {src} not in cut")
    return hits[occ]
HOOK_END = outs[2]

# ---------- 3. captions from the word-timed transcript ----------
W="&H00BFBFBF"; Y="&H0037A2BF"; RED="&H003434B4"; GRN="&H005A9E34"; INK="&H00261610"; MUT="&H00A99E96"; PAPER="&H00B4B0AC"
FIX = {"skam":"scam","skam.":"scam.","skamer":"scammer","skamer.":"scammer.","skamkan":"scam-kan","JIT,":"TIJ,",
       "Kamp":"Kem","IUPG.":"IPG.","pos":"Pos","laju":"Laju","laju.":"Laju."}
words = []
for sg in json.load(open(TR))["segments"]:
    for w in sg["words"]:
        tx = w["word"].strip()
        if tx.startswith("-") and words: words[-1]["t"] += tx; words[-1]["e"] = w["end"]; continue
        words.append({"t": FIX.get(tx, tx), "s": w["start"], "e": w["end"]})
for w in words:
    if w["t"] in ("Pos", "Laju", "Laju.") and False: pass
KEY = {"scam","scammer","scam-kan","link","Pos","Laju","RM600","tekan","bayaran","transferkan","duit","sahih",
       "Janganlah","dicurigai","TIJ","terjah","IPG","BSMM","cikgu","pesanan"}
mw = []
for i, s in enumerate(SEG):
    for w in words:
        mid = (w["s"] + w["e"]) / 2
        if s[0] <= mid <= s[1]:
            mw.append({"t": w["t"], "s": outs[i] + max(w["s"], s[0]) - s[0], "e": outs[i] + min(w["e"], s[1]) - s[0]})
groups, cur = [], []
for i, w in enumerate(mw):
    cur.append(w); n = mw[i+1] if i+1 < len(mw) else None
    if n is None or w["t"][-1] in ".,?!" or n["s"] - w["e"] >= 0.15 or len(cur) >= 3:
        groups.append(cur); cur = []
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
core = lambda t: t.rstrip(".,?!")
ev = []; spans = []
for gi, g in enumerate(groups):
    s = max(0.05, g[0]["s"] - 0.04)
    e = min(g[-1]["e"] + 0.35, groups[gi+1][0]["s"] - 0.04) if gi+1 < len(groups) else g[-1]["e"] + 0.5
    txt = " ".join((f"{{\\c{Y}}}{core(w['t'])}{{\\c{W}}}" if core(w["t"]) in KEY else core(w["t"])) +
                   ("?" if w["t"].endswith("?") else "") for w in g)
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\fscx112\\fscy112\\t(0,110,\\fscx100\\fscy100)}}{txt}")
    spans.append((s, e, " ".join(w["t"] for w in g)))

# ---------- 4. story graphics (top band, x 120-888, y 300-800: above every face) ----------
def rr(w, h, r):
    return (f"m {r} 0 l {w-r} 0 b {w} 0 {w} 0 {w} {r} l {w} {h-r} b {w} {h} {w} {h} {w-r} {h} "
            f"l {r} {h} b 0 {h} 0 {h} 0 {h-r} l 0 {r} b 0 0 0 0 {r} 0")
def circ(r): k = r * 0.5523; return (f"m {r} 0 b {r+k} 0 {2*r} {r-k} {2*r} {r} b {2*r} {r+k} {r+k} {2*r} {r} {2*r} "
                                     f"b {r-k} {2*r} 0 {r+k} 0 {r} b 0 {r-k} {r-k} 0 {r} 0")
def shape(a, b, x, y, path, col, alpha="&H00", layer=3, extra=""):
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},Gfx,,0,0,0,,{{\\an7\\pos({x},{y})\\bord0\\shad0\\1c{col}&\\1a{alpha}&{extra}\\p1}}{path}{{\\p0}}")
def text(a, b, x, y, s, size, col=W, an=7, layer=5, extra="", font="Inter ExtraBold", bord=0):
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},Txt,,0,0,0,,{{\\an{an}\\pos({x},{y})\\fn{font}\\fs{size}\\c{col}\\bord{bord}\\shad0{extra}}}{s}")
IN = "\\fad(180,150)"; SLIDE = lambda x, y: f"\\move({x+36},{y},{x},{y},0,220)"
def panel(a, b, y=320, h=330, edge=None):
    shape(a, b, 120, y, rr(768, h, 30), INK, "&H38", 3, IN)
    if edge: shape(a, b, 120, y, rr(10, h, 5), edge, "&H00", 4, IN)

# HOOK 0 -> HOOK_END: the payoff
text(0.0, HOOK_END, 504, 360, "KISAH BENAR · TIJ100", 34, Y, 8, extra="\\fad(0,150)")
text(0.0, HOOK_END, 504, 410, "RM600", 200, RED, 8, font="Inter Black", bord=6,
     extra="\\3c&H000000&\\fscx120\\fscy120\\t(0,260,\\fscx100\\fscy100)\\fad(0,150)")
text(0.25, HOOK_END, 504, 640, "hilang sebab satu link", 58, W, 8, bord=5, extra="\\3c&H000000&\\fad(150,150)")
# Recognition: monument
a = at(0.0); panel(a+0.15, at(2.66), 320, 170, Y)
text(a+0.15, at(2.66), 160, 345, "TIJ100", 72, W, extra=IN, font="Inter Black")
text(a+0.15, at(2.66), 160, 430, "Kem Jambori Pengakap Terengganu", 36, Y, extra=IN)
# the question
a = at(7.04); b = at(10.40); panel(a, b, 320, 200, Y)
text(a, b, 160, 345, "SEGMEN TERJAH", 34, Y, extra=IN)
text(a, b, 160, 395, "Pernah kena scam?", 78, W, extra=IN + "\\fscx106\\fscy106\\t(0,250,\\fscx100\\fscy100)", font="Inter Black")
# whose story
a = at(37.28); b = at(42.00); panel(a, b, 320, 190, Y)
text(a, b, 160, 345, "KISAH BENAR", 34, Y, extra=IN)
text(a, b, 160, 395, "Kawan cikgu kena scam", 60, W, extra=IN)
# Pos Laju is not the culprit
a = at(43.04); b = at(46.10); panel(a, b, 320, 230, RED)
text(a, b, 160, 345, "AWAS", 34, RED, extra=IN)
text(a, b, 160, 395, "Scammer MENYAMAR\\Nsebagai Pos Laju", 58, W, extra=IN)
# STEP CARDS 1-6 + result
STEPS = [(47.00, "Masa belajar di IPG,\\Nambil kursus uniform"),
         (63.40, "Dapat satu link\\Ndaripada scammer"),
         (66.50, None),                                   # fake message illustration
         (76.85, "Tekan link tu\\Ntanpa sedar"),
         (78.35, "Disuruh transfer duit\\Nuntuk \u2018kos pos\u2019"),
         (85.20, "Terus bayar\\Ntanpa berfikir")]
RES = 93.78
for k, (s0, txt) in enumerate(STEPS):
    a = at(s0); b = at(STEPS[k+1][0]) if k+1 < len(STEPS) else at(RES)
    shape(a, b, 120, 320, rr(768, 400, 30), INK, "&H38", 3, "\\fad(120,0)" if k == 0 else "")
    text(a, b, 160, 345, f"LANGKAH {k+1} / 6", 34, Y)
    if txt:
        text(a, b, 160, 405, txt, 64, W, extra=SLIDE(160, 405) + "\\fad(150,0)")
    else:   # illustration of the fake "Pos Laju" text (labelled as such)
        text(a, b, 160, 395, "Mesej palsu (ilustrasi)", 30, MUT)
        shape(a, b, 160, 440, rr(640, 200, 26), PAPER, "&H00", 4, "\\fad(150,0)" + "\\move(196,440,160,440,0,220)")
        text(a, b, 190, 460, "\u2018POS LAJU\u2019", 32, RED, extra="\\move(226,460,190,460,0,220)\\fad(150,0)", layer=6)
        text(a, b, 190, 505, "Kad BSMM anda akan dipos\\Nke rumah. Klik: [link]", 40, "&H00261610",
             extra="\\move(226,505,190,505,0,220)\\fad(150,0)", layer=6, font="Inter Bold")
    for j in range(6):   # progress tracker
        cx = 160 + j * 66
        if j < 5: shape(a, b, cx + 30, 682, rr(36, 6, 3), Y if j < k else MUT, "&H00" if j < k else "&H80", 4)
        shape(a, b, cx, 668, circ(17), Y if j <= k else MUT, "&H00" if j <= k else "&H70", 5,
              ("\\t(0,200,\\fscx120\\fscy120)\\t(200,350,\\fscx100\\fscy100)" if j == k else ""))
# the result
a = at(RES); b = at(97.52)
shape(a, b, 120, 320, rr(768, 400, 30), INK, "&H30", 3); shape(a, b, 120, 320, rr(10, 400, 5), RED, "&H00", 4)
text(a, b, 160, 345, "AKIBATNYA", 34, RED)
text(a, b, 504, 380, "RM600", 190, RED, 8, font="Inter Black", extra="\\fscx125\\fscy125\\t(0,240,\\fscx100\\fscy100)")
text(a, b, 504, 610, "lesap kepada scammer", 52, W, 8, extra="\\fad(200,0)")
# the teacher's advice
a0 = at(99.28); end = DUR
panel(a0, end - TAIL, 320, 480, GRN)
text(a0, end - TAIL, 160, 345, "PESANAN CIKGU", 36, GRN, extra=IN)
text(at(123.96), end - TAIL, 160, 400, "Dapat link / mesej\\Nyang mencurigakan?", 54, W, extra=SLIDE(160, 400) + "\\fad(150,0)")
def item(src, y, ok, s):
    a = at(src)
    shape(a, end - TAIL, 160, y, circ(30), GRN if ok else RED, "&H00", 5, "\\fad(120,0)\\fscx60\\fscy60\\t(0,200,\\fscx100\\fscy100)")
    mark = ("m 14 31 l 26 43 l 47 19 l 51 23 l 26 51 l 10 35" if ok else
            "m 17 13 l 30 26 l 43 13 l 47 17 l 34 30 l 47 43 l 43 47 l 30 34 l 17 47 l 13 43 l 26 30 l 13 17")
    shape(a, end - TAIL, 160, y, mark, W, "&H00", 6, "\\fad(120,0)")
    text(a, end - TAIL, 240, y + 4, s, 50, W, extra=SLIDE(240, y + 4) + "\\fad(150,0)")
item(131.32, 560, False, "Jangan terus tekan")
item(133.58, 660, True, "Pastikan link sahih dulu")
# end card (tail)
a = DUR - TAIL - 0.2
shape(a, DUR, 120, 320, rr(768, 400, 30), INK, "&H30", 3, "\\fad(200,0)")
text(a, DUR, 504, 360, "Jangan jadi mangsa\\Nseterusnya.", 72, W, 8, font="Inter Black", extra="\\fad(200,0)")
text(a + 0.3, DUR, 504, 560, "Share kepada keluarga & kawan", 44, Y, 8, extra="\\fad(200,0)")
text(a + 0.3, DUR, 504, 630, "TIJ100 · Kem Jambori Pengakap Terengganu", 30, MUT, 8, extra="\\fad(200,0)")

head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,64,&H00BFBFBF,&H00BFBFBF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,5,2,2,120,300,690,1
Style: Gfx,Inter,20,&H00BFBFBF,&H00BFBFBF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Txt,Inter ExtraBold,50,&H00BFBFBF,&H00BFBFBF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ASS = os.path.join(WORK, "story.ass"); open(ASS, "w").write(head + "\n".join(ev) + "\n")
def st(t): return f"{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(round(t%1*1000)):03d}"
open(os.path.join(WORK, "subtitles_ms.srt"), "w").write("".join(f"{i+1}\n{st(a)} --> {st(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(spans)))
keys = {"dur": DUR, "hook_end": HOOK_END, "hook_rm": at(96.70, 0), "story": at(47.0), "rm": at(96.70), "advice": at(99.28), "tail": DUR - TAIL}
json.dump(keys, open(os.path.join(WORK, "keys.json"), "w"))
print("cut:", len(SEG), "segments ->", DUR, "s", keys)

# ---------- 5. score ----------
SCORE = os.path.join(WORK, "score.wav")
run([sys.executable, os.path.join(HERE, "compose_score.py"), os.path.join(WORK, "keys.json"), SCORE])

# ---------- 6. render ----------
ins = []; g = []
for i, (a, b, z, fx, fy) in enumerate(SEG):
    ins += ["-ss", f"{a:.3f}", "-t", f"{b-a:.3f}", "-i", CLEAN]
    cw = int(720 / z) // 2 * 2; ch = int(1280 / z) // 2 * 2
    x = int(min(max(fx * 720 - 0.45 * cw, 0), 720 - cw)); y = int(min(max(fy * 1280 - 0.50 * ch, 0), 1280 - ch))
    nf = round((b - a) * 30); hold = f",tpad=stop_mode=clone:stop_duration={TAIL}" if i == len(SEG) - 1 else ""
    g.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=30,trim=end_frame={nf},crop={cw}:{ch}:{x}:{y},"
             f"scale=1080:1920:flags=lanczos,setsar=1{hold}[v{i}]")
n = len(SEG)
g.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,cas=strength=0.45,hue=s=1.06,"
         f"ass='{ASS}':fontsdir=/usr/share/fonts/opentype/inter,format=yuv420p10le[v]")
ins += ["-i", SRC]; A = n
g.append(f"[{A}:a]aresample=48000,highpass=f=80,afftdn=nf=-30:nr=6:tn=1,equalizer=f=250:t=q:w=1.2:g=-2,"
         f"equalizer=f=3200:t=q:w=1:g=2.5,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160:makeup=2,"
         f"asplit={n}" + "".join(f"[a{i}]" for i in range(n)))
for i, (a, b, *_ ) in enumerate(SEG):
    d = b - a
    g.append(f"[a{i}]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={d-0.015:.3f}:d=0.015[c{i}]")
g.append("".join(f"[c{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,"
         f"apad=whole_dur={DUR},asplit=2[vo][key]")
ins += ["-i", SCORE]; g.append(f"[{A+1}:a]aresample=48000,volume=-13dB,volume='if(gte(t,{DUR-TAIL-0.3:.2f}),2.6,1)':eval=frame[mus]")
g.append("[mus][key]sidechaincompress=threshold=0.035:ratio=5:attack=25:release=450[musd]")
fx = [("impact-bass-1.mp3", keys["hook_rm"] - 0.05, -18), ("whoosh-cinematic.mp3", HOOK_END - 0.25, -20),
      ("impact-bass-2.mp3", keys["rm"] - 0.05, -19), ("whoosh-short.mp3", keys["tail"] - 0.3, -20)]
fx += [("pop.mp3", at(s0) - 0.02, -26) for s0, _ in STEPS] + [("pop.mp3", at(131.32) - 0.02, -25), ("pop.mp3", at(133.58) - 0.02, -25)]
for k, (f, tt, v) in enumerate(fx):
    ins += ["-i", os.path.join(SFX, f)]; ms = int(max(0, tt) * 1000)
    g.append(f"[{A+2+k}:a]aresample=48000,volume={v}dB,adelay={ms}|{ms}[x{k}]")
g.append("[vo][musd]" + "".join(f"[x{k}]" for k in range(len(fx))) + f"amix=inputs={2+len(fx)}:normalize=0:duration=first,"
         f"atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.87:level=false[a]")
script = os.path.join(WORK, "graph.txt"); open(script, "w").write(";\n".join(g))
run(["ffmpeg","-hide_banner","-y",*ins,"-filter_complex_script",script,"-map","[v]","-map","[a]",
     "-c:v","libx265","-preset","slow","-crf","17","-pix_fmt","yuv420p10le","-profile:v","main10",
     "-x265-params","colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:keyint=60:log-level=error",
     "-color_primaries","bt2020","-color_trc","arib-std-b67","-colorspace","bt2020nc","-color_range","tv","-tag:v","hvc1",
     "-c:a","aac","-b:a","192k","-t",str(DUR),"-movflags","+faststart",OUT])
print("done:", OUT)
