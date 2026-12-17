#!/usr/bin/env python3
"""Captions + titles (ASS, HLG-safe colours) from a whisper word-timed transcript.
Caption text = what is said; only ASR slips are fixed (by position), never re-timed.
Usage: python3 tools/make_ass.py transcript.json out.ass out.srt"""
import json, sys
tr, OUT, SRT = sys.argv[1:4]
W = "&H00BFBFBF"; Y = "&H0037A2BF"       # HLG graphics white (75%), yellow
words = []
for s in json.load(open(tr))["segments"]:
    for w in s["words"]:
        t = w["word"].strip()
        if t.startswith("-") and words: words[-1]["t"] += t; words[-1]["e"] = w["end"]; continue
        words.append({"t": t, "s": w["start"], "e": w["end"]})
for w in words:
    w["t"] = w["t"].replace("TIG100", "TIJ100")            # event is TIJ100 (ASR: TIG100)
KEY = {"hujung", "minggu", "TIJ100", "Terengganu", "International", "Jambori", "100", "pengakap", "besar-besaran",
       "kamp", "pameran", "jualan", "aktiviti", "menarik", "jangan", "lepaskan", "peluang", "enjoy", "tahun"}
groups, cur = [], []
for i, w in enumerate(words):
    cur.append(w); n = words[i+1] if i+1 < len(words) else None
    if n is None or w["t"][-1] in ".,?!" or n["s"] - w["e"] >= 0.15 or len(cur) >= 3:
        groups.append(cur); cur = []
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
core = lambda t: t.rstrip(".,?!")
ev = []
for gi, g in enumerate(groups):
    s = max(0.1, g[0]["s"] - 0.04)
    e = min(g[-1]["e"] + 0.35, groups[gi+1][0]["s"] - 0.04) if gi+1 < len(groups) else g[-1]["e"] + 0.5
    txt = " ".join((f"{{\\c{Y}}}{core(w['t'])}{{\\c{W}}}" if core(w["t"]) in KEY else core(w["t"])) +
                   ("?" if w["t"].endswith("?") else "") for w in g)
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\fscx112\\fscy112\\t(0,110,\\fscx100\\fscy100)}}{txt}")
ev += [  # titles: only facts from the narration / the event's official name
 f"Dialogue: 2,{ts(0.05)},{ts(2.40)},Hook,,0,0,0,,{{\\fscx108\\fscy108\\t(0,350,\\fscx100\\fscy100)\\fad(0,150)}}Pengakap{{\\c{Y}}} 100 tahun{{\\c{W}}}\\Ndi Terengganu!",
 f"Dialogue: 2,{ts(2.55)},{ts(7.75)},Tag,,0,0,0,,{{\\fad(200,250)}}TIJ100\\N{{\\fs46\\c{Y}}}Terengganu International\\NScout Jamboree",
 f"Dialogue: 2,{ts(12.30)},{ts(16.40)},Tag,,0,0,0,,{{\\fad(200,250)\\fs64}}Kem Pengakap\\N{{\\fs48\\c{Y}}}Tengku Muhammad Ismail",
 f"Dialogue: 2,{ts(20.75)},{ts(27.35)},Chip,,0,0,0,,{{\\fad(120,200)}}Pameran  ·  Jualan  ·  Aktiviti",
 f"Dialogue: 2,{ts(38.10)},{ts(41.00)},Hook,,0,0,0,,{{\\fscx110\\fscy110\\t(0,300,\\fscx100\\fscy100)}}Jom ke{{\\c{Y}}} TIJ100{{\\c{W}}}!\\N{{\\fs56}}Hujung minggu ni.",
]
head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,66,{W},{W},&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,5,2,2,120,300,690,1
Style: Hook,Inter Black,92,{W},{W},&H00000000,&H80000000,0,0,0,0,100,100,-1,0,1,6,3,8,120,192,330,1
Style: Tag,Inter Black,88,{W},{W},&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,5,2,7,120,192,330,1
Style: Chip,Inter ExtraBold,52,{W},{W},&H50181008,&H50181008,0,0,0,0,100,100,1,0,3,14,0,7,120,192,340,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(OUT, "w").write(head + "\n".join(ev) + "\n")
def st(t): return f"{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(round(t%1*1000)):03d}"
spans = []
for gi, g in enumerate(groups):
    s0 = max(0.1, g[0]["s"] - 0.04)
    e0 = min(g[-1]["e"] + 0.35, groups[gi+1][0]["s"] - 0.04) if gi+1 < len(groups) else g[-1]["e"] + 0.5
    spans.append((s0, e0, " ".join(w["t"] for w in g)))
open(SRT, "w").write("".join(f"{i+1}\n{st(a)} --> {st(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(spans)))
print(len(groups), "caption groups")
