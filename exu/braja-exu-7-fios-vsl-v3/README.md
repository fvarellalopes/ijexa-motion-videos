# Brajá de Exu 7 Fios — VSL v3

Vídeo vertical 1080×1920, 30 fps, 38,4 s, com locução, trilha da marca e legendas queimadas.
Composição em HTML + GSAP, renderizada com Chromium headless via Playwright.
Direção: **"O fio que atravessa a peça"** — linha dourada de luz que corre de cena a cena
na camada de fundo e termina no CTA. Nunca passa por cima da peça.

Diferenças para a v2 (que permanece aprovada como fallback):
- Fio de luz em SVG (`#fio-luz`, z-index 2) com traço animado por cena (stroke-dashoffset).
- Ticks de canto (moldura editorial) e tramo 5 suprimido na cena full-bleed.
- Cena 4: cartões alternando entrada esquerda/direita (antes só sobem).
- Cena 3: chips pulsam em sincronia com "dois pretos" (12,7 s) e "dois vermelhos" (14,0 s).
- Legendas, locução, fotos e trilha idênticos à v2.

## Arquivos
| Arquivo | Papel |
|---|---|
| `index.html` | Cenas, CSS, fio de luz (SVG) e ticks |
| `anim.js` | Linha do tempo GSAP (`window.__frame(t)`), inclui fio de luz |
| `legendas.js` | 17 blocos alinhados à locução |
| `narracao.txt` | Texto falado |
| `voz.py` | Geração da locução (Fish Audio, da v2) |
| `mix.py` | Trilha + voz + efeitos → master.wav (da v2) |
| `render.cjs` | QA de margens, stills e render quadro a quadro |
| `SPEC.md`, `PLAN.md` | Direção de arte e plano de execução |
| `piloto/piloto-v3.jpg` | Folha do piloto (10 quadros, 0–8 s) |
| `revisao/v3-full-contact.jpg` | Folha do vídeo completo (38 quadros) |

## Como regerar
```bash
node render.cjs qa                      # margens e sobreposições → qa.txt
node render.cjs stills 0 5.6 12 18 26 34
node render.cjs render                  # 1152 quadros em quadros/
ffmpeg -framerate 30 -i quadros/f-%05d.jpg -i assets/audio/master.wav \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -level 4.1 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest Braj-de-Exu-7-Fios-VSL-v3.mp4
```
Playwright usa `/caminho/.hermes/tools/chromium-1208/chrome-linux64/chrome`.
`assets/` contém hardlinks para os arquivos da v2 (economia de disco).

## QA desta versão
- `render.cjs qa`: 96 amostras, 0 problemas (margens 40/1040/60/1700, sem sobreposição).
- Quadro 0: painel hero visível (brilho médio 159,7, desvio 104,3 — peça presente e detalhada).
- Fio de luz: z-index 2, sempre abaixo de fotos/painéis (z-index ≥3); cena 5 full-bleed
  sem fio (tramo 5 suprimido) para nunca cruzar a peça.
- Fotos: apenas as 4 oficiais; peça inteira em contain na cena 2; base nunca cortada.
- Sem preço, prazo, promessa espiritual ou personalização garantida.

## Pendências conhecidas
- Licença comercial do modelo de voz `s3-pro-free` (Fish Audio) não verificada — uso interno.
- Locução conferida por alinhamento automático, sem escuta humana completa.
- Revisão visual do Design Critic em andamento (piloto + folha completa enviados).
- Nada publicado; sem upload ao Drive (não solicitado).

## v3.2 — Correções da 2ª crítica (Design Critic)
- S1: cartão reduzido para y 566–1390 e texto subido — legenda nunca toca o cartão.
- S5: foto recalibrada (1200x1600, topo −151) — ponta do tridente em y ≤1401, legenda abaixo da peça.
- CTA: disco creme #f7eee0 (logo-disco-creme.jpg), contraste 13,7:1; reveal do título 0,30 s; máscara 30 px.
- S2: contorno 0,35 px no h2 para o 'U' fino.
- QA: 96 amostras 0 problemas. MP4 73,1 MB re-renderizado.
