# Kencana Sejati Roomstay — HDR FYP edit
- `tools/make_ass.py transcript.json subs.ass subs.srt` builds the burned-in captions, hook and CTA from a whisper word-timed transcript. Text is set to HLG graphics white (75% signal).
- `tools/render_hdr.sh src.mov subs.ass out.mp4` does the CapCut-mark in-paint, the punch-in zooms, the captions and the loudness, and encodes 10-bit HEVC HLG/BT.2020 (HDR preserved, no tone-mapping).
Footage, transcript and renders are kept out of the repository.
