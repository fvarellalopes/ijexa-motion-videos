# Personalize sua guia | Contas de Ijexá

Reel vertical de 23,6 segundos sobre personalizar uma guia. As peças foram recortadas das fotos
do catálogo (fundo do busto removido) e aparecem soltas sobre o fundo escuro da marca. Na cena
central, um fio dourado é desenhado e 28 contas reais entram uma a uma; depois todas as contas
trocam de cor e três pingentes se substituem no mesmo lugar.

| Tempo | Cena |
| --- | --- |
| 0–3 s | “Quer personalizar uma guia?” sobre o pingente de rosa da Guia Luxo Oxum. |
| 3–5,8 s | “Sua entidade precisa de uma guia?” sobre o pingente de sereia da Guia Premium Maria Navalha. |
| 5,8–13,2 s | Montagem: fio, contas uma a uma, troca das contas (cores) e troca de pingentes. |
| 13,2–16,4 s | Guia Luxo Oxum inteira. |
| 16,4–19,6 s | Guia Premium Maria Navalha inteira. |
| 19,6–23,6 s | Marca e endereço para personalizar. |

O roteiro completo, cena a cena, está em `roteiro.md`.

## Como foi feito

- `scripts/recortes.py` tira o fundo das peças inteiras (fundo branco + busto preto) e grava em
  `assets/generated/recortes/`.
- `scripts/elementos.py` recorta contas, pingentes e firmas das fotos macro, com 2× de ampliação
  e nitidez, para não ficarem macios no quadro.
- `scripts/audio-v3.py` monta a trilha: música em loop, um tique por conta que entra e um toque
  de vidro nos pingentes.
- `scripts/hyperframes.sh` copia os assets para a pasta de trabalho e renderiza com HyperFrames
  0.9.65 em `out/personalize-sua-guia-v4.mp4`.
- A composição fica em `src/hyperframes/index.html` (tempos e movimento) e `src/hyperframes/estilo.css`
  (enquadramento e tipografia).

## Aviso

A cena de montagem é uma demonstração de combinação feita com peças reais de modelos diferentes.
Não é a foto de um produto do catálogo.

- [Catálogo de personalização](https://personalizar.contasdeijexa.com.br/)
- [Guia Luxo Oxum](https://contasdeijexa.com.br/product/guia-luxo-oxum/)
- [Guia Premium Maria Navalha](https://contasdeijexa.com.br/product/guia-premium-maria-navalha/)
- [Guia Premium Exu Tranca Ruas](https://contasdeijexa.com.br/product/guia-premium-exu-tranca-ruas/)
