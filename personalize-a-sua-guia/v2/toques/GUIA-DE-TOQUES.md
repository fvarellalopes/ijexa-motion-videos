# Guia de toques para os vídeos da Contas de Ijexá

**Regra principal:** na Umbanda não existe um toque único e obrigatório por entidade. Quem define é o ponto cantado, o ogã e a casa. O que existe é preferência, e ela aparece quando se conta. Nunca escrever num vídeo "este é o toque de fulano".

## O que é cada toque

| Toque | Como soa | Andamento medido | Quando usar |
|---|---|---|---|
| **Samba de cabula** (cabula, "samba", angola) | balançado, gingado, 4 tempos | 88 a 120 bpm | Exu, Pombagira, Ciganas, Malandros, Baianos, Boiadeiros, Caboclos, Erês |
| **Congo de ouro** (congo) | firme, para a frente, 4 tempos | 118 a 126 bpm | Exu, Xangô, Iansã, Ogum; peças de força |
| **Barravento** | o mais rápido e quente, ternário (12/8) | 143 a 154 bpm | Iansã, chamadas, descarrego; vídeo curto e intenso, com pouca fala |
| **Ijexá** | suave, cadenciado, agogô de duas campanas | bem cadenciado | Oxum, Iemanjá, Oxalá, Logun Edé, Nanã; peças calmas |
| **Nagô** | marcado e simétrico | de lento a médio | giras de caboclo, marinheiros, firmeza; base neutra |

Andamentos: cabula, congo e barravento medidos em gravações de um terreiro angola (UnB, 2017).

## Desenho de cada toque

O = tum (aberto) · X = tá (tapa) · - = preenchimento · . = silêncio · agogô: A aguda, G grave

| Toque | Atabaque | Agogô ou gã |
|---|---|---|
| Samba de cabula | `O X - X  O X X O  O - X X  X O - O` | `. G . G  . G G .  G . G G  . G . G` |
| Congo de ouro | `O . - X  X . - O  O . - X  X X - O` | `G . . G  . . G .  . . G .  G . . .` |
| Barravento | `O - X  X - O  O - X  X - O` | `G . G  . G .  G G .  G . G` |
| Ijexá | `X . . .  X . O .  X . . .  X . O .` | `A A . G  . G G .  A . A .  G . G .` |
| Nagô | `O - X X  O X X O` | (sem fonte) |

No nosso código, o atabaque rum é uma versão simplificada: no terreiro ele improvisa. O congo e o cabula tocam a 110 bpm para casar com os cortes, então o congo fica um pouco mais lento que o medido.

## O que os pontos mostram

Caderno do Terreiro Pai Jacó: 851 pontos com o toque marcado. Contagem automática de pontos que citam cada nome (um ponto pode citar mais de um):

| Nome | Samba/cabula | Congo | Ijexá | Barravento | Nagô |
|---|---|---|---|---|---|
| Cigana e Cigano | 20 | 4 | 2 | | |
| Tranca Rua | 20 | 4 | | | |
| Tiriri | 5 | 2 | | | |
| Caveira (todos) | 6 | 3 | | | |
| Capa Preta | 1 | 1 | | | |
| Oxum | 27 | 14 | 32 | | 1 |
| Iemanjá | 39 | 11 | 32 | 1 | 3 |
| Oxalá | 63 | 16 | 37 | | 3 |
| Iansã | 51 | 32 | 15 | 7 | 7 |
| Xangô | 73 | 46 | 15 | 1 | 3 |
| Ogum | 64 | 17 | 9 | | |
| Oxóssi | 50 | 14 | 16 | | 2 |

É a prática de uma casa, não uma lei. No candomblé ketu a ligação entre toque e orixá é mais forte (alujá com Xangô, igbin com Oxalá). Esses toques ainda não foram montados aqui.

## Escolha para esta leva

| Guia | Toque | Por quê |
|---|---|---|
| Exu Capa Preta | congo de ouro | o caderno marca o ponto dele como samba ou congo |
| Exu Tiriri | samba de cabula | maioria no caderno e nos dois pontos do site Toques de Umbanda |
| Exu Caveira | congo de ouro | Toques de Umbanda marca congo; no caderno há os dois |
| Exu Tranca Rua | samba de cabula | maioria no caderno; a UFC registra um ponto dele com batida de samba |
| Pombagira Cigana | samba de cabula, com palmas | três pontos de Cigana da Escola de Ogans; maioria no caderno |

## Como gerar

1. O gerador de som do Codex **não garante o desenho do toque**. Usar só para batidas avulsas e efeitos.
2. `toques.py` toca as batidas de `batidas/` na ordem certa: `python3 toques.py cabula 24 saida.wav`.
3. `../cristais-10mm-2412/projeto/som_toques.py` junta toque, efeitos e narração no vídeo.
4. Antes de publicar, alguém de terreiro (de preferência um ogã) precisa ouvir.

## Fontes

- Candemil, Revista da Abem, 2021: https://doi.org/10.33054/abem20212908 (tablaturas de umbanda)
- Claves Afro-Brasileiras, UNIRIO: https://www.unirio.br/proemusCol/turma-de-2021-1/PRODUTO_PROEMUS_PBF_CLAVES_AFROBR_FINAL.pdf
- Malagrino, UnB, 2017: https://repositorio.unb.br/bitstream/10482/32324/1/2017_LeonardoFran%C3%A7aMalagrino.pdf (andamentos)
- Letícia Francisco, UFRGS, 2023: https://lume.ufrgs.br/bitstream/handle/10183/273737/001198382.pdf (não há toque fixo por orixá na Umbanda)
- Brayner, UFC, 2025: https://repositorio.ufc.br/bitstream/riufc/81309/3/2025_dis_cbabrayner.pdf
- Terreiro Pai Jacó: https://www.paijaco.org.br/pontos/pontos.pdf
- Toques de Umbanda: https://toques-de-umbanda.webnode.page/exu-e-pomba-gira/
- Escola de Ogans: https://www.pontosdeumbanda.com.br/category/ciganos
