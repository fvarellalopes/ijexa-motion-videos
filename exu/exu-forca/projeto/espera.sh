#!/bin/bash
# insiste até o desktop aceitar e encerra só as minhas gravações presas
for i in $(seq 1 70); do
 o=$(timeout 90 ssh -n -o BatchMode=yes -o ConnectTimeout=40 USUARIO@DESKTOP 'pkill -9 -f "b[a]sh rende.sh loja whats"; pkill -9 -f "f[o]rca.py (render )?(loja|whats)"; sleep 3; echo RESTAM $(pgrep -fc "f[o]rca.py (render )?(loja|whats)"); uptime; free -m' 2>/dev/null)
 if [ -n "$o" ]; then echo "$o"; date +%T; exit 0; fi; sleep 3
done; echo SEM RESPOSTA; date +%T; exit 1
