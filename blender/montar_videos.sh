#!/usr/bin/env bash
# Une los fotogramas PNG renderizados en vídeos MP4 (H.264, 24 fps).
# Uso: bash blender/montar_videos.sh
set -euo pipefail
cd "$(dirname "$0")/salida"

montar () {  # escena  salida.mp4  fotogramas_esperados
  local dir="$1_frames" n
  n=$(find "$dir" -name 'f_*.png' -size +0 2>/dev/null | wc -l)
  if [ "$n" -ne "$3" ]; then echo "Faltan fotogramas en $dir: $n de $3"; return 0; fi
  # Solo fundido de entrada: el último plano queda limpio para usarlo como cierre
  ffmpeg -loglevel error -y -framerate 24 -i "$dir/f_%04d.png" \
    -vf "fade=t=in:st=0:d=0.4,format=yuv420p" \
    -c:v libx264 -preset slow -crf 17 -movflags +faststart "$2"
  echo "OK $2"
}

montar logo_agroflow agroflow_logo_animado_v2.mp4 192
montar landing_3d agroflow_landing_3d_v2.mp4 288
