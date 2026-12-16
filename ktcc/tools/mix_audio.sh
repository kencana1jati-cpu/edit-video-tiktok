#!/usr/bin/env bash
# Voice-over clean-up + music ducking + final loudness. Narration timing is untouched:
# the voice track runs 0 -> 57.93 s exactly as recorded (no cuts, no time-stretch).
# Usage: tools/mix_audio.sh /path/src.mov .work/score_raw.wav SFX_DIR out.wav
set -euo pipefail
SRC=$1; SCORE=$2; SFX=$3; OUT=$4; DUR=60.5
ffmpeg -hide_banner -loglevel error -y -i "$SRC" -i "$SCORE" \
  -i "$SFX/whoosh-short.mp3" -i "$SFX/whoosh-cinematic.mp3" -i "$SFX/whoosh.mp3" -filter_complex "
[0:a]aresample=48000,pan=mono|c0=0.5*c0+0.5*c1,highpass=f=80,afftdn=nf=-30:nr=6:tn=1,
 equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=2.5,equalizer=f=7500:t=q:w=2:g=-1.5,
 acompressor=threshold=-22dB:ratio=2.5:attack=8:release=160:makeup=2,
 loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=${DUR}[vo];
[vo]asplit=2[vomix][vokey];
[1:a]aresample=48000,volume=-11dB,volume='if(gte(t,57.8),2.4,1)':eval=frame[mus];
[mus][vokey]sidechaincompress=threshold=0.035:ratio=5:attack=25:release=450:makeup=1[musd];
[2:a]aresample=48000,volume=-17dB,adelay=2450|2450[s1];
[3:a]aresample=48000,volume=-19dB,adelay=19350|19350[s2];
[4:a]aresample=48000,volume=-21dB,adelay=57600|57600[s3];
[vomix][musd][s1][s2][s3]amix=inputs=5:normalize=0:duration=first,
 atrim=0:${DUR},loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000,alimiter=limit=0.89:level=false[out]" \
  -map "[out]" -c:a pcm_s16le -ar 48000 "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|True peak|Peak):" | tail -3
