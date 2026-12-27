#!/bin/bash
# provas em fila, uma por vez, sem prender o terminal
for a in "cav" "capa --loja" "tran --loja"; do python3 videos.py folha $a; echo "ok $a $(date +%T)"; done
