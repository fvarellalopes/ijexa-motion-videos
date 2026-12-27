# Teste de estilo: João em 3D com a guia (10 s, sem voz e sem som)

Motion Ijexá, 27/12/2026. Para avaliar o estilo, não é cena final. Nada publicado, nenhum crédito gasto, nada instalado.

## O que o teste mostra
| Tempo | Imagem |
|---|---|
| 0 a 3 s | João ergue a guia: firma no lugar e os fios soltos ao lado dela (é assim que ela vai "aberta") |
| 3 s | corte com clarão; a guia aparece no corpo |
| 4 a 7,9 s | três trocas na guia, no corpo: "Mais vermelho", "Outro pingente", "Mais comprida" (o U desce de 100 para 120 cm) |
| 7,9 a 10 s | "Agora sim": para na medida e ele sorri |

## Como foi feito
- **Boneco:** todo por código, no nosso motor (three.js). Cabeça grande e lisa, rosto desenhado que troca (5 rostos prontos), braços de dois segmentos que seguem as mãos, mãos em luva. Nenhum modelo pronto de terceiros.
- **Tronco:** nasce do mesmo volume de corpo em que o montador do site faz a guia cair, alisado. Por isso as contas encostam nele de verdade.
- **Guia:** a do Produtos Ijexá (`../partes/guia-do-joao.md`), versões 1, 3, 4 e 6, montadas pelo motor conta por conta: cristais de 8 mm, 6 búzios, firma, tridente e cartola do catálogo.
- **Caimento:** o motor já calculava a guia caindo num corpo (é a vista "no corpo" do montador). Não precisei criar isso; só troquei o manequim pelo João.
- **Medida:** o fundo do U fica 3,0 cm abaixo da linha do umbigo do João (cós da calça), medido no modelo. Um a dois dedos são 2 a 4 cm.

## Conferido
- Arquivo: 1080×1920, 300 quadros, 10 s, 4,6 MB, abre até o fim.
- 24 quadros parados do vídeo e 3 imagens de conferência (corpo inteiro, costas, medida; os 5 rostos).

## O que ainda não está bom ou não foi visto
- Ninguém viu o movimento: só quadros parados.
- Sem som.
- As costas do tronco ficaram retas: o volume de corpo do montador acaba ali. Para cenas de costas (a troca de firma), precisa de acabamento.
- Na troca de comprimento as contas somem e voltam em onda por menos de 1 s; dá para suavizar.
- Vestir a guia é um corte, não um movimento.
- O ombro e a manga ainda têm cara de boneco articulado; cor de pele, cabelo e roupa são proposta, para o dono aprovar.
- Não mostra andar, cenário, caixa nem a cena do terreiro.

## Tempo medido
- Trabalho deste teste: cerca de 25 minutos de relógio, das 15h25 às 15h50 (o plano estimava 2 a 3 h; o caimento no corpo já existia no motor).
- Gravação dos 10 s no desktop: 85 s. Imagens paradas: uns 30 s cada lote.

## Arquivos
- `teste-joao-10s.mp4` (sai desta pasta depois do envio ao Drive e ao Telegram)
- `1-quadros-do-teste.jpg`, `2-corpo-costas-medida.jpg`, `3-rostos.jpg`
- Código: esta pasta (`src/joao.js`; `node servidor.mjs joao pg=joao.html`)

## Para rodar
Usa o motor do montador (cena.js, formas.js, estado.js, feixe.js, caminho.js) e o servidor de gravação da pasta `quem-e-a-sua-pombagira/`. Copie `src/joao.js` e `site/joao.html` para lá, monte com `npx esbuild src/joao.js --bundle --format=esm --outfile=site/joao.js` e grave com `node servidor.mjs joao pg=joao.html` (imagens paradas: `q=1,2,3` ou `x=1`). Precisa dos arquivos do corpo do montador (`corpo-m.json` e `corpo-m.bin`), que não estão no repositório.
