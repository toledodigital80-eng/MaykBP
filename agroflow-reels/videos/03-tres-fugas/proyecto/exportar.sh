#!/bin/bash
# Exporta el vídeo 3: HyperFrames monta y renderiza el maestro; después se comprime para Instagram (H.264, bt709, 30 fps).
# Antes: ../pizarra/render.mjs + unir.sh (animación), ../sonido/*.py (sonido) y generar.py (montaje).
set -e; cd "$(dirname "$0")"; mkdir -p renders
HYPERFRAMES_NO_UPDATE_CHECK=1 npx -y hyperframes@0.10.46 render --workers "${N:-4}" --crf 11 --video-frame-format png --output renders/maestro.mp4
ffmpeg -y -v error -i renders/maestro.mp4 -map 0:v -map 0:a -c:v libx264 -preset medium -crf 15.5 -maxrate 18M -bufsize 27M -profile:v high -pix_fmt yuv420p -g 60 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a copy -movflags +faststart ../final.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,bit_rate,sample_rate -of compact ../final.mp4
