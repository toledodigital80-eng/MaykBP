# hoja de prueba con el acabado final: bash fotos.sh "A1,A2" [t...]  (dos procesos en paralelo; ESC tamaño, SPP muestras)
V=${V:-/tmp/claude-0/s/627493298330/scratchpad/bl/v/bin/python}; export SALIDA=${SALIDA:-out/prueba}; rm -rf "$SALIDA"; mkdir -p "$SALIDA"; IFS=, read -ra K <<< "$1"; shift; a=(); b=(); for i in "${!K[@]}"; do (( i%2 )) && b+=("${K[$i]}") || a+=("${K[$i]}"); done
j() { local IFS=,; echo "$*"; }
run() { ESC=${ESC:-.5} SPP=${SPP:-10} $V planos.py foto "$@" 2>&1 | grep -v "^Fra\|Saved\|^$\|Deprec\|use_nodes"; }
run "$(j "${a[@]}")" "$@" & [ ${#b[@]} -gt 0 ] && run "$(j "${b[@]}")" "$@" & wait; $V hoja.py "$SALIDA/h.jpg" $(ls "$SALIDA"/foto_*.png)
