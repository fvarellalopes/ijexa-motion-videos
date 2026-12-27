set -e
python3 montar.py
HF=$(command -v hyperframes || echo ~/.local/share/openmotion/apps/*/node_modules/.bin/hyperframes)
"$HF" render . -o "$PWD/../base.mp4" -w 2 --fps 24 --crf 15 --no-browser-gpu
python3 exportar.py
