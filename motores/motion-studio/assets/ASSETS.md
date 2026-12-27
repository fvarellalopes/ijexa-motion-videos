# Assets do Motion Studio Ijexa

Arquivos externos que o `original.html` carrega por URL, guardados localmente.
O motor local (`motor.cjs`/`render.cjs`) usa as fontes; Three.js e Tailwind
servem para abrir o HTML original sem rede.

| Asset | Arquivo local | Origem no HTML | Uso |
|---|---|---|---|
| Fontes Cinzel, Cormorant Garamond, Plus Jakarta Sans (latin + latin-ext, woff2) | `fonts/` + `fonts/fonts.css` | Google Fonts (link no `<head>`) | Registro no motor via `GlobalFonts.registerFromPath` em `render.cjs`/`teste.cjs`; CSS para o navegador |
| Three.js r128 | `three/three.min.js` (+ `three/LICENSE`) | cdnjs three.js r128 | Cristais 3D WebGL do original; o motor usa Three.js 0.128.0 via npm com projeção em software |
| Tailwind CSS 3.4.16 | `tailwindcss-3.4.16.min.js` | cdn.tailwindcss.com | Só aparência do painel do `original.html`; o motor não usa |

## O que nao e asset externo
- Logotipo: desenhado em vetor no codigo (sem arquivo de imagem).
- Simbolos: 69 desenhos em codigo (`case` no motor e no original), sem imagens.
- Foto inicial de demonstracao do original: retrato de terceiro (Wikimedia, CC BY-SA 4.0), nao incluida. Nao usar como foto de produto.
- Audio: o original grava musica carregada pelo usuario (MP3/WAV). Nenhum arquivo de audio acompanha o HTML; a saida local e MP4 mudo.
- Fotos e videos do produto: continuam na pasta de cada entrega, referenciados por `fotos.json`.

