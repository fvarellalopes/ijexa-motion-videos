#!/bin/bash
# manda o projeto ao PC desktop e roda lá. uso: bash no-desktop.sh "comando"
cd "$(dirname "$0")"; H=USUARIO@DESKTOP; R=/caminho/no/desktop/motion-ijexa/troca-3d-2612
rsync -a --exclude provas --exclude __pycache__ --exclude node_modules ./ $H:$R/projeto-v4/ && ssh -n -o BatchMode=yes $H "mkdir -p $R/projeto-v4/provas $R/entrega-v4/whatsapp $R/entrega-v4/tiktok-shop $R/entrega-v4/legendas && cd $R/projeto-v4 && export OMP_NUM_THREADS=2 && $1"
