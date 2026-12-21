#!/usr/bin/env bash
# Une los fotogramas PNG renderizados en vídeos MP4 (H.264, 24 fps) con fundido de entrada y salida.
# Uso: bash blender/montar_videos.sh
set -euo pipefail
cd "$(dirname "$0")/salida"

montar () {  # carpeta  salida.mp4  fotogramas
  local dir=$1 out=$2 n=$3
  local dur; dur=$(echo "scale=3; $n/24" | bc)
  local fin; fin=$(echo "scale=3; $dur-0.6" | bc)
  ffmpeg -loglevel error -y -framerate 24 -i "$dir/f_%04d.png" \
    -vf "fade=t=in:st=0:d=0.4,fade=t=out:st=$fin:d=0.6,format=yuv420p" \
    -c:v libx264 -preset slow -crf 18 -movflags +faststart "$out"
  echo "OK $out"
}

[ -d logo_frames ] && montar logo_frames agroflow_logo_animado.mp4 "$(ls logo_frames | wc -l)"
[ -d landing_frames ] && montar landing_frames agroflow_landing_3d.mp4 "$(ls landing_frames | wc -l)"
