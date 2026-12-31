#!/bin/bash
# Une los fotogramas del mapa en proyecto/assets/mapa.mp4. Uso: ./unir.sh <carpeta de fotogramas>
# Los borradores (jpg, más pequeños) se amplían a 1080x1920.
set -e; D="$(realpath "$1")"; cd "$(dirname "$0")"; mkdir -p ../proyecto/assets; E=$(ls "$D" | grep -m1 -oE '(png|jpg)$')
ffmpeg -y -v error -framerate 30 -i "$D/%04d.$E" -vf "scale=1080:1920:flags=lanczos:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset fast -crf "${CRF:-9}" -g 30 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart ../proyecto/assets/mapa.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration,bit_rate -of compact ../proyecto/assets/mapa.mp4
