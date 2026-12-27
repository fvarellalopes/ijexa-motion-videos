set -e
python3 criar.py "$1" "$2"
HF=$(command -v hyperframes || echo ~/.local/share/openmotion/apps/*/node_modules/.bin/hyperframes)
"$HF" render . -o "$PWD/../final-$2-$1.mp4" -w 1 --fps 24 --crf 15 --no-browser-gpu
