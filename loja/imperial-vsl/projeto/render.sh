set -e
python3 montar.py
HF=$(command -v hyperframes || echo ~/.local/share/openmotion/apps/*/node_modules/.bin/hyperframes)
"$HF" render . -o "$PWD/../Imperial-VSL-v2.mp4" -w 1 --fps 24 --crf 16 --no-browser-gpu
