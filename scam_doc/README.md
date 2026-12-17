# Scam-awareness documentary — yellow-paper investigation board (HyperFrames)

A 105 s, 1080×1920 documentary edit of a real interview with a teacher at the TIJ100 Jambori booth.
It is built as one HyperFrames composition that a camera moves across: a 3×3 "investigation board" of mustard-yellow paper.

**Rules this edit follows**
- No subtitles or dialogue captions. Whisper is used internally for timing only.
- All on-screen text is Malaysian Malay, written stroke by stroke with single-line (centre-line) EMS/Hershey fonts.
- Reconstructions are stamped **ILUSTRASI**.
- Nothing is invented beyond what the interview says, apart from verified advice: NSRC 997, and confirming delivery or payment requests through official channels.

**Layers**
1. Paper board.
2. Pencil and ink sketches (rough.js).
3. Real camp footage in torn frames.
4. The interviewee, alternating between full, close-up, torn-frame and background-removed cutout. The cutout is local `hyperframes remove-background`.
5. Foreground annotations.

A Three.js layer of torn paper scraps floats between the board and the interviewee, with parallax driven by the board camera.

**Pipeline** (run from `scam_doc/`; media and private files are not committed)

| Step | Command | What it does |
|---|---|---|
| 1 | `python3 tools/prep.py` | Cleans the source (CapCut watermark delogo), makes the cut list, VO, story range and context clips. Output goes to `assets/media/`. |
| 2 | `npx hyperframes remove-background assets/media/story_sdr.mp4 -o assets/media/story_cut.webm --quality best` | Background-removed cutout of the story range. |
| 3 | `python3 tools/paper.py assets/img` | Procedural paper, grain and vignette textures. |
| 4 | `node tools/gen.mjs` | Writes `index.html` (scenes, handwriting, sketches, camera, interviewee states) and `assets/media/cues.json` (SFX cues). |
| 5 | `python3 tools/audio.py` | Original synthesised score and foley, ducking under the voice, loudnorm to −14 LUFS. Output is `assets/media/mix.wav`. |
| 6 | `npx hyperframes check` | Lint and checks. |
| 7 | `npx hyperframes snapshot --at …` | Frame QC. |
| 8 | `npx hyperframes render --quality high` | Final render: H.264 + AAC MP4. |

**Dependencies** (in `.work/npm`, not committed): `opentype.js`, `roughjs`, `hersheytext` (single-line fonts, OFL/MIT). `three` is in `package.json`.
