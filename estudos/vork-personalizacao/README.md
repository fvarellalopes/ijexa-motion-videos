# Teaser Ijexá — Vork

Vídeo vertical de 5,25 s, criado com Vork, para apresentar uma guia de Maria e comunicar personalização por cores, miçangas e pingentes.

## Render

```sh
export PATH="$HOME/.local/bin:$PATH"
export VORK_GPU=cpu
export PYTHONPATH="$HOME/.local/lib/vork/python"
python3 scene.py
vork check scene.json
vork render scene.json --profile std/final --set resolution=540x960 --set fps=12 --out ijexa-personalize-vork.mp4
```

O projeto usa uma foto real do acervo da Ijexá como referência visual, sem reconstruir ou alterar a peça. Os círculos e o losango são elementos gráficos procedurais para sugerir a troca de componentes.

## Saída

- `ijexa-personalize-vork.mp4`: H.264, 540×960, 12 fps, sem áudio.
- `scene.py`: fonte editável em Python.
- `scene.json`: cena gerada para o Vork.

## Limitação verificada

O ambiente atual não possui GPU de ray tracing; o MP4 foi renderizado com o fallback de CPU do Vork. A licença da imagem local não foi reavaliada nesta entrega.
