# Music and sound licensing: MCMC TIJ100 Cinematic Site Visit (45 s)

## Background score: `assets/audio/score.wav`
- **Title:** "TIJ100: Kesiapsiagaan" (original cinematic score, 45.0 s, 120 BPM, D minor)
- **Origin:** Composed and synthesised from scratch for this edit by `tools/compose_score.py`
  (pure numeric synthesis with NumPy/SciPy). **No samples, loops, stock music or third-party
  recordings were used.** Re-running the script reproduces the file exactly.
- **Rights:** It is an original work made for this commission, with no third-party rights in it. It may be
  used, edited and published on any MCMC channel (TikTok, Instagram Reels, Facebook, YouTube,
  broadcast) with no royalty, attribution or Content ID claim.
- **Structure (synced to picture):** hook hits on every cut 0–3 s · title impact 3.0 s · groove
  8 s · drums 16 s · lift 23 s · snare build + riser 27–30 s · **climax 30–40 s (PBTS tower)** ·
  resolution 40–45 s with one soft hit per closing line.
- **Loudness:** normalised to −15 LUFS, true peak −1.5 dBTP; final mix ≈ −14 LUFS (measured).

## Sound effects: `assets/audio/sfx/`
`impact-bass-1.mp3`, `impact-bass-2.mp3`, `whoosh.mp3`, `whoosh-short.mp3` (plus unused
`whoosh-cinematic.mp3` and `riser.mp3`) come from the HyperFrames bundled library and were originally
sourced from **Pixabay** under the **Pixabay Content License**: free for commercial and
non-commercial use, modification allowed, no attribution required. See `assets/audio/sfx/CREDITS.md`.

## Original location audio
Removed entirely (speech, crowd and wind). The film has no voice-over.

## Why there is no stock or catalogue track
The HyperFrames music catalogue needs a HeyGen sign-in, and stock-music sites were not reachable from
the production environment. An original score avoids any licence-term or Content ID risk on official
channels. To swap in a licensed library track, replace `assets/audio/score.wav` (same length, 45 s)
and re-render. The cut points sit on a 120 BPM grid (hook cuts every 0.75 s).
