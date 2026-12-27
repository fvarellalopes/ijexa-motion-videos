# "Personalize a sua guia" em 3D (26/12/2026)
Pedido da equipe: vídeo 3D com as peças da guia sendo trocadas, som em cada troca, narração e legenda; termo "personalizar"; 6 escolhas (cores, sequência, entremeios, firma, pingentes, número de fios). Roteiro aprovado ("Aprovado. Renderiza pra vermos"). NÃO PUBLICAR sem OK.
- Roteiro e storyboard aprovados: ../compartilhado/roteiro-troca-3d-2612/ (versão anterior em versao-1/).
- `projeto/src/filme.js`: cenas, câmera e textos; cada quadro depende só do tempo. Usa as formas e peças do montador 3D do site (cópias de cena.js, formas.js, estado.js, feixe.js, caminho.js, de 25/12).
- O fio e a ordem das contas seguem a foto da loja da Guia Premium Exu Tranca Ruas: `caminho_foto.py` e `conta_foto.py` geram `src/foto5.json` e `src/marcas5.json`.
- Tempos: `linha.py` (a partir da voz) grava site/tempo-*.json. Som: `som.py`. Efeitos: pasta sons/ (feitos com IA para o montador).
- Montar: `node_modules/.bin/esbuild src/filme.js --bundle --format=esm --outfile=site/filme.js`. Prova: `bash ve.sh loja 330 1.2 2.6`. Gravar, só no desktop: `bash grava.sh loja whats`, `python3 som.py loja|whats`, `bash junta.sh loja whats`, `bash checa.sh arquivos`.
- Voz: clone do locutor, modelo gratuito, sem licença para anúncio pago confirmada. Leituras loja-d e whats-a.
- Os 7 fios são do Brajá de Exu 7 Fios (modelo do próprio montador), com o nome na tela.

## Segunda versão (projeto-v2/, entrega-v2/ no desktop)
Pedido: em vez de enumerar 6, falar em várias opções; passar por várias peças em cada parte até a final; incluir tipo do cristal (leitoso, transparente, irisado, normal).
- Listas de peças e nomes no começo do roteiro em `src/filme.js` (CORES, TIPOS, ENTS, FIRS, PINS). Todas do montador, menos: cristal leitoso e irisado (materiais novos em `src/formas.js`, irisado inspirado nas fotos da Pombagira Sete Saias e da Maria Navalha), prata e verde ajustados.
- `linha.py` corta a leitura só nas pausas e abre um respiro entre as opções. Leituras loja-a e whats-d.
- Firma com búzio: o recorte tem uma falha na ponta; vai com um cilindro preto por trás.

## Terceira versão (projeto-v3/, entrega-v3/ no desktop)
Pedido: o vídeo não pode dar a impressão de limite. Temos todas as cores e quantos fios a pessoa quiser.
- "alguns exemplos" no topo de cada parte; "E todas as outras" (guia com 15 cores), "E muitos outros/outras" com peças extras passando depressa (listas ENTX, FIRX, PINX), fios 1, 2, 3, 5 e brajá de 7 com "Quantos você quiser".
- Leituras loja-c e whats-b.

## Quarta versão (projeto-v4/, entrega-v4/ no desktop), com o Design Critic
Pedido: bem chamativo e impactante, transições 3D, sons, trilha. Direção do Design Critic (27/12): 46,5 s a 120 bpm, tempos fixos em `linha.py` (não seguem mais a voz), cenas de detalhe em fundo escuro (uniforme `uEsc` em formas.js + luz de contorno), 2 mergulhos, 2 explosões, clarão só na batida em 2 e 34 s, parada da música de 33 a 34 s, foto final grande com um botão. Sem giro de 360° e sem lista de números de fios. Leituras loja-a e whats-d. Som: `som.py` (samba de cabula contínuo, impactos graves em 2, 10, 22 e 34 s).

## Vídeo "conexão + personalização" (projeto-v5/), 27/12/2026
Roteiro aprovado ("Bora gente"): ../compartilhado/roteiro-conexao-personalize-2712/roteiro.md. Frase A e oito nomes fáceis de trocar (audio/falas.json e listas no começo do filme).
- `maos/`: cópia da cena das mãos do protótipo do Site Ijexá, com modo de gravação (`maos/cap.js`, página site/maos.html, `node servidor.mjs maos pg=maos.html T=...`). Sem pingente, fundo escuro.
- Narração gravada (leitura loja-b, a mesma para as duas versões) e tempos em `linha.py`.
- `loja-fotos/`: fotos da loja das 8 peças escolhidas, para conferir os modelos 3D.
- Modelos escolhidos: Oxum guia-de-protecao-de-oxum-dourada, Iemanjá guia-luxo-iemanja-rosa-branca, Oxóssi guia-luxo-oxossi, Oxalá guia-luxo-oxala, Tranca Ruas guia-premium-exu-tranca-ruas, Pombagira guia-luxo-pombagira, Pretos-velhos guia-de-cristais-preto-velho, Caboclos guia-luxo-caboclo.
- Gravado em 27/12 no servidor reserva (desktop desligado), sem instalar nada lá: tudo roda no contêiner `motion-ijexa:1` (receita em `/caminho/no/servidor/motion-ijexa/img/Dockerfile`), arquivos em `/caminho/no/servidor/motion-ijexa/`. Sem placa de vídeo: uns 3 a 4 s por quadro.
- Como refazer: `bash no-servidor.sh "bash grava5.sh"` (mãos 0 a 8 s e 40 a 43 s pela página `site/maos.html`, movida por `maos/cap.js`; meio 8 a 40 s e os dois finais por `src/filme.js`), depois `python3 som.py loja` e `whats`, `bash junta.sh loja whats`, `bash checa.sh ...` (todos dentro do contêiner). Com o desktop ligado, os mesmos comandos servem por `no-desktop.sh`.
- Frases e os oito nomes: `src/textos.json`. Falas: `audio/falas.json`. Tempos: `linha.py`.
- Design Critic liberou as mãos e bloqueou o rodapé tapando pingentes (Pombagira, Caboclos). Corrigido em `poeModelo`: o enquadramento agora mede contas e pingentes e cabe tudo entre y=505 e y=1550. Ficaram de fora, por serem opcionais: passagem das mãos para o claro por tom mel (7,5 s), brilho das mãos aos 41 s, dourado do Tranca Ruas. Os dois lacinhos bronze dos Caboclos ficaram, porque a regra é não tirar pingente do modelo.

## v5b (27/12, manhã): narração revista, gravada no PC desktop
- Pedido da equipe: falas pareciam cortadas, rápidas e sem tempo entre elas.
- Leitura nova (`audio/gera2.py`, uma frase por linha, velocidade 0,9, modelo gratuito, voz do locutor): `audio/voz2/f.wav`; cortes em `audio/voz2/cortes.json` (`audio/corta2.py`).
- `linha.py`: novos tempos, folga mínima de 0,6 s entre falas; vídeo com 49,5 s (mãos finais 40 a 44,5 s; final 44,5 a 49,5 s). `som.py`: cada fala leva até 0,10 s antes e 0,32 s depois; percussão e efeitos baixam mais sob a voz. `bordas.py` confere as bordas.
- Gravar no desktop: `bash no-desktop.sh "bash grava6.sh"`, `python3 som.py loja|whats`, `bash junta.sh loja whats`, `bash checa.sh ...`. Cerca de 5 minutos. Versões antigas: `som-v5a.py`, `linha-v5a.py`, `grava5.sh`.
