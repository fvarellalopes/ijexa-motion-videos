# Ijexá — teaser 3D com câmera

Conceito vertical de produto para a Contas de Ijexá: duas voltas de contas, pingente central e câmera orbitando/aproximando. As formas são procedurais e representam uma composição visual de personalização; não são a reprodução exata de uma guia do catálogo.

## Saída validada

- `ijexa-3d-camera-vork-hq.mp4`: H.264, 540×960, 12 fps, 4 s, sem áudio.
- Movimento de câmera: aproximação e órbita lateral em três poses-chave.
- Render: Vork `std/draft`, 4 amostras, denoise ligado, fallback CPU.

## Reproduzir

```sh
export PATH="$HOME/.local/bin:$PATH"
export VORK_GPU=cpu
export PYTHONPATH="$HOME/.local/lib/vork/python"
python3 scene.py
vork check scene.json
vork render scene.json --profile std/draft --set samples=4 --set denoise=true \
  --set resolution=540x960 --set fps=12 --out ijexa-3d-camera-vork-hq.mp4
```

Uma GPU compatível reduz bastante o tempo de renderização. O arquivo `scene.json` é a cena gerada; `scene.py` é a fonte editável.
