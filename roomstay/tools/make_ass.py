#!/usr/bin/env python3
"""Build the burned-in subtitles + titles (ASS) from a whisper word-timed transcript.
Text colours are set for HLG HDR: graphics white at 75% signal (BT.2408, ~203 nits)
so captions don't glare at peak brightness on HDR phones.
Usage: python3 tools/make_ass.py transcript.json out.ass out.srt"""
import json, sys
tr, OUT, SRT = sys.argv[1], sys.argv[2], sys.argv[3]
W = "&H00BFBFBF"; Y = "&H0037A2BF"   # BGR: white 75%, yellow (255,216,74)*0.75
words = []
for s in json.load(open(tr))["segments"]:
    for w in s["words"]:
        t = w["word"].strip()
        if t.startswith("-") and words: words[-1]["t"] += t; words[-1]["e"] = w["end"]; continue
        words.append({"t": t, "s": w["start"], "e": w["end"]})
for w in words:  # position-matched ASR fixes (timing untouched)
    if w["t"] == "saya" and 3.5 < w["s"] < 3.8: w["t"] = "Sekmu"        # Terengganu "sekmu" (confirmed by the creator); ASR heard saya/setmu
    if w["t"] == "di-end": w["t"] = "DM"                                   # "boleh DM kami" (ASR: "di-end")
    w["t"] = w["t"].replace("roomstay", "Roomstay")
KEY = {"Terengganu", "Kencana", "Sejati", "Roomstay", "kedua", "dua", "bilik", "tinggi", "healing-healing",
       "siap", "DM", "cepat", "terlambat", "tidur", "bercuti"}
groups, cur = [], []
for i, w in enumerate(words):
    cur.append(w); n = words[i+1] if i+1 < len(words) else None
    if n is None or w["t"][-1] in ".,?!" or n["s"] - w["e"] >= 0.15 or len(cur) >= 3:
        groups.append(cur); cur = []
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def clean(t): return t.rstrip(".,")
ev = []
for gi, g in enumerate(groups):
    s = max(0.1, g[0]["s"] - 0.04)
    e = min(g[-1]["e"] + 0.35, groups[gi+1][0]["s"] - 0.04) if gi+1 < len(groups) else g[-1]["e"] + 0.6
    txt = " ".join((f"{{\\c{Y}}}{clean(w['t'])}{{\\c{W}}}" if w["t"].rstrip(".,?!") in KEY else
                    (w["t"] if w["t"].endswith("?") else clean(w["t"]))) for w in g)
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\fscx112\\fscy112\\t(0,110,\\fscx100\\fscy100)}}{txt}")
# titles (only facts said in the narration)
ev += [
 f"Dialogue: 2,{ts(0.05)},{ts(3.40)},Hook,,0,0,0,,{{\\fad(0,180)\\fscx108\\fscy108\\t(0,350,\\fscx100\\fscy100)}}Nak bercuti di\\N{{\\c{Y}}}Terengganu{{\\c{W}}}?",
 f"Dialogue: 2,{ts(0.05)},{ts(3.40)},Sub,,0,0,0,,{{\\fad(150,180)}}Roomstay baru sedang dibina",
 f"Dialogue: 2,{ts(4.50)},{ts(9.40)},Tag,,0,0,0,,{{\\fad(200,200)}}KENCANA SEJATI ROOMSTAY\\N{{\\fs40\\c{Y}}}Roomstay kedua · sedang dibina",
 f"Dialogue: 2,{ts(24.80)},{ts(28.77)},Hook,,0,0,0,,{{\\fad(150,0)\\fscx110\\fscy110\\t(0,300,\\fscx100\\fscy100)}}Book awal\\N{{\\c{Y}}}sebelum terlambat!",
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
Style: Sub,Inter Bold,44,{W},{W},&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,4,2,8,120,192,560,1
Style: Tag,Inter ExtraBold,50,{W},{W},&H00000000,&H80000000,0,0,0,0,100,100,2,0,1,4,2,7,120,192,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(OUT, "w").write(head + "\n".join(ev) + "\n")
def st(t): return f"{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(round(t%1*1000)):03d}"
open(SRT, "w").write("".join(f"{i+1}\n{st(max(0.1,g[0]['s']-0.04))} --> {st(g[-1]['e']+0.3)}\n{' '.join(w['t'] for w in g)}\n\n" for i, g in enumerate(groups)))
print(len(groups), "caption groups")
