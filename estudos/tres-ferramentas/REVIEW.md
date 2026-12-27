# Revisão do lote

## Conteúdo

As três versões usam fotos reais de guias no manequim. Não há geração de pessoa, troca de corpo, redistribuição de pingentes, duplicação de fio ou encurtamento artificial da peça.

## Variações

- FFmpeg: editorial direto, zoom lento e cartões de identificação.
- HyperFrames: composição HTML/GSAP com moldura, cor de cena e entradas sobrepostas.
- Remotion: sequência React com zoom, slide, wipe e fade editáveis no Studio.

## Conferências

- Três MP4s decodificados integralmente com FFmpeg.
- Todos em 1080×1920, H.264 e 30 fps.
- FFmpeg e HyperFrames: 12 s.
- Remotion: 8,8 s.
- HyperFrames: `check --json` sem erros de runtime, layout, contraste ou craft; cinco avisos de organização de subcomposições.
- Remotion: `npm run lint` e listagem de composição concluídos sem erro.

## Limites

As cenas mostram as guias no manequim. Não são uma prova de caimento em uma pessoa; essa etapa não foi simulada nesta rodada. Todos os vídeos são silenciosos.
