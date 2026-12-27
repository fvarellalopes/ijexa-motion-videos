# A guia do João: vídeo inteiro (versão 2, com os ajustes da revisão de design)

História em 13 cenas, 100,5 s, vertical. Um boneco 3D feito por código recebe uma guia aberta e a história mostra por que ela chega assim. O personagem é inventado.

## Arquivos
- `src/historia.js`: o vídeo. Cada quadro depende só do tempo; as mudanças da guia (versão, nas mãos, no corpo, deitada) são eventos com hora marcada.
- `src/boneco.js`: o boneco, feito pelo revisor de design da equipe.
- `linha-joao.py`: começo de cada cena, hora de cada frase e legendas de uma a três palavras. Gera `site/tempo-joao.json`.
- `som-joao.py`: voz, toque, efeitos e as trilhas da cena do terreiro.
- `grava-joao.sh` e `junta-joao.sh`: gravação em 9 partes (3 por vez) e junção com o som.
- `audio/falas-joao.json`: a narração. `legenda-do-post.md`: texto do post.

## Para rodar
Usa o motor do montador e o servidor de gravação da pasta `quem-e-a-sua-pombagira/` (cena.js, formas.js, estado.js, caminho.js, servidor.mjs, voz.py, toques). Precisa também dos arquivos do catálogo do montador, das fontes, da foto do final e dos sons, que não estão no repositório.
`npx esbuild src/historia.js --bundle --format=esm --outfile=site/historia.js`, depois `node servidor.mjs hj pg=historia.html q=10,40,80` para imagens paradas ou `bash grava-joao.sh` para gravar.

## Limites conhecidos
O boneco não dobra as pernas, os fios soltos não balançam e vestir a guia é um corte. Na cena 11, a silhueta do Veludo com brilho vermelho é desenho em duas dimensões.

## A guia da Ana (segunda história, mesmo filme)
O mesmo `src/historia.js` roda as duas histórias: `p=ana` troca a personagem (`src/ana.js`), a silhueta (`src/navalha.js`), as sete versões da guia, os textos, as câmeras e a foto do final. A cena 8 da Ana tem uma fala a mais e não tem o corte da nuca. Sem `p=ana`, o João sai igual, ponto a ponto.
Arquivos próprios: `linha-ana.py`, `som-ana.py`, `grava-ana.sh`, `junta-ana.sh`, `audio/falas-ana.json`, `site/tempo-ana.json`, `legenda-do-post-ana.md`.
`node servidor.mjs ha p=ana pg=historia.html q=10,40,80` para imagens paradas ou `bash grava-ana.sh` para gravar.
