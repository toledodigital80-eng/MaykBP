#!/bin/bash
# Une los fotogramas de una carpeta en ../proyecto/assets/animacion.mp4 (casi sin pérdida): unir.sh <carpeta>
set -e; cd "$(dirname "$0")"
ffmpeg -y -v error -framerate 30 -i "$1/f_%04d.jpg" -vf "scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p" -c:v libx264 -preset veryfast -crf 10 -g 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart ../proyecto/assets/animacion.mp4
ffprobe -v error -select_streams v -show_entries stream=nb_frames,duration,bit_rate,color_space,color_range -of csv=p=0 ../proyecto/assets/animacion.mp4
