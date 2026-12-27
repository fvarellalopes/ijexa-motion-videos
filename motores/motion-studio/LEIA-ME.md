# Motion Studio Ijexá

Use esta base para compor em 9:16 a partir de fotos locais. O HTML original é referência visual. O motor local reaproveita as funções de desenho, dispensa navegador e acrescenta as transições. A saída é um MP4 mudo a 24 quadros por segundo. Para voz e trilha, use a montagem habitual e confira o sincronismo depois.

## Onde renderizar

Sempre no PC desktop, nunca no servidor: `bash gerar-no-desktop.sh /caminho/cena.json /caminho/prova.mp4`. O script envia o motor e a pasta da cena, renderiza lá e traz o MP4 de volta. As fotos precisam estar na pasta da cena. O `gerar.sh` recusa rodar no servidor. Se o desktop não responder, espere e avise.

## Como produzir

1. Copie fotos.json para a pasta da entrega, ao lado de fotos oficiais. Ajuste photos em ordem, título, chamada, duração e modelo. Use width 540 para prova e 1080 para entrega. Mantenha o exemplo sintético separado de anúncios. Não use preços ou atributos do HTML como fonte.
2. Na pasta do motor execute `bash gerar-no-desktop.sh /caminho/cena.json /caminho/prova.mp4`. Para reproduzir a demonstração use `bash gerar-no-desktop.sh exemplo.json amostra.mp4`. Em uma cópia nova use Node 24, FFmpeg e `npm ci --prefix . --ignore-scripts` na pasta que contém package-lock.json. Rode `node teste.cjs` para verificar os desenhos dos 12 modelos em quatro tempos.
3. Veja o primeiro quadro, meio de cada troca, repouso e fim. O preenchimento recorta a foto. Se cortar a guia, prepare uma tela com margem antes de inserir. Em círculos e lupas use recortes de detalhe e reserve uma vista inteira. Sem fotos suficientes alguns modelos ampliam a primeira. Confira rótulos, promessas, cores e pingentes. Evite símbolos sem aprovação. Não confunda o halo com outro fio. Revise textos fixos de marca e fontes locais.
4. Confira duração, resolução e áudio com ffprobe. Guarde a configuração, fotos, arquivos cjs, gerar.sh e manifestos na pasta editável e teste a reabertura. Mantenha a base compartilhada intacta.
5. Assets externos do HTML (fontes Cinzel, Cormorant Garamond e Plus Jakarta Sans; Three.js r128; Tailwind) ficam em `assets/` desta pasta, inventário em `assets/ASSETS.md`. O render registra as fontes locais automaticamente. Logo enviada entra por `logo` no JSON da cena. Sem rede dá para rodar o motor; abrir `original.html` offline exige trocar os links pelos arquivos de `assets/`.

## Escolha de cena

- carrossel_reels para foto cheia, vitrine_halo para moldura redonda, arco_solar para arco, catalogo_oferta para preço confirmado, storytelling_axe para texto. Nesses cinco modelos, transitions alterna por troca, inclusive do fim para o início. Use circle_iris para revelar o centro, curtain_ijexa para abrir duas folhas, slide_editorial para deslizar, crossfade_gold para fundir com luz ou flash_axe para um clarão único. Evite clarões repetidos. A troca ocupa o menor valor entre 0,6 s e 35% do tempo por foto.
- mosaico_detalhes e zoom_lupa_detalhe usam geral e dois detalhes. vitrine_4_fotos usa quatro ângulos. split_duplo compara dois. polaroid_atelier, reels_ritmico e vinheta_marca têm coreografia própria.
- Para movimento de foto use cameraMotion com zoom_in, zoom_out, pan_float ou alternate_angles. Em títulos animados use textAnim elegant_rise ou scale_pop. Para atmosfera experimente particlesType god_rays ou incense_smoke. Use uma intenção por vez.
- Para cristais orbitais inclua cristal_lapidado em activeSymbols. Ajuste particleSize e beadCutStyle. O motor usa malhas Three.js, rotação, projeção e luz por face em software. Não simula a refração WebGL do original. Para outros movimentos altere renderThreeJsCrystalLayer na cópia do motor. Para uma gema central veja sample em render.cjs. Nunca substitua a foto real por uma gema genérica.
