# Vídeos em motion da Contas de Ijexá: código-fonte

**Vai criar um vídeo novo? Comece por [`como-fazer/COMECE-AQUI.md`](como-fazer/COMECE-AQUI.md):** o caminho inteiro, o modelo de roteiro, as regras de imagem e a lista de conferência.

Código dos vídeos 3D feitos em navegador (three.js) e gravados quadro a quadro. Cada quadro depende só do tempo, então o mesmo vídeo pode ser regravado igual.

| Pasta | Vídeo | Duração |
|---|---|---|
| `personalize-a-sua-guia/v1` a `v4` | "Personalize a sua guia": as peças da guia sendo trocadas | 46,5 s (v4) |
| `conexao-e-personalizacao/` | Mãos do médium e da entidade + oito guias de exemplo + personalização | 49,5 s |
| `quem-e-seu-guardiao-exus/` | 22 guias de exemplo para Exus + personalização | 82 s |
| `quem-e-a-sua-pombagira/` | 19 guias de Pombagira (8 modelos da loja, 2 fotos reais, 9 exemplos) + personalização | 76 s |
| `a-guia-do-joao/` | "A guia do João" e "A guia da Ana": história com personagem, os dois no mesmo projeto | 100,5 s e 102,1 s |
| `a-guia-arrebentou/` | "A guia arrebentou. Descarta ou refaz?": orientação com dois lados, João e Ana, com a guia arrebentando na abertura | 64,6 s |
| `a-guia-do-joao-teste-10s/` | Teste de estilo: boneco feito por código com a guia do montador vestida | 10 s |

## Projetos anteriores (novembro e dezembro de 2026)
Um nome por pasta. Versões do mesmo vídeo terminam em `v1`, `v2`...

| Pasta | O que tem |
|---|---|
| `exu/` | Brajá de Exu 7 Fios (3 montagens), Brajá Premium Exu (4 montagens e 2 vozes), Brajá 3 Fios e Guia Luxo Exu, "Exu: força", Exu usando a guia, Exus e Pombagiras |
| `marias-e-malandros/` | Maria Navalha (lançamento, anúncio, curiosidade, reel), Sete Saias, "Sua Maria precisa de uma guia?", "Qual Maria é a sua?", "Qual seu Zé é o seu?", Marias em SVG |
| `loja/` | Imperial, entidade, movimento, cristais 10 mm, lançamentos de dezembro, dez vídeos de novembro, guias Luxo e Premium, funil, Reel da Virada 2027, reel 223 contas |
| `explicativos/` | Como encomendar, guias personalizadas, como fechar a guia (3D e a primeira versão em 2D), "Personalize sua guia" em 2D |
| `catalogo/` | Um projeto por produto (164) em `produtos/` e os programas que montam o lote |
| `estudos/` | Testes de câmera 3D, cristais e comparação de ferramentas |
| `motores/` | Peças para reaproveitar: Motion Studio (efeitos e transições), toques de atabaque, sons |

Nesses projetos as bibliotecas prontas também ficaram de fora (GSAP, Three.js): baixe do site oficial ou por `npm`. Preços e textos são da data de cada vídeo; confira antes de reutilizar.

## O que tem em cada projeto em 3D
- `src/filme.js`: cenas, câmera e textos. `src/cena.js`, `formas.js`, `estado.js`, `feixe.js`, `caminho.js`: motor do montador 3D de guias.
- `src/exus.json` ou `src/pombagiras.json`, `src/textos.json`, `audio/falas.json`: o que é fácil de trocar (guias de exemplo, nomes, frases).
- `linha.py`: tempos de cada fala. `som.py`: efeitos, percussão e mixagem. `voz.py`: tratamento e limitador.
- `servidor.mjs`: abre o Chrome sem janela, recebe os quadros e grava. `grava*.sh`, `junta.sh`, `checa.sh`, `quadros*.sh`: gravar em partes, juntar com o som, validar e tirar folhas de quadros.
- `NOTAS.md` / `ROTEIRO.md`: histórico de cada versão e roteiro por tempo.

## O que NÃO está aqui (o repositório é público)
- Fotos e recortes das peças da loja (`site/assets/`, `site/fotos/`), gravações de voz, efeitos sonoros e vídeos prontos.
- Nas pastas antigas, `ID_REMOVIDO`, `LINK_REMOVIDO` e `data:REMOVIDO` marcam o que foi tirado.
- Chaves, nomes de máquinas e o identificador da voz: aparecem como `USUARIO@DESKTOP`, `/caminho/da/chave/...` e `ID_DA_VOZ`.
- `node_modules` e os pacotes montados (`site/filme.js`): refazer com `npm i three esbuild` e `npx esbuild src/filme.js --bundle --format=esm --outfile=site/filme.js`.

Sem esses arquivos o projeto não grava sozinho: serve para reaproveitar o código. Os arquivos completos ficam com a equipe.

## Como gravar (com os arquivos completos)
1. `python3 linha.py` grava os tempos em `site/tempo-*.json`.
2. `bash grava.sh` grava a imagem em partes (Chrome com placa de vídeo; cerca de 6 minutos para 81 s).
3. `python3 som.py loja` e `python3 som.py whats` fazem o som e as legendas.
4. `bash junta.sh loja whats` e `bash checa.sh arquivo.mp4` juntam e validam.

Fontes: DM Serif Display e Nunito Sans (licença OFL).
