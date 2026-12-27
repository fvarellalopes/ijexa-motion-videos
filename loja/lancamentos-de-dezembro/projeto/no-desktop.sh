#!/bin/bash
# manda o projeto ao PC desktop e roda lá. uso: bash no-desktop.sh "comando"   ex.: bash no-desktop.sh "python3 videos.py folha mul"
cd "$(dirname "$0")"; H=USUARIO@DESKTOP; R=/caminho/no/desktop/motion-ijexa/lancamentos-2512
rsync -a --exclude provas --exclude __pycache__ ./ $H:$R/projeto/ && ssh -n -o BatchMode=yes $H "mkdir -p $R/projeto/provas $R/entrega/whatsapp $R/entrega/tiktok-shop && cd $R/projeto && export OMP_NUM_THREADS=2 && $1"
