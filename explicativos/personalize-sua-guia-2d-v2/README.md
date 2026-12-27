# Personalize sua guia | Contas de Ijexá

Reel vertical de 19 segundos, com fotos do catálogo, trilha instrumental e um toque a cada troca de detalhe. A montagem em stop motion alterna recortes de peças fotografadas para mostrar exemplos de contas, pingentes e firmas.

| Tempo | Cena |
| --- | --- |
| 0–3,2 s | “Quer personalizar uma guia?” sobre um detalhe da Guia Luxo Oxum. |
| 3,2–6,5 s | “Sua entidade precisa de uma guia?” sobre um detalhe da Guia Premium Maria Navalha. |
| 6,5–11 s | Seis closes em stop motion. Contas de Oxum e Iemanjá, pingentes de Oxóssi e Maria Navalha, firmas de Exu Tranca Ruas e Obá. |
| 11–14,7 s | Os dois modelos inteiros, lado a lado. |
| 14,7–19 s | Marca e endereço para personalizar. |

Edite o texto e o movimento em `src/hyperframes/index.html` e o enquadramento em `src/hyperframes/estilo.css`. Rode `bash scripts/hyperframes.sh render` para gerar `out/personalize-sua-guia-v2.mp4`. Para alterar os tempos dos efeitos, edite e rode `python3 scripts/audio-v2.py` antes de renderizar. O projeto usa HyperFrames 0.9.65, Node.js e FFmpeg.

- [Catálogo de personalização](https://personalizar.contasdeijexa.com.br/)
- [Guia Luxo Oxum](https://contasdeijexa.com.br/product/guia-luxo-oxum/)
- [Guia Premium Maria Navalha](https://contasdeijexa.com.br/product/guia-premium-maria-navalha/)
- [Guia Premium Exu Tranca Ruas](https://contasdeijexa.com.br/product/guia-premium-exu-tranca-ruas/)
- [Brajá de Obá com 3 Fios e 7 firmas](https://contasdeijexa.com.br/product/braja-de-oba-com-3-fios-e-7-firmas/)
