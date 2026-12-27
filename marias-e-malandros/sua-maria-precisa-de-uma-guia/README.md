# Sua Maria precisa de uma guia? | Contas de Ijexá

Reel vertical de 23,6 segundos sobre referências de guias para Marias. A abertura pergunta
“Sua Maria precisa de uma guia?”, a montagem troca miçangas e pingentes peça a peça e o final
apresenta Maria Padilha, Maria Navalha, Maria Mulambo e Maria Padilha das Almas.

| Tempo | Cena |
| --- | --- |
| 0–2,8 s | Gancho com rosa vermelha. |
| 2,8–5,8 s | Referência de Maria Padilha. |
| 5,8–11,8 s | Fio, miçangas, rosas e pingentes de guias fotografadas no manequim em stop motion. |
| 11,8–19,6 s | Troca entre quatro referências de Maria. |
| 19,6–23,6 s | Marca e endereço para personalizar. |

O roteiro completo está em `roteiro.md`.

## Como foi feito

- `scripts/recortes.py` tira o fundo das fotos reais e grava PNGs transparentes em `assets/generated/recortes/`.
- `scripts/elementos.py` prepara miçangas, rosas, firmas e pingentes a partir das fotos de manequim das Marias.
- `scripts/audio-v3.py` fornece a trilha instrumental e os sons de troca já aprovados.
- `scripts/hyperframes.sh` executa a checagem e renderiza o MP4.
- A composição fica em `src/hyperframes/index.html` e `src/hyperframes/estilo.css`.

## Aviso

A cena de montagem é uma demonstração de combinação feita com peças reais de modelos diferentes.
Não é a foto de um produto final do catálogo. Não são usados elementos de Oxum nesta versão.

- [Catálogo de personalização](https://personalizar.contasdeijexa.com.br/)
- [Guia Premium Maria Navalha](https://contasdeijexa.com.br/product/guia-premium-maria-navalha/)
- [Guia de Cristais Maria Padilha das Almas](https://contasdeijexa.com.br/product/guia-de-cristais-maria-padilha-das-almas/)
