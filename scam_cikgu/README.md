# TIJ100 "Pernah kena scam?" street interview — HDR, Full HD, story graphics
`python3 tools/build.py src.mov transcript.json sfx_dir workdir out.mp4` does everything:
CapCut-mark in-paint → cut list (`SEG` in build.py: retake, stumbles 101–121 s, repeated intro and long pauses removed; 140 s → 99 s)
→ per-segment reframe (faces kept below the graphics band, punch-ins hide the jump cuts) → 1080×1920 lanczos + CAS
→ ASS story graphics (hook RM600, TIJ100 tag, "Pernah kena scam?", 6-step story tracker with a labelled fake-message illustration,
RM600 result, teacher's advice checklist, share end card) + captions → voice clean-up, original score (`compose_score.py keys.json`),
Pixabay SFX → HEVC Main10 HLG (HDR kept), −14 LUFS. Footage, transcript and renders stay out of the repository.
