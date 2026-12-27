#!/bin/bash
# manda o projeto ao PC desktop e roda lá. uso: bash no-desktop.sh "comando"
cd "$(dirname "$0")"; H=USUARIO@DESKTOP; R=/caminho/no/desktop/motion-ijexa/troca-3d-2612
rsync -a --exclude provas --exclude __pycache__ --exclude node_modules ./ $H:$R/projeto-v6/ && ssh -n -o BatchMode=yes $H "mkdir -p $R/projeto-v6/provas $R/entrega-v6/whatsapp $R/entrega-v6/tiktok-shop $R/entrega-v6/legendas && cd $R/projeto-v6 && export OMP_NUM_THREADS=2 && $1"
