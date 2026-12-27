#!/bin/bash
# dentro do contêiner: grava as mãos (0 a 8 s e 40 a 43 s), o trecho comum (8 a 40 s) e os dois finais (43 a 46,5 s)
cd "$(dirname "$0")"; rm -f /var/tmp/troca5-*.mkv; run(){ node servidor.mjs "$@" | grep -iE "erro|fim|esgotado"; }
M="pg=maos.html jan=1080,2063 teto=4000"
run maos1 $M a=0 z=120 & run maos1 $M a=120 z=240 & run maos2 $M a=0 z=90 & wait; echo "maos prontas $(date +%T)"
run loja a=240 z=560 teto=7000 & run loja a=560 z=880 teto=7000 & run loja a=880 z=1200 teto=7000 & wait; echo "meio pronto $(date +%T)"
run loja a=1290 z=1395 teto=3000 & run whats a=1290 z=1395 teto=3000 & wait; echo "PRONTO $(date +%T)"; ls -la /var/tmp/troca5-*.mkv
