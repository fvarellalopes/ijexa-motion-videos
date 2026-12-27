#!/bin/bash
# prova no desktop: bash prova.sh [loja] t1 t2 ...  -> provas/*.jpg
cd "$(dirname "$0")";H=USUARIO@DESKTOP;R=/caminho/no/desktop/motion-ijexa/reel-223-contas/projeto
ssh -n -o BatchMode=yes $H "mkdir -p $R/provas";rsync -a --exclude provas ./ $H:$R/
ssh -n -o BatchMode=yes $H "cd $R && rm -f provas/q-*.jpg && N=${N:-10} timeout 200 nice node grava.mjs still provas $*";mkdir -p provas;rm -f provas/q-*.jpg;rsync -a $H:$R/provas/ provas/
