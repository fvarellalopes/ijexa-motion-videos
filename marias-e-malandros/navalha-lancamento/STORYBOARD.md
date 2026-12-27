# Maria Navalha — lançamento em 12 segundos

A rosa é o primeiro ponto de atenção. Os planos seguintes apresentam os detalhes em escala grande. A revelação mostra a mesma guia inteira no manequim.

| Tempo | Imagem e movimento | Som |
| --- | --- | --- |
| 0–1,60 s | A câmera parte do chapéu e da rosa. “Olhe de perto” entra por máscara. Uma abertura circular marfim ocupa o quadro e muda o fundo. | Batida grave na abertura, varredura na mudança de cor. |
| 1,60–3,32 s | A foto dos dados pousa em diagonal. “Dados” e “e contas facetadas” entram em dois pesos. | Ataque no pouso do quadro. |
| 3,32–5,20 s | Os dois recortes trocam de direção. A carta ocupa o centro enquanto o quadro anterior sai. Uma faixa vinho atravessa o quadro. | Segundo ataque e varredura para o fundo vinho. |
| 5,20–7,27 s | A foto original aparece numa abertura circular com o chapéu e a rosa. O círculo cresce para preparar a mudança de escala. | Som pontual e subida curta. |
| 7,27–9,12 s | A imagem recua e entrega o plano inteiro. “Maria Navalha” entra em duas linhas por máscara. | Impacto principal quando a imagem começa a recuar. |
| 9,12–12 s | A guia se desloca à direita e a marca oficial abre espaço para “Veja no catálogo”. | Acorde curto e final em queda. |

## Referências e fonte

- [Storyboard do lançamento oficial do HyperFrames](https://github.com/heygen-com/hyperframes-launches/blob/main/hyperframes-launch/STORYBOARD.md) — uma ação dominante por plano, mudança de escala e som ligado à ação.
- [Coleção de lançamentos HyperFrames](https://github.com/heygen-com/hyperframes-launches) — continuidade entre planos e diferenciação de ritmo, transições e tipos.
- [Guia Premium Maria Navalha](https://contasdeijexa.com.br/product/guia-premium-maria-navalha/) — nome e detalhes da peça. As fotos de produto vieram do acervo local, assim como a marca oficial. Os movimentos são de câmera, máscara e composição.

## Editar e exportar

O texto e a ordem dos planos estão em `index.html`, a direção visual em `style.css` e os movimentos em `motion.js`. A trilha original é incluída como WAV. `python3 trilha.py`, com NumPy e SciPy no ambiente Python, recria a trilha.

Abra a prévia via `npx hyperframes@0.10.10 preview`. Exporte com `npx hyperframes@0.10.10 render -o maria-navalha-lancamento.mp4 --quality standard`.
