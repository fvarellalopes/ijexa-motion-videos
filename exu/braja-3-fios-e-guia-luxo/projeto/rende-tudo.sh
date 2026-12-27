#!/bin/bash
# no PC desktop: gera os 10 vídeos (4 por vez), junta o som e registra. uso: bash rende-tudo.sh ["mul" "mul --loja" ...]
cd "$(dirname "$0")"; export OMP_NUM_THREADS=2
um(){ nice -n 10 python3 videos.py render $1 --loja && nice -n 10 python3 som_lote.py $1 --loja && echo "ok $1 $(date +%T)" || echo "FALHOU $1"; }
export -f um; if [ $# = 0 ]; then set -- lux bra; fi
printf '%s\n' "$@" | xargs -P4 -I{} bash -c 'um "{}"'; echo FIM
