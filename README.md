# Vídeos em motion da Contas de Ijexá: código-fonte

Código dos vídeos 3D feitos em navegador (three.js) e gravados quadro a quadro. Cada quadro depende só do tempo, então o mesmo vídeo pode ser regravado igual.

| Pasta | Vídeo | Duração |
|---|---|---|
| `personalize-a-sua-guia/v1` a `v4` | "Personalize a sua guia": as peças da guia sendo trocadas | 46,5 s (v4) |
| `conexao-e-personalizacao/` | Mãos do médium e da entidade + oito guias de exemplo + personalização | 49,5 s |
| `quem-e-seu-guardiao-exus/` | 22 guias de exemplo para Exus + personalização | 82 s |
| `quem-e-a-sua-pombagira/` | 20 guias de Pombagira (9 modelos reais da loja, 11 exemplos) + personalização | 78 s |

## O que tem em cada projeto
- `src/filme.js`: cenas, câmera e textos. `src/cena.js`, `formas.js`, `estado.js`, `feixe.js`, `caminho.js`: motor do montador 3D de guias.
- `src/exus.json` ou `src/pombagiras.json`, `src/textos.json`, `audio/falas.json`: o que é fácil de trocar (guias de exemplo, nomes, frases).
- `linha.py`: tempos de cada fala. `som.py`: efeitos, percussão e mixagem. `voz.py`: tratamento e limitador.
- `servidor.mjs`: abre o Chrome sem janela, recebe os quadros e grava. `grava*.sh`, `junta.sh`, `checa.sh`, `quadros*.sh`: gravar em partes, juntar com o som, validar e tirar folhas de quadros.
- `NOTAS.md` / `ROTEIRO.md`: histórico de cada versão e roteiro por tempo.

## O que NÃO está aqui (o repositório é público)
- Fotos e recortes das peças da loja (`site/assets/`, `site/fotos/`), gravações de voz, efeitos sonoros e vídeos prontos.
- Chaves, nomes de máquinas e o identificador da voz: aparecem como `USUARIO@DESKTOP`, `/caminho/da/chave/...` e `ID_DA_VOZ`.
- `node_modules` e os pacotes montados (`site/filme.js`): refazer com `npm i three esbuild` e `npx esbuild src/filme.js --bundle --format=esm --outfile=site/filme.js`.

Sem esses arquivos o projeto não grava sozinho: serve para reaproveitar o código. Os arquivos completos ficam com a equipe.

## Como gravar (com os arquivos completos)
1. `python3 linha.py` grava os tempos em `site/tempo-*.json`.
2. `bash grava.sh` grava a imagem em partes (Chrome com placa de vídeo; cerca de 6 minutos para 81 s).
3. `python3 som.py loja` e `python3 som.py whats` fazem o som e as legendas.
4. `bash junta.sh loja whats` e `bash checa.sh arquivo.mp4` juntam e validam.

Fontes: DM Serif Display e Nunito Sans (licença OFL).
