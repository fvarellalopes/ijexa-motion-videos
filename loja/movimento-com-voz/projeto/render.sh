set -e
python3 musica.py
python3 mixar.py
python3 animar.py
HF=$(command -v hyperframes || echo ~/.local/share/openmotion/apps/*/node_modules/.bin/hyperframes)
"$HF" render . -o "$PWD/../Movimento.mp4" -w 1 --fps 24 --crf 16 --no-browser-gpu
