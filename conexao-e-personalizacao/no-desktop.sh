#!/bin/bash
# manda o projeto ao PC desktop e roda lá. uso: bash no-desktop.sh "comando"
cd "$(dirname "$0")"; H=USUARIO@DESKTOP; R=/caminho/no/desktop/motion-ijexa/troca-3d-2612
rsync -a --exclude provas --exclude __pycache__ --exclude node_modules ./ $H:$R/projeto-v5/ && ssh -n -o BatchMode=yes $H "mkdir -p $R/projeto-v5/provas $R/entrega-v5/whatsapp $R/entrega-v5/tiktok-shop $R/entrega-v5/legendas && cd $R/projeto-v5 && export OMP_NUM_THREADS=2 && $1"
