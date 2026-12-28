#!/bin/bash
# Render completo, reanudable (salta los fotogramas hechos). PY = python con bpy instalado
PY=${PY:-python3}; cd "$(dirname "$0")"; R="--res 540 --spp 10 --out out/frames"
run(){ for j in "$@"; do $PY shots.py $j $R 2>&1 | grep -E "^\[|Traceback|Error:"; done; }
run "A 1 144" "B 1 60" "C1 1 60" & run "D 1 90" "C2 1 90" "B 61 120" & wait
