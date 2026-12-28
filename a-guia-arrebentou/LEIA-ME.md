# A guia arrebentou. Descarta ou refaz?

Vídeo de orientação com dois lados (casa do João: despacha; casa da Ana: refaz), 66,6 s, vertical. Roteiro em `como-fazer/roteiros-aprovados/a-guia-arrebentou.md`. **Estado em 28/12/2026:** versão 2 (62,0 s) entregue para aprovar; este código é a versão 6, esperando a equipe: polegar inteiro nos dois bonecos (`pol` com três pontos em `src/boneco.js` e `src/ana.js`), "OS DOIS" em destaque com um certo verde de cada lado (`certos` em `src/arrebentou.js`), cena de abertura em que a guia arrebenta e as falas das casas corrigidas a pedido da equipe ("despachada" no João; "descarregada, limpa, refeita e consagrada" na Ana).

**Voz emendada:** quando só uma ou duas frases mudam, gera-se uma leitura inteira nova, cortam-se só essas frases e elas entram na leitura antiga (`audio/vozr/m.wav`, com os cortes novos em `cortes.json`). As outras frases ficam idênticas. Se uma fala crescer, as cenas que se comparam (João e Ana) crescem juntas.

Para gravar, siga [`como-fazer/gravacao.md`](../como-fazer/gravacao.md). Aqui fica só o que é deste vídeo.

## Arquivos
| Arquivo | Para quê |
|---|---|
| `src/arrebentou.js` | O vídeo. É `historia.js` (João e Ana) com um bloco a mais no fim: mesa, pano, contas soltas, trouxinha, fio novo e as funções das cenas |
| `src/boneco.js`, `src/ana.js` | Os bonecos, com dois números novos na mão (`longo`, `leque`). Sem eles, saem iguais aos dos vídeos aprovados |
| `linha-arrebentou.py` | Começo das cenas (`T`), hora de cada frase (`INI`), cortes dentro das cenas, falas em pedaços (`LEG`) e textos fixos (`FIXO`). Gera `site/tempo-arrebentou.json` e as legendas |
| `som-arrebentou.py` | Voz, música e sons |
| `grava-arrebentou.sh`, `junta-arrebentou.sh`, `fim-arr.sh` | Gravar em 6 partes e 2 finais, juntar com o som, conferir |
| `tf-arr.sh`, `testa-arr.sh`, `folhas-arr.sh`, `bordas-arr.py` | Imagens paradas, 3 s de prova, folhas de quadros e medida das bordas |
| `audio/` | As falas e a geração da voz (leitura inteira, depois cortada por frase) |
| `revisoes/` | As duas revisões de design, com cada defeito e a correção |

## Como o filme é montado
- **Cada quadro depende só do tempo.** `filme(t)` escolhe a cena por `TA.T` e desenha; por isso dá para gravar em partes e regravar só uma.
- **Linha do tempo em dois andares.** `filme(t)` é o vídeo sem a abertura (64 s). `filme2(t)` põe a cena de abertura (`cena0`, 4,0 s) na frente e chama `filme(t - 2,6)`. Para tirar a abertura, grave com `filme` e `F=1776; N=1920`.
- **Cenas:** 0 guia arrebenta · 1 mesa com as contas · 2 ponta do fio · 3 João e Ana com a mão no peito, luz que desce e volta · 4 mãos juntam as contas, trouxinha · 5 casa do João · 6 casa da Ana, contas no fio novo · 7 tela dividida · 8 e 9 foto real e botão.
- **Textos:** fala embaixo em pastilha creme (`TA.leg`, y 1500); texto fixo em cima em pastilha vinho (`TA.fixo`, y 215). Nada abaixo de 1.550 px e nada sobre conta, rosto ou foto.

## Truques que deram trabalho (reaproveite)
- **Guia que arrebenta (`preparaCena0`):** monta a guia do montador em cada boneco uma vez, copia a posição de cada conta e do fio, e troca por contas soltas próprias. A queda é calculada antes (gravidade, quique, atrito) e guardada por quadro: o resultado é sempre o mesmo.
- **Dois bonecos na mesma cena:** `q.g.position.x` desloca o boneco; voltar a zero depois de desenhar. A guia do montador só existe para um boneco por vez, por isso as contas da cena 0 são cópias.
- **Mãos vistas de cima (`maosDeCima`):** o corpo é escondido por um plano de corte (z = 122). Esse plano também corta a mesa: se a câmera abrir demais, aparece faixa na borda de baixo.
- **Pose só refeita quando muda** (`q._kp` em `boneco`): sem isso cada quadro refaz a malha e a gravação fica várias vezes mais lenta.
- **Contas que se movem sem atravessar:** `preparaJunta` e `preparaEnfia` calculam o caminho de cada conta. Conferir todos os quadros do trecho, não três instantes.
- **Foto real com aproximação lenta:** `fotoReal(marca, k)` mantém a base da guia parada para ela não sumir no esmaecido.
- **Som:** depois de mudar o volume de uma frase, medir no som pronto. O limitador segura menos uma frase que entra mais baixa (0,65 não bastou; foi 0,5).

## Não está aqui
Motor do montador, servidor de gravação, fontes, catálogo, sons, voz gravada e a foto do final. Veja `como-fazer/gravacao.md`.
