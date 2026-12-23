# hoja de prueba: bash fotos.sh "A1,A2" [t...]  (dos procesos en paralelo)
V=${V:-/tmp/claude-0/s/627493298330/scratchpad/bl/v/bin/python}; rm -f out/foto_*.png; IFS=, read -ra K <<< "$1"; shift; a=(); b=(); for i in "${!K[@]}"; do (( i%2 )) && b+=("${K[$i]}") || a+=("${K[$i]}"); done
j() { local IFS=,; echo "$*"; }
run() { ESC=${ESC:-.6} SPP=${SPP:-8} $V planos.py foto "$@" 2>&1 | grep -v "^Fra\|Saved\|^$\|Deprec\|use_nodes"; }
run "$(j "${a[@]}")" "$@" & [ ${#b[@]} -gt 0 ] && run "$(j "${b[@]}")" "$@" & wait; $V hoja.py out/h.jpg $(ls out/foto_*.png)
