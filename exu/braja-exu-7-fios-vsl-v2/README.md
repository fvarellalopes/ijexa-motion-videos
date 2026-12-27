# Brajá de Exu 7 Fios — VSL v2

Vídeo vertical 1080×1920, 30 fps, 38,4 s, com locução, trilha da marca e legendas queimadas.
Composição em HTML + GSAP (HyperFrames local), renderizada com Chromium headless via Playwright.

## Arquivos

| Arquivo | Papel |
|---|---|
| `index.html` | Cenas, CSS e marcação (formato, cores, tipografia) |
| `anim.js` | Linha de tempo GSAP pausada, exposta como `window.__frame(t)` |
| `legendas.js` | Blocos de legenda alinhados à locução (`window.__legendas`) |
| `narracao.txt` | Texto falado |
| `voz.py` | Geração da locução (Fish Audio) |
| `build_captions.py` | Alinhamento palavra a palavra → `legendas.js` |
| `mix.py` | Trilha + voz + efeitos sintetizados localmente → `assets/audio/mix.wav` |
| `render.cjs` | Render (quadros), QA de margens e stills de conferência |
| `assets/` | Fotos oficiais, marca, fontes, áudio |

## Cenas

| Início | Dur. | Conteúdo |
|---|---|---|
| 0,0 | 6,0 | Gancho: brajá 7 fios, foto inteira, “07” |
| 6,0 | 4,5 | Uma peça contínua, feita à mão (peça inteira + régua de 7 fios) |
| 10,5 | 4,6 | Quatro separadores de caveira (duas pretas, duas vermelhas) |
| 15,1 | 6,8 | Três detalhes em sequência: tridente, chave e cartola, pingentes |
| 21,9 | 8,2 | Personalização com a orientação da casa (foto real inteira) |
| 30,1 | 8,3 | CTA: WhatsApp, site, envio sem consagração |

Cortes secos mascarados pela lâmina em 5,62 · 10,12 · 14,72 · 21,52 · 29,72 s.

## Como regerar

```bash
node render.cjs qa                      # confere margens e sobreposições (qa.txt)
node render.cjs stills 2 12 30          # quadros de conferência em stills/
node render.cjs render                  # 1152 quadros em quadros/
ffmpeg -framerate 30 -i quadros/f-%05d.jpg -i assets/audio/master.wav \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -level 4.1 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest saida.mp4
```

Playwright usa o Chromium em `/caminho/.hermes/tools/chromium-1208/chrome-linux64/chrome`.

Áudio: `python3 mix.py` gera `assets/audio/mix.wav`; o master final é `assets/audio/master.wav`,
normalizado a −14 LUFS e −1,5 dBTP.

## Regras de produto respeitadas

- Só fotos oficiais reais, sem recorte da parte inferior da peça.
- Cada guia é uma peça contínua: nenhum pingente foi movido, duplicado ou omitido.
- Sem preço, prazo, promessa espiritual ou personalização garantida.

Legendas: 16 blocos queimados (o último trecho, "a peça é enviada sem consagração", fica só no cartão final para não repetir).

## Pendências conhecidas

- Licença comercial do modelo de voz `s3-pro-free` (Fish Audio) não verificada.
- Locução conferida por alinhamento automático e leitura do texto, sem escuta humana completa.
- Nada foi publicado.
