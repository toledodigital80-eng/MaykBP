#!/bin/bash
# Render final: HyperFrames casi sin pérdida y después un solo paso de compresión (12 Mbps, -14 LUFS). Deja ../final.mp4. Unos 8 min sin GPU.
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; mkdir -p renders
HYPERFRAMES_NO_UPDATE_CHECK=1 npx -y hyperframes@0.10.46 render --crf 11 --video-frame-format png --output renders/maestro.mp4
V="-c:v libx264 -preset slow -b:v 12M -maxrate 20M -bufsize 30M -profile:v high -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -g 60"
ffmpeg -v error -y -i renders/maestro.mp4 -map 0:v $V -pass 1 -passlogfile "$T/p" -an -f null /dev/null
ffmpeg -v error -y -i renders/maestro.mp4 -map 0:v -map 0:a -t 36 $V -pass 2 -passlogfile "$T/p" -af "volume=2.1dB,aresample=192000,alimiter=limit=0.81:attack=4:release=60:level=disabled,aresample=48000" -c:a aac -b:a 192k -movflags +faststart ../final.mp4
