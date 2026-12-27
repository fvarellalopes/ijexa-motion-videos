#!/bin/bash
# refaz só os vídeos pedidos, um por vez: bash rende1.sh "capa" "capa --loja"
for v in "$@"; do python3 videos.py render $v && python3 som.py $v && echo "ok $v $(date +%T)"; done; echo FIM1
