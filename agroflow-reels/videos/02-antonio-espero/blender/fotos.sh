# hoja de prueba con el acabado final: bash fotos.sh A1,A2 [t...]   (ESC tamaño, SPP muestras; un solo proceso, que ya usa hasta 9 GB)
V=${V:-/tmp/claude-0/s/627493298330/scratchpad/bl/v/bin/python}; export SALIDA=${SALIDA:-out/prueba} ESC=${ESC:-.5} SPP=${SPP:-10}; rm -rf "$SALIDA"; mkdir -p "$SALIDA"
$V planos.py foto "$@" 2>&1 | grep "\.png [0-9]\|rror"; $V hoja.py "$SALIDA/h.jpg" $(ls "$SALIDA"/foto_*.png)
