#!/bin/bash
# manda o projeto ao PC desktop e roda lá. uso: bash no-desktop.sh "comando"
cd "$(dirname "$0")"; H=USUARIO@DESKTOP; R=/caminho/no/desktop/motion-ijexa/troca-3d-2612
rsync -a --exclude provas --exclude __pycache__ --exclude node_modules ./ $H:$R/projeto/ && ssh -n -o BatchMode=yes $H "mkdir -p $R/projeto/provas $R/entrega/whatsapp $R/entrega/tiktok-shop $R/entrega/legendas && cd $R/projeto && export OMP_NUM_THREADS=2 && $1"
