#!/usr/bin/env bash
# Watermark removal + subtitles + FYP punch-ins, kept in HDR end to end:
# 10-bit HLG / BT.2020 in, 10-bit HLG / BT.2020 HEVC out (no tone-mapping).
# Usage: tools/render_hdr.sh src.mov subs.ass out.mp4
set -euo pipefail
SRC=$1; ASS=$2; OUT=$3
FONTS=/usr/share/fonts/opentype/inter
# CapCut mark: icon at x 50-132 / y 52-122 for the whole clip, "CapCut" wordmark beside it until ~2.9 s.
# The patch is cut out, in-painted with delogo (interpolates from its border) and laid back in.
# Punch-in zoom: 8% on the first frame easing out by 0.6 s, and a 5% hit on "Sebab apa?" (13.4 s).
Z="1+0.08*max(0\,1-t/0.6)*max(0\,1-t/0.6)+0.05*between(t\,13.40\,13.95)*(1-(t-13.40)/0.55)"
ffmpeg -hide_banner -loglevel error -stats -y -i "$SRC" -filter_complex "
[0:v]format=yuv420p10le,split[base][p];
[p]crop=380:150:20:20,format=yuv420p,
   delogo=x=30:y=32:w=88:h=74:enable='gte(t,2.9)',
   delogo=x=30:y=32:w=300:h=76:enable='lt(t,2.9)',format=yuv420p10le[fix];
[base][fix]overlay=20:20[clean];
[clean]scale=w='trunc(1080*($Z)/2)*2':h=-2:eval=frame:flags=lanczos,crop=1080:1920:'(iw-ow)/2':'(ih-oh)/2',setsar=1,
   ass='$ASS':fontsdir=$FONTS,format=yuv420p10le[v];
[0:a]highpass=f=70,acompressor=threshold=-20dB:ratio=2:attack=10:release=180,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]" \
 -map "[v]" -map "[a]" -c:v libx265 -preset slow -crf 17 -pix_fmt yuv420p10le -profile:v main10 \
 -x265-params "colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:keyint=60:log-level=error" \
 -color_primaries bt2020 -color_trc arib-std-b67 -colorspace bt2020nc -color_range tv -tag:v hvc1 \
 -c:a aac -b:a 192k -movflags +faststart "$OUT"
