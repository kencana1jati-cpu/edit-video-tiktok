#!/usr/bin/env bash
# QC only: lay a simulated TikTok interface over frames of a render, to check the safe zone.
# Usage: tools/tiktok_qc.sh <video.mp4> <out.jpg> "t1 t2 t3 ..."
set -e
V="$1"; OUT="$2"; TIMES="$3"; TMP=$(mktemp -d)
UI="drawbox=x=0:y=0:w=1080:h=230:color=black@0.35:t=fill,\
drawtext=text='Following   |   For You':x=(w-tw)/2:y=120:fontsize=40:fontcolor=white,\
drawbox=x=0:y=1500:w=1080:h=420:color=black@0.35:t=fill,\
drawtext=text='@mcmc_official':x=40:y=1560:fontsize=40:fontcolor=white,\
drawtext=text='Taklimat Operasi dan Lawatan Tapak TIJ100 ...':x=40:y=1620:fontsize=32:fontcolor=white,\
drawtext=text='original sound':x=40:y=1680:fontsize=30:fontcolor=white,\
drawbox=x=950:y=900:w=100:h=100:color=white@0.85:t=fill,drawbox=x=950:y=1060:w=100:h=90:color=white@0.85:t=fill,\
drawbox=x=950:y=1200:w=100:h=90:color=white@0.85:t=fill,drawbox=x=950:y=1340:w=100:h=90:color=white@0.85:t=fill,\
drawbox=x=950:y=1480:w=100:h=100:color=white@0.85:t=fill,\
drawbox=x=120:y=288:w=768:h=552:color=yellow@0.9:t=3,drawbox=x=120:y=840:w=660:h=408:color=yellow@0.9:t=3"
i=0; for t in $TIMES; do
  ffmpeg -hide_banner -loglevel error -y -ss "$t" -i "$V" -frames:v 1 -vf "$UI,scale=360:640,drawtext=text='$t s':x=10:y=10:fontsize=24:fontcolor=yellow:box=1:boxcolor=black" "$TMP/$(printf %02d $i).png"; i=$((i+1)); done
ffmpeg -hide_banner -loglevel error -y -pattern_type glob -i "$TMP/*.png" -vf "tile=6x$(( (i+5)/6 ))" -frames:v 1 "$OUT"
rm -rf "$TMP"
