# VSL v3 — Brajá de Exu 7 Fios · "O fio que atravessa a peça"

## Objetivo
Versão mais rica da VSL v2 (aprovada como fallback), mantendo o pipeline local comprovado
(HTML + GSAP → Chromium headless → FFmpeg) e elevando o acabamento de motion design.

## Formato e entrega
- 1080×1920, 30 fps, 38,4 s, MP4 H.264 + AAC 48 kHz, legendas queimadas.
- Áudio: reaproveitar `assets/audio/master.wav` da v2 (voz + trilha + mix já aprovados).
- Quadro 0 mostra a peça (thumbnail do feed). Nada preto/vazio na abertura.
- Pasta própria `Exu-VSL-v3/`; v2 permanece intacta.

## Direção de arte
- Continuidade editorial: um fio de luz (linha dourada de 1–2 px) atravessa a composição
  de cena a cena e termina no CTA, sublinhando "Chame a Contas de Ijexá" e contornando a logo.
- Regra do fio de luz: é grafismo de luz na CAMADA DE FUNDO (z-index abaixo de qualquer
  foto). Nunca passa por cima da peça, nunca desenha um segundo cordão na joia.
- Moldura editorial: ticks de canto, contador de cena (01/06…), filete do topo, "07" gigante
  vazado no gancho. Paleta e tipografia da marca (ouro/vinho/creme, Bodoni + Manrope).

## Cenas (herdam cortes da v2)
| Início | Dur | Cena | Enriquecimento v3 |
|---|---|---|---|
| 0,0 | 6,0 | Gancho 7 fios | parallax (número atrás, painel na frente), brilho varrendo a foto, ticks de canto |
| 6,0 | 4,5 | Peça contínua | régua de 7 fios animada ponto a ponto, foto inteira (contain, sem cortar a base) |
| 10,5 | 4,6 | 4 caveiras | chips pulsando em sincronia com a narração, "04" vazado |
| 15,1 | 6,8 | Tridente → chave/cartola → pingentes | 3 cartões alternando entrada esquerda/direita com legenda de margem |
| 21,9 | 8,2 | Personalização | foto real full-bleed + véu + poeira dourada (mantido) |
| 30,1 | 8,3 | CTA | fio de luz chega, desenha o sublinhado e os anéis da logo |

## Regras de produto (invioláveis)
- Só as 4 fotos oficiais reais. Sem IA, sem deformar, sem ângulo que a foto não mostra.
- A brajá é UMA peça contínua: nada de segundo colar, volta curta, pingente movido/duplicado.
- A peça inteira aparece (contain); o trecho inferior nunca é cortado.
- Sem preço, prazo, promessa espiritual ou personalização garantida.
- CTA: WhatsApp + contasdeijexa.com.br; nota única "enviada sem consagração".
- Legendas idênticas à locução (legendas.js da v2, 45 px Manrope, faixa 168–1330 px).

## QA
- `node render.cjs qa`: margens (40/1040/60/1700) e sobreposições por amostragem de 0,4 s.
- Novo: `qa-frame0` confere que o painel da peça está visível e opaco no quadro 0.
- Novo: checagem de camada — `.fio-luz` tem z-index menor que `.painel/.faixa/.foto`.
- Contato visual: folha de contato do piloto para o Design Critic antes do render final.
- Saída final: MP4 + projeto editável; intermediários (`quadros/`) limpos após o encode.
