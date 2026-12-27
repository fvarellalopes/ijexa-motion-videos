#!/bin/bash
# renderiza no PC desktop (rede interna) e traz o MP4. uso: bash gerar-no-desktop.sh /caminho/cena.json /caminho/saida.mp4
set -euo pipefail
test ! -e "$2"; H=USUARIO@DESKTOP; R=/caminho/no/desktop/motion-ijexa/motion-studio
M=$(cd "$(dirname "$0")" && pwd); C=$(cd "$(dirname "$1")" && pwd); J=$(basename "$1"); N=cena-$(date +%s)-$$
S="ssh -n -o BatchMode=yes -o ConnectTimeout=10 $H"
$S "mkdir -p $R/motor $R/$N"
rsync -a --exclude '*.mp4' --exclude '*.zip' --exclude original.html "$M/" $H:$R/motor/
if [ "$C" = "$M" ]; then rsync -a "$C/$J" $H:$R/$N/; else rsync -a --exclude '*.mp4' --exclude '*.zip' --exclude node_modules "$C/" $H:$R/$N/; fi
$S "cd $R && nice -n 10 bash motor/gerar.sh $N/$(printf %q "$J") $N/saida.mp4"
rsync -a $H:$R/$N/saida.mp4 "$2"
$S "rm -r $R/$N"
echo "pronto: $2"
