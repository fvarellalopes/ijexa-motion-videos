#!/bin/bash
# manda o projeto ao PC desktop, roda lá e traz o resultado para saida/. uso: bash scripts/v8-no-desktop.sh "comando"
set -e; cd "$(dirname "$0")/.."; H=USUARIO@DESKTOP; R=/caminho/no/desktop/motion-ijexa/reel-virada-2027/projeto
ssh -n -o BatchMode=yes -o ConnectTimeout=10 $H "mkdir -p $R/saida"
rsync -a --exclude 'revisao*' --exclude saida --exclude backup_v3 ./ $H:$R/
ssh -n -o BatchMode=yes $H "cd $R && nice -n 10 bash -c $(printf %q "$1")"
