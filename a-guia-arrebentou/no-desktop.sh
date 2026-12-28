#!/bin/bash
# manda o projeto ao PC desktop e roda lá. uso: bash no-desktop.sh "comando"
cd "$(dirname "$0")"; H=USUARIO@DESKTOP; R=/CAMINHO/NO/DESKTOP/troca-3d-2612
rsync -a --exclude provas --exclude __pycache__ --exclude node_modules ./ $H:$R/projeto-v12/ && ssh -n -o BatchMode=yes $H "mkdir -p $R/projeto-v12/provas $R/entrega-v12/whatsapp $R/entrega-v12/tiktok-shop $R/entrega-v12/legendas && cd $R/projeto-v12 && export OMP_NUM_THREADS=2 && $1"
