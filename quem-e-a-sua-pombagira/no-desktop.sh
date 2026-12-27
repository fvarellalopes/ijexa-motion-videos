#!/bin/bash
# manda o projeto ao PC desktop e roda lá. uso: bash no-desktop.sh "comando"
cd "$(dirname "$0")"; H=USUARIO@DESKTOP; R=/CAMINHO/NO/DESKTOP/troca-3d-2612
rsync -a --exclude provas --exclude __pycache__ --exclude node_modules ./ $H:$R/projeto-v7/ && ssh -n -o BatchMode=yes $H "mkdir -p $R/projeto-v7/provas $R/entrega-v7/whatsapp $R/entrega-v7/tiktok-shop $R/entrega-v7/legendas && cd $R/projeto-v7 && export OMP_NUM_THREADS=2 && $1"
