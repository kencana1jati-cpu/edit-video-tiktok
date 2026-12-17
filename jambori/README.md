# TIJ100 jamboree vlog — HDR, Full HD
720p HLG source → 1080×1920 HEVC Main10 HLG (HDR kept, never tone-mapped).
- `tools/make_ass.py tr.json subs.ass subs.srt` – captions (dialect kept, ASR "TIG100" → TIJ100) and titles.
- `tools/compose_score.py out.wav` – original underscore (synthesised, royalty-free), 112 BPM, 41 s.
- `tools/render.py src.mov subs.ass score.wav sfx_dir out.mp4` – CapCut mark in-paint, re-cut to `tools/edl.json` over the untouched narration, push-ins, lanczos upscale + CAS sharpen, voice clean-up, ducked score, 3 Pixabay whooshes, −14 LUFS.

R-E-N: Extraordinary = camp full of tents in the first 2.4 s with "Pengakap 100 tahun di Terengganu!";
Recognition = entrance gate + TIJ100 title on "datang di TIJ100"; Natural = crowds, stalls and camp
cut on the words (pameran / jualan / aktiviti); ends on the same gate with "Jom ke TIJ100!" to loop.
