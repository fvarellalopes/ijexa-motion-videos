#!/bin/bash
# quadros de prova: bash ve.sh loja 330 0.2 1.2 ...   -> /tmp/mj/folha.jpg
cd "$(dirname "$0")"; v=$1; w=$2; shift 2; node_modules/.bin/esbuild src/filme.js --bundle --format=esm --outfile=site/filme.js --log-level=warning; python3 linha.py >/dev/null
L=$(echo "$@" | tr ' ' ','); timeout 170 bash no-desktop.sh "timeout 150 nice node servidor.mjs $v q=$L teto=140 | cut -c1-300; python3 folha.py $v $w $*" ; scp -q USUARIO@DESKTOP:/caminho/no/desktop/motion-ijexa/troca-3d-2612/projeto-v5/provas/folha.jpg /tmp/mj/folha.jpg
