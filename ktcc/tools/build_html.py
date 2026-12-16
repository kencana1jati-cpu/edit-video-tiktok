#!/usr/bin/env python3
"""Generate index.html + compositions/{captions,titles}.html from tools/edl.json and the
word-timed transcript. Caption text = what is spoken (dialect kept: sekmo, dok, nok);
only obvious ASR slips are corrected in FIX (by word position, never by re-timing).
Usage: python3 tools/build_html.py"""
import json, os, html
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
edl = json.load(open(os.path.join(HERE, "edl.json")))
segs = json.load(open(os.path.join(HERE, "transcript_words.json")))["segments"]
DUR = edl["shots"][-1]["out"][1]

# ---- words: merge "-mula" style tokens into the previous word ----
words = []
for s in segs:
    for w in s["words"]:
        t = w["word"].strip()
        if t.startswith("-") and words:
            words[-1]["text"] += t; words[-1]["end"] = w["end"]; continue
        words.append({"text": t, "start": w["start"], "end": w["end"]})
FIX = {  # position-matched corrections of the ASR text (timing untouched)
    "jelah": "jelas",       # Terengganu pronunciation of "jelas"
    "main,": "ngail,",      # 38.66-39.54 "Ada orang ngail" (= mengail); 3 of 4 ASR passes heard "ngai", picture shows an angler
    "sepanjang.": "sepanjang", "Benteng": "benteng",
}
for w in words:
    if w["text"] in FIX and not (w["text"] == "main," and w["start"] < 38): w["text"] = FIX[w["text"]]
KEY = {"tengah", "laut?", "laut.", "KTCC", "rock", "rock,", "rock.", "benteng", "surfing", "tengkujuh",
       "jogging", "rumah", "api", "drawbridge", "ngail,", "lepak", "angin", "kuat", "ombak.", "datang."}

# ---- groups: break at sentence end / comma, a pause >= 0.15 s, or 4 words ----
groups, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    endp = w["text"][-1] in ".?!,"
    if nxt is None or endp or (nxt["start"] - w["end"] >= 0.15) or len(cur) >= 4:
        groups.append(cur); cur = []
cap = []
for gi, g in enumerate(groups):
    start = max(0.15, g[0]["start"] - 0.05)
    nxt = groups[gi + 1][0]["start"] - 0.05 if gi + 1 < len(groups) else DUR
    end = min(g[-1]["end"] + 0.45, nxt)
    cap.append((start, end, g))

def wspan(w):
    k = " key" if w["text"] in KEY else ""
    return f'<span class="cw{k}">{html.escape(w["text"])}</span>'
cg = "\n".join(f'    <div class="cg" id="cg{i}"><span class="ln">{" ".join(wspan(w) for w in g)}</span></div>'
               for i, (s, e, g) in enumerate(cap))
cjs = ",\n".join(f'      [{s:.2f},{e:.2f},[{",".join(f"{w["start"]:.2f}" for w in g)}]]' for s, e, g in cap)
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(f'''<template>
  <style>
    #root {{ position:absolute; inset:0; font-family:"Inter", sans-serif; }}
    /* bottom edge sits at y 1240 (9:16 safe floor 1248); width x 120-780 clears the right-hand UI rail */
    .cg {{ position:absolute; left:120px; width:660px; bottom:680px; text-align:center; opacity:0; overflow:visible; }}
    .ln {{ font-weight:800; font-size:56px; line-height:1.24; color:#fff; letter-spacing:-0.01em;
          background:rgba(6,14,24,0.38); padding:4px 18px 8px; border-radius:16px;
          -webkit-box-decoration-break:clone; box-decoration-break:clone;
          text-shadow:0 2px 10px rgba(0,0,0,0.55), 0 0 2px rgba(0,0,0,0.6); }}
    .cw {{ display:inline-block; }}
    .key {{ color:#ffd84a; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{cg}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const C = [
{cjs}
    ];
    C.forEach(([s, e, ws], i) => {{
      const g = "#cg" + i;
      tl.fromTo(g, {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.14, ease: "power2.out", immediateRender: true }}, s);
      // keywords get a small lift exactly when they are spoken
      document.querySelectorAll(g + " .cw").forEach((el, j) => {{
        if (el.classList.contains("key")) tl.fromTo(el, {{ scale: 1 }}, {{ scale: 1.08, duration: 0.12, yoyo: true, repeat: 1, ease: "power1.out" }}, ws[j]);
      }});
      tl.to(g, {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, e - 0.12);
      tl.set(g, {{ opacity: 0, visibility: "hidden" }}, e);
    }});
    window.__timelines = window.__timelines || {{}};
    window.__timelines["captions"] = tl;
  </script>
</template>
''')
# SRT sidecar
def ts(t): h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s%1)*1000)):03d}"
open(os.path.join(ROOT, "captions_ms.srt"), "w").write("".join(
    f"{i+1}\n{ts(s)} --> {ts(e)}\n{' '.join(w['text'] for w in g)}\n\n" for i, (s, e, g) in enumerate(cap)))

# ---- index.html: one graded picture track, gentle per-shot push-ins, text layers, final mix ----
pushes = []
for i, s in enumerate(edl["shots"]):
    a, b = s["out"]
    z0, z1 = (1.10, 1.0) if s["id"] == "h1" else ((1.0, 1.05) if i % 2 else (1.05, 1.0))
    pushes.append(f'      tl.fromTo("#cam", {{ scale: {z0} }}, {{ scale: {z1}, duration: {b-a:.2f}, ease: "{"expo.out" if s["id"]=="h1" else "none"}", immediateRender: {"true" if i==0 else "false"} }}, {a:.2f});')
open(os.path.join(ROOT, "index.html"), "w").write(f'''<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>KTCC ke tengah laut — Kuala Terengganu</title>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#04070c; }}
      #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Inter", sans-serif; }}
      #cam {{ position:absolute; inset:0; transform-origin:50% 50%; will-change:transform; }}
      #cam video {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
      #vignette {{ position:absolute; inset:0; z-index:20; pointer-events:none;
        background:radial-gradient(ellipse 90% 75% at 50% 50%, rgba(0,0,0,0) 60%, rgba(2,8,16,0.32) 100%); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="cam"><video id="base" class="clip" src="assets/clips/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video></div>
      <div id="vignette"></div>
      <div id="titles" data-composition-id="titles" data-composition-src="compositions/titles.html" data-start="0" data-duration="{DUR}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:100"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:110"></div>
      <audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{DUR}" data-volume="1" data-track-index="3"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(pushes)}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
''')
print(len(cap), "caption groups")
