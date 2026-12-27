set -e
until grep -q 'Render complete' render2.log; do
 if grep -q 'Render failed' render2.log;then exit 1;fi
 sleep 3
done
cd projeto
python3 formatos.py
cd ..
python3 pacote.py
