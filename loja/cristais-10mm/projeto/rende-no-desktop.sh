#!/bin/bash
# renderiza no PC desktop (rede rede interna) e traz os vídeos prontos para provas/desktop. uso: bash rende-no-desktop.sh "capa" "capa --loja"
set -e; cd "$(dirname "$0")"; H=USUARIO@DESKTOP; N=$(basename "$(realpath ..)"); R=/caminho/no/desktop/motion-ijexa/$N
ssh -n -o BatchMode=yes $H "mkdir -p $R/entrega/whatsapp $R/entrega/tiktok-shop $R/projeto/provas"
rsync -a --partial --exclude provas --exclude __pycache__ ./ $H:$R/projeto/; rsync -a --partial --include '*/' --include '*.MOV' --exclude '*' ../originais/ $H:$R/originais/
q=$(printf '%q ' "$@"); ssh -n -o BatchMode=yes $H "cd $R/projeto && nice -n 10 bash rende1.sh $q"
mkdir -p provas/desktop; rsync -a $H:$R/entrega/ provas/desktop/; echo "prontos em provas/desktop"
