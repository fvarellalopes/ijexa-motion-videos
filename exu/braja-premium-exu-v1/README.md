# Brajá Premium Exu — Vídeo de Produto (TikTok Shop)

Vídeo de venda vertical 9:16 (1080×1920, 30 fps, 37,0 s) com fotos reais em alta definição, closes dos detalhes, animação tipográfica em GSAP, cristais lapidados 3D (Three.js / Motion Studio Ijexá), narração em português brasileiro, trilha da marca mixada com efeitos locais e legendas palavra a palavra em zona segura.

## Arquivos do projeto

| Arquivo | Papel |
|---|---|
| `index.html` | Estrutura das 6 cenas, tipografia, paleta e zona segura |
| `anim.js` | Linha do tempo GSAP determinística (`window.__frame(t)`) |
| `crystals3d.js` | Camada 3D de cristais lapidados (Three.js + `cortes-browser.js`) |
| `legendas.js` | 17 blocos palavra a palavra alinhados à locução |
| `narracao.txt` | Texto falado |
| `voz.py` | Síntese da locução via Fish Audio (`s3-pro-free`) com timestamps |
| `build_captions.py` | Gera `legendas.js`, `Braja-Premium-Exu.srt` e `Braja-Premium-Exu.vtt` |
| `mix.py` | Mixa voz, trilha e efeitos sintetizados localmente em `assets/audio/mix.wav` |
| `render.cjs` | QA de margens/sobreposições, stills e render quadro a quadro em Chromium |
| `catalogo.json` | Fatos confirmados e mapeamento das fotos oficiais e recortes |
| `roteiro.md` | Roteiro cena a cena sincronizado |
| `assets/` | Fotos originais, recortes de detalhe, marca, fontes, Three.js e áudio |

## Como regerar

```bash
node render.cjs qa
node render.cjs stills 0.10 2.00 5.60 9.60 15.20 19.50 22.00 24.60 28.80 34.50
node render.cjs render
ffmpeg -y -framerate 30 -i quadros/f-%05d.jpg -i assets/audio/master.wav \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -level 4.1 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest Braja-Premium-Exu-9x16.mp4
```

## Regras respeitadas

- Apenas as 4 fotos reais enviadas para o Brajá Premium Exu e recortes fiéis de detalhe.
- Nenhuma invenção de preço, prazo ou promessa espiritual; envio sem cruzamento ou consagração declarado no fechamento.
- Terminologia em português (`guia` / `brajá`), sem uso de `guide`.

## Limitações declaradas

- Licença comercial do modelo de voz `s3-pro-free` (Fish Audio) ainda requer confirmação antes de veiculação paga.
- Posição das legendas respeita a zona segura estimada do TikTok Shop, sem teste dentro do app real do TikTok.
- Locução conferida por alinhamento e decodificação técnica; escuta humana final recomendada antes da publicação.
