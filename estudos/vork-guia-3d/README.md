# Contas de Ijexá — guia 3D com câmera

Nova versão procedural criada após a revisão do primeiro teaser: três fios abertos em drapeado, contas separadas em profundidade, pingente revolvido e movimento de câmera lateral com aproximação. É uma composição 3D conceitual, não a reprodução exata de uma peça do catálogo.

## Reproduzir

```sh
export PATH="$HOME/.local/bin:$PATH"
export VORK_GPU=cpu
export PYTHONPATH="$HOME/.local/lib/vork/python"
python3 scene.py
vork check scene.json
vork render scene.json --profile std/draft --set samples=4 --set denoise=true \
  --set resolution=540x960 --set fps=12 --out ijexa-guia-3d-v2.mp4
```

## Saída desta revisão

- `ijexa-guia-3d-v2.mp4`: H.264, 540×960, 12 fps, 5,25 s, sem áudio.
- A cena foi renderizada e revisada em 270×480; o arquivo final foi ampliado localmente para 540×960 porque o denoise em CPU travou no primeiro quadro em resolução alta.
- `contact-final-v2.png` registra os quadros 0, 31 e 62 revisados.

## Conferência

- 540×960, 12 fps, 5,25 s, H.264 e sem áudio.
- A revisão deve conferir abertura, foco visual, profundidade das contas, leitura do pingente, movimento da câmera e margens do texto em celular.
