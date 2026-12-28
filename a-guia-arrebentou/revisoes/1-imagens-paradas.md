# Revisão das provas: "A guia arrebentou. Descarta ou refaz?"
Design Critic, 28/12/2026. Tarefa da tela: entender a história sem som e sem achar que uma casa está mais certa. Fonte: 14 quadros do Motion, `roteiro.md` e código do `projeto-v9`. Trabalhei em cópia; nada do Motion foi alterado.

## Veredito
**Pode gravar depois de encaixar este ajuste.** Os obrigatórios estão resolvidos em imagem parada. Falta ver em movimento.

## Obrigatórios (resolvidos no código)
| # | Cena | O que estava errado | O que mudou | Como conferir |
|---|---|---|---|---|
| 1 | 5 e 6 | João de olho arregalado, Ana serena: descartar parecia pior | Rosto comum `entrega`: pálpebra a meio, olhar um pouco baixo e o mesmo meio sorriso. O olho da Ana é menor, por isso o número dela é outro | Cobrir os textos e perguntar quem está preocupado. Resposta esperada: ninguém |
| 2 | 1 | Mãos pareciam punhos | Dedos 24% mais longos e abertos em leque, mão parada fora das contas | No primeiro quadro, contar quatro dedos e o polegar em cada mão |
| 3 | 1 | Fileira de contas sem fio | Um fio só: 11 contas ainda enfiadas, vãos com fio à vista e as duas pontas desfiadas | Ver o fio entre as contas em tela de celular |
| 4 | 8 e 9 | Foto pequena | Foto 24% maior, guia inteira de 74 a 1.224 px. A marca foi para o canto livre ao lado do pescoço | Nenhuma letra sobre as contas |
| 5 | 3, 5, 6 e 7 | Cabeça cortada no alto e nenhum lugar para texto fixo sem cobrir o rosto | Câmera mais aberta, igual para os dois | Cabelo e torço inteiros, texto fixo acima deles |
| 6 | 3 | A sombra do boneco no chão parecia um vulto, bem na fala do "algo ruim" | Chão sem sombra só nesta cena | Nada escuro ao lado do boneco |
| 7 | 5 e 6 | Faltava a mão no peito do fim da cena | Quadros `5b` e `6c`, mesma pose e mesmo rosto para os dois | Os dois terminam sem trouxinha e sem guia |

## Onde ficam os textos
**Duas vozes, dois lugares, duas aparências.**
- **Fala:** embaixo, centro em y 1.500 px. Pastilha creme, letra vinho com serifa, tamanho 100. Uma a quatro palavras por vez, como no João e na Ana.
- **Texto fixo:** no alto, centro em y 215 px. Pastilha vinho, letra creme sem serifa, tamanho 66.
- **Regra contra repetição:** o texto fixo só entra quando a fala parecida já passou ou está terminando.

| Cena | Fala | Texto fixo (entra e sai) | Por quê |
|---|---|---|---|
| 1 | Não tem legenda embaixo | "A guia arrebentou. / Descarta ou refaz?" no alto, inteiro, de 0 a 4,6 s | É a mesma frase: aparece uma vez só e já vale como capa |
| 2 | y 1.500 | "Pode ser só o fio", 8,9 a 11,6 s | Entra depois de "é só o fio que cansou" |
| 3 | y 1.500 | "Na fé de muitas casas, ela protegeu", 14,2 a 19,0 s | Atravessa o corte do João para a Ana |
| 4 | y 1.500, sobre os punhos | "1 Junte" 22,2 a 24,2 · "2 Guarde" 24,2 a 25,5 · "3 Pergunte à sua casa" 25,5 a 28,0 s | Cada passo acompanha a fala. O corte para a trouxinha passou de 25,2 para 24,2 s |
| 5 | y 1.500 | "Casa do João: descarta", 31,4 a 37,0 s | 5,6 s na tela |
| 6 | y 1.500 | "Casa da Ana: refaz", 40,4 a 46,0 s | 5,6 s na tela, igual ao João |
| 7 | "Cada um ouviu / a sua casa." em duas linhas, y 1.364 e 1.500, fica até 51,6 s | Não tem | A fala já é o texto aprovado |
| 8 | y 1.436, sem pastilha | "Enviada sem cruzamento ou consagração" (y 1.512) a cena toda; "Cores, pingentes, firmas, fios e medida:" (y 1.322) a partir de 54,3 s | A lista entra com "a gente monta" e a fala fecha a frase: "do seu jeito." |
| 9 | "E na sua casa:" y 1.314 | "Descarta ou refaz?" y 1.402, a partir de 58,8 s, e botão | Uma frase só, montada em duas partes |

Medido nos quadros: nenhum texto passa de 1.550 px, nem cobre conta ou foto.

## Como mover, do jeito simples
Sem física. Cada quadro depende só do tempo, então dá para gravar em pedaços. Veja `movimentos.jpg`.
- **Cena 4, contas se juntando (22,3 a 24,0 s):** cada uma das 66 contas vai em linha reta até o seu lugar no monte, em caminhos que não se cruzam. As de cima sobem na segunda metade. As mãos fecham em concha no mesmo tempo. Função `junta(t)`.
- **Cena 6, contas no fio (41,9 a 44,0 s):** a agulha fica parada e a fileira anda um passo para a esquerda. A conta sai do pano, vai até a ponta da agulha e corre até as outras. São duas contas, cerca de 1 s cada. Função `enfiando(t)`. Depois vem a mão no peito, de 44,0 a 46,0 s.
- **Cena 5, para ficar igual:** trouxinha até 33,0 s, depois mão no peito.
- **Conferido por cálculo, a 30 quadros por segundo:** nenhuma conta atravessa outra.

## Como encaixar
1. Na raiz de uma cópia do `projeto-v9`: `patch -p1 < codigo/ajuste.patch`. Ou copie `codigo/src/` e `codigo/linha-arrebentou.py` por cima.
2. Rode `python3 linha-arrebentou.py c provas/legendas`. Ele grava os tempos das falas e dos textos fixos. O SRT continua igual ao aprovado.
3. Para um quadro: a lista `QUADROS` guarda `[tempo, desenho]`. Para gravar, chame o desenho da cena com o tempo do quadro e depois `textos(t)`.

- **`boneco.js` e `ana.js`** ganharam dois números opcionais na mão: `longo` e `leque`. Sem eles, a malha sai idêntica à aprovada (três poses de cada boneco, diferença zero).
- **Falta o Motion fazer:** o laço que grava as 9 cenas em sequência, as passagens entre poses e a luz da cena 3 baixando e voltando. O fundo vai de `0x4f8f84` a `0x2f5952` e volta; a luz do boneco não muda.

## Sugestões
- **Cena 1:** deixar uma única conta rolar e parar no primeiro segundo. As mãos ficam imóveis.
- **Cena 6:** se duas contas parecerem lentas na gravação, usar três (trocar `* 2` por `* 3` em `enfiando`).
- **Cena 9:** no WhatsApp, o botão pode descer uns 40 px, porque lá não há botões por cima.

## Não conferido
- Movimento gravado, passagem entre cenas, voz e som.
- Quadros na qualidade final: as provas saíram em 1080×1920 com suavização menor que a da gravação.
- Os botões do TikTok sobre a tela: 1.550 px e a faixa do alto são estimativas.
- A reação de alguém de terreiro às cenas 1, 3, 5 e 6.
- A mão no peito ainda cobre algumas contas da guia velha na cena 3. Mantive, porque o gesto está no roteiro.
