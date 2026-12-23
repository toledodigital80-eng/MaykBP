# Render completo por partes; se puede relanzar y sigue donde se quedó.
V=${V:-/tmp/claude-0/s/627493298330/scratchpad/bl/v/bin/python}
f(){ grep --line-buffered "\.png [0-9]\|rror\|^[0-9]* [0-9.]*$"; }
$V planos.py todo A1,A2,B1,B2,B3,D4,F 2>&1 | f > out/v/a.log &
($V planos.py todo C1,C2,C3,D1,D2,D3 2>&1 | f > out/v/b.log; $V e1.py serie 2>&1 | f > out/v/c.log) & wait; tail -n2 out/v/*.log
