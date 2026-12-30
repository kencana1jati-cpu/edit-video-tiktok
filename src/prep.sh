#!/bin/bash
# Tukar klip iPhone HDR (HLG) ke SDR 1080x1920. Guna: src/prep.sh FOLDER_MOV FOLDER_SDR
mkdir -p "$2"; for n in 7573 7574 7581 7582 7583 7585 7586 7588 7589 7590 7594; do
ffmpeg -v error -y -i "$1/IMG_$n.MOV" -an -vf "zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=300,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920,fps=30" -c:v libx264 -crf 14 -preset veryfast "$2/$n.mp4"; done
