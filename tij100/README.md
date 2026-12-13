# MCMC · TIJ100 Cinematic Site Visit: editable HyperFrames project

A 45-second vertical film (1080×1920, 30 fps, H.264/AAC) of the *Taklimat Operasi dan Lawatan Tapak
Terengganu International Scout Jamboree (TIJ100)*, built with [HyperFrames](https://github.com/heygen-com/hyperframes) 0.10.40.

| File | What it is |
|---|---|
| `index.html` | Root composition: 29 shots (each in a camera wrapper for punch-ins and whips), flashes, dip, audio |
| `compositions/*.html` | Typography scenes: `hook`, `title`, `taklimat`, `jcc`, `jcomc`, `pbts`, `closing` (all copy in Bahasa Melayu) |
| `tools/edl.json` | The edit decision list: source in/out, speed, crop, stabilisation, blur boxes per shot |
| `tools/prep_clips.py` | FFmpeg pipeline: HLG→SDR tone-map, feathered confidential blur, vidstab, reframe, grade, motion-interpolated slow-mo |
| `tools/compose_score.py` | Generates the original score `assets/audio/score.wav` |
| `tools/tiktok_qc.sh` | QC only: overlays a simulated TikTok UI on frames of a render |
| `EDITING_TIMELINE.md` | Shot-by-shot final timeline |
| `MUSIC_LICENSING.md` | Music and SFX licensing |

## Rebuild
The footage clips are **not** in git, because the repository is public. To rebuild them, download the source video to a local path, then:
```bash
python3 tools/prep_clips.py /path/to/source.mp4        # writes assets/clips/*.mp4 (~8 min)
python3 tools/compose_score.py .work/score_raw.wav && \
  ffmpeg -i .work/score_raw.wav -af loudnorm=I=-15:TP=-1.5:LRA=11:linear=true -ar 48000 assets/audio/score.wav
npx hyperframes@0.10.40 check
npx hyperframes@0.10.40 render --quality delivery --sdr --fps 30 --video-bitrate 14M --max-bitrate 20M \
  -o MCMC_TIJ100_Cinematic_Site_Visit_TikTok_45s.mp4
```
Edit text, timing or moves in the HTML files (or open the folder in the HyperFrames desktop app / `npx hyperframes preview`).
