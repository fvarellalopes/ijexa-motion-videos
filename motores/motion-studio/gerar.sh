#!/bin/bash
set -euo pipefail
case "$(hostname)" in vps-*) echo "Render bloqueado no servidor: deixa todos lentos. Use gerar-no-desktop.sh, com os mesmos argumentos." >&2; exit 1;; esac
test ! -e "$2"
temp=$(mktemp --suffix=.mp4)
trap 'unlink "$temp"' EXIT
node "$(dirname "$0")/render.cjs" "$1" | ffmpeg -v error -y -f image2pipe -framerate 24 -i - -pix_fmt yuv420p -c:v libx264 -crf 17 -movflags +faststart "$temp"
mv -n "$temp" "$2"
trap - EXIT
