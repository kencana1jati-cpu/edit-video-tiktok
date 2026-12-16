# KTCC → tengah laut — editing timeline (60.5 s, 1080×1920, 30 fps)

The narration is the clock: the original voice-over runs 0 → 57.93 s **uncut and un-stretched**
(clean-up only: 80 Hz high-pass, light denoise, EQ, gentle compression, loudness).
Picture was re-cut over it so each shot matches the words being said.

| Timeline | Source | Shot | Narration (as spoken) | R-E-N |
|---|---|---|---|---|
| 0.00–2.70 | 42.4–44.2 (slow-mo) | waves on the breakwater rocks | "Sekmo pernah dok jalan tengah laut?" + hook text | Extraordinary glimpse |
| 2.70–5.60 | 0.0–2.9 | KTCC Mall + title "KTCC Mall · Kuala Terengganu" | "Hari ni aku nak bawa sekmo…" | Recognition |
| 5.60–9.80 | 3.6–8.9 | walkway, road out of KTCC | "mula-mula daripada KTCC tadi" | |
| 9.30–13.70 | 9.4–12.1, 13.9–15.6 (real speed, stabilised) | through the bushes and rocks (steadiest windows only) | "celah-celah, celah rock ni" | dead time removed |
| 13.70–16.70 | 15.7–18.7 (stabilised) | rocks open to the sea wall | "Bila masuk sahaja celah rock ni" | |
| 16.70–19.70 | 23.7–26.0 | path along the benteng | "…jalan yang ada benteng ni" | |
| 19.70–24.20 | 19.9–23.1 (slow-mo) | surfers, tengkujuh swell | "…main surfing musim-musim tengkujuh" | Natural tension |
| 24.20–31.90 | 28.2–30.4, 34.6–37.4 (slow-mo) | onto the breakwater, toward the end marker | "jogging ataupun brisk walk… rumah api" | gradual reveal |
| 31.90–35.30 | 31.6–35.0 | drawbridge + title "Jambatan Angkat · Kuala Terengganu" | "nampak drawbridge dengan lebih jelas" | Recognition |
| 35.30–38.60 | 37.4–40.7 | view over rocks and sea | "menikmati pandangan" | |
| 38.60–42.40 | 30.3–31.6, 26.0–28.1 | angler; people sitting by the wall | "Ada orang ngail, ada juga orang duduk lepak" | |
| 42.40–51.70 | 42.0–51.3 (real time) | wind and waves on the rocks — music drops to a low drone | "angin dekat sini kuat… bunyi ombak" | **Payoff** |
| 51.70–55.00 | 51.6–54.9 | looking back along the breakwater | "boleh jogging sepanjang benteng ni" | |
| 55.00–57.90 | 55.0–57.9 | Kuala Terengganu skyline across the water | "yang mana nak pergi, boleh datang" | |
| 57.90–60.50 | 45.4–47.2 (slow-mo) | ocean; "Korang berani jalan sampai hujung?" + "Jaga keselamatan bila ombak kuat." | — | Loop / CTA |

All footage is the creator's own; nothing generated, no route map (not added: could not be verified geographically).
Grade: HLG → SDR BT.709 tone-map, natural coastal look; 720p source upscaled to 1080×1920 (lanczos + light sharpen).

## Rebuild
```
python3 tools/build_base.py /path/src.mov assets/clips/base.mp4
python3 tools/compose_score.py .work/score_raw.wav
tools/mix_audio.sh /path/src.mov .work/score_raw.wav <sfx-dir> assets/audio/mix.wav
python3 tools/build_html.py
npx hyperframes@0.10.40 render --quality delivery --sdr --fps 30 -o out.mp4
```

## Revision 2 — stabilisation
Shots re-picked from the steadiest windows (frame-to-frame jitter measured on the source); no speed-up on shaky footage; every walking shot stabilised with vidstab (smoothing 40, pans 22); sea/skyline shots left untouched because they were already steady. Exact timings: tools/edl.json.
