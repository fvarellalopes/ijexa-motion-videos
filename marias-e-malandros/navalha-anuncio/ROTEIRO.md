# Maria Navalha — versão de anúncio

Vertical, 13,2 segundos, com tipografia animada e trilha original. A pergunta “O que você mudaria?” leva do modelo real ao atendimento de personalização.

| Tempo | O que o espectador vê | Função |
| --- | --- | --- |
| 0–2,4 s | A guia inteira no manequim, já no primeiro quadro. “O que você mudaria?” completa a abertura. | Parar com a peça e abrir uma pergunta. |
| 2,4–7,5 s | Enquadramentos da própria foto mostram dados brancos, cartas em dourado, chapéu e rosa. A moldura gira e muda de escala, com cortes na batida. | Dar evidência visual do acabamento do modelo de referência. |
| 7,5–10,3 s | Cor, medida e acabamento entram em sequência sobre o modelo real. | Mostrar decisões que podem ser discutidas no atendimento. |
| 10,3–13,2 s | Guia inteira, marca oficial, “Personalize sua guia” e “Conte sua ideia à loja”. | Dar um motivo para visitar a ficha, onde a personalização começa. |

O botão “Quero personalizar esta peça” já está na [ficha da Maria Navalha](https://contasdeijexa.com.br/product/guia-premium-maria-navalha/). As opções de personalização são avaliadas em atendimento. Este filme apresenta a peça do acervo e usa a própria fotografia para mostrar o acabamento.

Referência de roteiro: [artigo de Ricardo Ribeiro](https://x.com/ricardoribeeir/status/2128199849225163225), em especial abrir com o produto, sustentar a curiosidade com evidência e pedir o clique depois de dar um motivo. Para avaliar o gancho em uma campanha, compare visualizações de três segundos por impressão com outra abertura sob a mesma oferta. Observe a curva de retenção nos closes e no convite. O MP4 local não fornece esses dados.

## Editar localmente

- `index.html` — ordem, duração e texto.
- `visual.css` — cor, tipografia e enquadramento.
- `animacao.js` — transições e tempos.
- `assets/batida.wav` — trilha. Para recriar a faixa, rode `python3 trilha.py` com NumPy e SciPy instalados.

Prévia: `npx hyperframes@0.10.10 preview`.
Exportação: `npx hyperframes@0.10.10 render -o maria-navalha-personalize.mp4 --quality standard`.
