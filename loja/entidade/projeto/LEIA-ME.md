# Uma guia para a sua entidade

Filmes de 20 segundos, 24 quadros por segundo. A e B mudam a abertura. A mesma legenda serve nos quatro formatos de cada letra.

## Roteiro e fotos

- 0 a 3,5 s • A abre com as contas da Guia Premium Cigana e recua para revelar a peça. B abre com o detalhe da Guia de Cristais de Oxóssi e mostra a peça inteira.
- 3,5 a 8 s • Cor e pingente nas Guias Premium Iansã e Maria Padilha.
- 8 a 14,5 s • A conversa começa pela guia de Oxóssi. A moldura destaca o Brajá Premium de Iemanjá. O plano seguinte aproxima os búzios do Brajá Premium de Oxum Imperial.
- 14,5 a 17,5 s • Imperial inteiro, depois a rosa da guia de Maria Padilha. Confirmação dos detalhes antes da montagem.
- 17,5 a 20 s • Guia Premium Cigana. Crie uma guia para a sua entidade. WhatsApp da loja (46) 92000-2084.

[Personalizar](https://personalizar.contasdeijexa.com.br/) • [WhatsApp](https://wa.me/5546920002084)

Os nomes e as fontes das fotos estão em catalogo.json. As imagens de detalhe são recortes das fotos da loja. A fala reaproveita as gravações do funil com Fish Audio, modelo gratuito. Conferir licença antes de usar em anúncios. A trilha instrumental e efeitos vêm do projeto local Imperial.

## Edição local

Edite cenas e legendas em montar.py. O index.html contém a sequência visual vertical de 20 s e depois os 3,5 s alternativos. A mixagem de voz e trilha acontece em exportar.py na saída dos MP4. Para refazer, execute dentro desta pasta com Python 3, FFmpeg e HyperFrames 0.9.7 disponíveis.

```bash
bash render.sh
```

As pastas masters e leves ficam um nível acima do projeto. A versão horizontal usa a mesma área de foto de 1080 px da vertical. As fotos originais têm de 725 a 1122 px de largura. Os closes ampliados podem perder nitidez. A prévia HTML é silenciosa. Os MP4 incluem áudio e legendas visíveis.
