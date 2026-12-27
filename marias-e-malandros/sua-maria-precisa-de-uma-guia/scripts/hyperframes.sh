#!/usr/bin/env bash
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
project="$root/assets/scratch/hyperframes"
mkdir -p "$project/assets/imported" "$project/assets/generated"
cp -R "$root/src/hyperframes/." "$project/"
cp -R "$root/assets/imported/ijexa" "$project/assets/imported/"
cp -R "$root/assets/generated/recortes" "$project/assets/generated/"
cp "$root/assets/generated/trilha-v4.m4a" "$project/assets/generated/"
cd "$project"

if [[ "${1:-render}" == render ]]; then
  mkdir -p "$root/out"
  exec npx --yes hyperframes@0.9.65 render --quality delivery --fps 30 \
    -o "$root/out/sua-maria-precisa-de-uma-guia-v5.mp4"
fi
exec npx --yes hyperframes@0.9.65 "$@"
