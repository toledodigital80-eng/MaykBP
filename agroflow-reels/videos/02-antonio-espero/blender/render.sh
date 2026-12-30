# Render completo, de uno en uno (cada proceso usa todos los núcleos y hasta 9 GB). Se puede parar y relanzar: sigue donde se quedó.
#   bash render.sh            fondos, personajes, oficina (con sus rayos de sol) y montaje
#   bash render.sh B2,D3      solo esos planos
V=${V:-/tmp/claude-0/s/627493298330/scratchpad/bl/v/bin/python}; export SALIDA=${SALIDA:-out/final}; mkdir -p "$SALIDA/v"; K=${1:-B2,D3,C1,A1,A2,B1,B3,C2,C3,D1,D2,D4,F}
f(){ grep --line-buffered "\.png [0-9]\|rror\|^[0-9]* [0-9.]*$\|^rayos" | while read -r l; do echo "$(date +%H:%M) $l"; done >> "$SALIDA/render.log"; }
for k in ${K//,/ }; do $V planos.py todo "$k" 2>&1 | f; done
[ -z "$1" ] && for m in serie rayos; do $V e1.py $m 2>&1 | f; done
if [ -z "$1" ]; then P=(A1,B2,C2,D2,E A2,B3,C3,D3 B1,C1,D1,D4,F); for p in "${P[@]}"; do HILOS=1 $V componer.py "$p" & done; wait; $V componer.py unir; fi
tail -n1 "$SALIDA/render.log"
