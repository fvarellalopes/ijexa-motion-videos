# Revisão da versão 1: "A guia arrebentou. Descarta ou refaz?"
Design Critic, 28/12/2026. Tarefa: a pessoa entende a história sem som, sem susto e sem achar que uma casa está mais certa. Fonte: os dois MP4 prontos (1.860 quadros cada, bordas medidas em todos), `roteiro.md` e o código do `projeto-v9`. Nada do Motion nem de `video-v1/` foi alterado.

## Decisão: Precisa corrigir
São sete correções obrigatórias (seis na imagem e uma no som), todas pequenas e já escritas no código. Falas e ordem das cenas não mudam. Veja `antes-e-depois.jpg`.

## Obrigatório (`codigo/1-obrigatorio.patch`)
| # | Segundo | O que se vê | Correção |
|---|---|---|---|
| 1 | 0,0 a 2,4 | Cena 1: faixa preta embaixo, de 10 px até 1 px | **Aumentar a mesa não resolve.** Ela já tem 3 m. Quem a corta é o plano que esconde o corpo do boneco (`clippingPlanes`, z = 122), e a câmera aberta passa dele. Em `cena1`: `deCima(409, lerp(570, 558, cl(t / 4.6)))` |
| 2 | 19,0 a 19,8 | Cena 4: o mesmo defeito, em faixa clara de 4 px até 1 px | Em `junta`: `deCima(409, ALT.j)` |
| 3 | 0,0 | A conta que rola começa debaixo de um dedo. O roteiro diz "sem tocar", e este é o quadro de capa | `preparaRola` agora escolhe um caminho que começa no pano livre, a 20 mm da mão |
| 4 | 23,0 a 24,0 | Cena 4: contas entram na mão; aos 23,2 s uma aparece através do dedo. **Este erro veio do meu ajuste anterior**, que conferi em só três instantes | As 3 contas soltas da frente começam longe das mãos. Em `CONCHA`: `lerp(168, 160, u)` e `alt: 60` |
| 5 | 11,6 a 12,4 | Cena 3: João de olho arregalado antes de fechar os olhos. É o mesmo susto que tiramos da cena 5 | Em `cena3`, trocar `RO(q).neutro` por `caraEntrega(q)`. Vale para João e Ana |
| 6 | 53,9 a 62,0 | A foto se aproxima e a base da guia desce para dentro do esmaecido: as últimas contas ficam apagadas. A guia precisa aparecer inteira | Em `fotoReal`: `y0 = 24 - (k - 1.065) * 1127`. A base fica parada em 1.224 px. A marca vai para x 150, y 98 e 154, para não encostar no ombro |

**7. No som:** entre 33,0 e 36,1 s, "Ela segurou no lugar dele, então ninguém monta de novo" está cerca de 4 dB acima da outra frase do João e das duas da Ana (−13,3 contra −17,4, −17,0 e −17,1). O motivo do João soa mais enfático. Em `som-arrebentou.py`, depois do cálculo de `g`: `if iv==8: g*=.65`. Medi, não ouvi. Só refaz o som.

## Sugestão (`codigo/2-sugestoes.patch`, depois do primeiro)
| Segundo | O que se vê | Correção |
|---|---|---|
| 42,1 e 43,1 | Uma conta passa por cima das outras por uns 0,15 s. Não há invasão entre elas, mas elas parecem grudar, principalmente aos 43,1 s | Usar as contas da direita, que têm caminho livre: `ordem = [7, 3]`, saindo primeiro para o lado e depois para cima |
| 28,9 a 33,0 e 37,9 a 41,9 | João e Ana ficam cerca de 4 s sem piscar | Duas piscadas para cada um, no mesmo ponto da cena: 2,0 e 4,1 s depois do começo |
| 10,4 a 11,3 | A câmera para antes do fim da cena 2 | `lerp(166, 150, v)`: chega devagar até o corte |

Também dá para deixar para outra vez: de 28 a 32 s sobra uma lasca dos sapatos do João na borda de baixo.

## Respostas aos sete pontos
1. **Conta da cena 6:** movimento correto, leitura confusa. Não bloqueia, mas vale corrigir.
2. **Luz da cena 3:** aprovada. Só o fundo escurece de verdade, o rosto continua claro e a descida é suave, sem piscar. Não há vulto nem sombra no chão. Descer uma vez para cada um ajuda na igualdade.
3. **João e Ana:** o tempo (9 s), a música, o enquadramento e o texto fixo (5,6 s) são iguais. A diferença de 4 s e 2 s na mão no peito não pesa: o gesto cai na segunda frase dele e no fecho da dela, e a Ana tem as contas no lugar. Não mexer. O que desequilibra é a voz mais forte do João e o olhar arregalado na cena 3.
4. **Trechos parados:** em 0 s não atrapalha, porque a conta rola e a pergunta já está na tela. Em 4,2 s some com a correção 1. O de 10,6 s é a sugestão da cena 2.
5. **Textos:** conferi as 44 legendas e os textos fixos, um a um. Grafia certa, falas iguais ao roteiro, contraste de 8,8 para 1 ou mais. Na versão TikTok, tudo fica acima de 1.550 px, e as falas ficam à esquerda dos botões (estimativa). O menor texto é "Enviada sem cruzamento ou consagração", com 40 px: legível.
6. **Pedidos anteriores:** entraram todos. O defeito 4 estava no que eu mesmo entreguei.
7. **Guia inteira e personalização:** a guia velha aparece inteira e comprida na cena 3, com a mão sobre um trecho dela. A foto final precisa da correção 6. "Cores, pingentes, firmas, fios e medida: do seu jeito" aparece de 54,3 a 57,2 s, e a legenda do post repete.

**Bordas das outras cenas:** sem faixa preta em cima, embaixo ou dos lados, nas duas versões, fora as cenas 1 e 4.

## O que gravar de novo
Pelas partes que o Motion já usa:

| Parte | Trecho | Só obrigatório | Com sugestões |
|---|---|---|---|
| 0 | 0 a 9,5 s | gravar | gravar |
| 1 | 9,5 a 19,1 s | gravar | gravar |
| 2 | 19,1 a 28,6 s | gravar | gravar |
| 3 | 28,6 a 38,1 s | **reaproveitar** | gravar |
| 4 | 38,1 a 47,7 s | **reaproveitar** | gravar |
| 5 | 47,7 a 57,2 s | gravar | gravar |
| Dois finais | 57,2 a 62,0 s | gravar | gravar |

**Recomendo os dois ajustes e a gravação inteira:** a primeira levou cerca de 7 minutos no desktop. Só com os obrigatórios: `SO="0 1 2 5" bash grava-arrebentou.sh`. Depois, refazer o som e juntar.

**Como encaixar:** numa cópia do `projeto-v9`, `patch -p1 < 1-obrigatorio.patch` e, se quiser, `patch -p1 < 2-sugestoes.patch`. Os dois encaixam na versão atual, conferido.

**Antes de mandar:** olhar os segundos 0,0, 11,9, 19,0, 23,0 a 24,0 (todos os quadros), 42,1, 43,1 e 61,9.

## Como conferi as correções
- **Imagens paradas do código corrigido**, neste servidor, sem gravar vídeo: borda coberta, olhar calmo, foto inteira.
- **Cálculo da cena 4 nos 52 quadros:** nenhuma conta chega a menos de 6 mm da mão nem entra em outra. Na versão 1, entravam até 6,9 mm na mão.
- **Cálculo da cena 6 nos 64 quadros:** nenhuma conta solta passa por cima de outra.

## Não conferido
- Som ouvido: voz, pronúncia, música e contas. Só medi volume.
- O vídeo corrigido em movimento.
- Os botões reais do TikTok por cima da tela.
- Alguém de terreiro ver as cenas 1 e 3.
