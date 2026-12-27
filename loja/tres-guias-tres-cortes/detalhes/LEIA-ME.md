# Guias com detalhes

Revisão dos três vídeos de Maria Navalha e Maria Mulambo. As duas versões individuais mantêm a montagem e a trilha dos mestres da V2. As legendas são editáveis em `navalha.ass` e `mulambo.ass`. O vídeo das duas guias reserva aproximadamente dois segundos para cada close e termina com o par de fotografias no manequim. Os recortes, tempos e textos desse vídeo estão em `duas.py`.

## Renderizar

Com FFmpeg e sua biblioteca de legendas libass instalados, rode `python3 detalhes/legendar.py` na raiz. Os dois MP4s de origem precisam estar em `entrega/` (já inclusos neste pacote). Para o terceiro vídeo, instale Pillow no ambiente Python e rode `python3 detalhes/duas.py`. As fontes Nimbus estão em `hyperframes/assets/` (instale Nimbus Sans no sistema se quiser reproduzir a mesma fonte das legendas).

## Fontes dos detalhes

- [Guia Premium Maria Navalha](https://contasdeijexa.com.br/product/guia-premium-maria-navalha/) — contas facetadas, dados, chapéu e rosa vermelha.
- [Guia Luxo Maria Mulambo](https://contasdeijexa.com.br/product/guia-luxo-maria-mulambo/) — rosas roxas, contas pretas, pingentes prateados, rosa preta e cruz.
