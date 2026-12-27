set -e
cd projeto
HF=$(command -v hyperframes || echo ~/.local/share/openmotion/apps/*/node_modules/.bin/hyperframes)
"$HF" render . -o "$PWD/../Movimento.mp4" -w 1 --fps 24 --crf 16 --no-browser-gpu >../render3.log 2>&1
python3 formatos.py
cd ..
python3 pacote.py
