#!/bin/bash
# manda o projeto ao PC desktop e roda lá. uso: bash no-desktop.sh "comando"
cd "$(dirname "$0")"; H=USUARIO@DESKTOP; R=/CAMINHO/NO/DESKTOP/troca-3d-2612
rsync -a --exclude provas --exclude __pycache__ --exclude node_modules ./ $H:$R/projeto-v14/ && ssh -n -o BatchMode=yes $H "mkdir -p $R/projeto-v14/provas $R/entrega-v14/whatsapp $R/entrega-v14/tiktok-shop $R/entrega-v14/legendas && cd $R/projeto-v14 && export OMP_NUM_THREADS=2 && $1"
