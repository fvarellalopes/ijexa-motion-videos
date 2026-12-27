# Sua guia, como sua entidade merece!

Filme instrumental de 20 segundos, a 24 quadros por segundo. A frase e as seis artes vêm da [página inicial](https://contasdeijexa.com.br/). Destino sugerido para o botão do vídeo em uma campanha futura: [Personalizar](https://personalizar.contasdeijexa.com.br/). O telefone é o do [WhatsApp da loja](https://wa.me/5546920002084).

## Montagem

- 0 a 2,5 s • Brajá Premium de Exu. Aproximação nas contas, recuo para a moldura e revelação das letras.
- 2,5 a 5 s • Brajá Premium de Pombagira. Abertura circular e detalhe das rosas.
- 5 a 7,5 s • Seu Malandro. Leque de quatro cartas animadas. A galeria do brajá estava vazia, por isso a cena é gráfica.
- 7,5 a 10 s • Guia Luxo Zé Pilintra. Detalhe do número 7 e foto da peça.
- 10 a 12,5 s • Guia Premium Maria Padilha. Entrada lateral e passagem entre duas fotos.
- 12,5 a 15 s • Guia Premium Maria Navalha. Rosa em detalhe e foto da guia.
- 15 a 17,5 s • Entrada das palavras no ritmo da trilha.
- 17,5 a 20 s • Logo da loja, convite à personalização e WhatsApp.

## Arquivos

O catálogo liga cada arte e foto à sua origem. Os arquivos SRT e VTT transcrevem as palavras na tela, sem narração. As fotos de Exu e Pombagira têm 725 px de largura, por isso os closes podem ficar mais suaves. A trilha usa uma variação do arranjo instrumental local de Oxum Imperial. O vídeo vertical é o principal. Os demais formatos enquadram a mesma animação em uma moldura vinho.

O projeto abre pelo index.html em HyperFrames 0.9.7. Edite os movimentos em animar.py e o som em musica.py. Para refazer dentro da pasta, use Python 3 com NumPy e SciPy, HyperFrames e FFmpeg com drawtext. Os MP4 ficam no nível acima.

```bash
python3 textos.py
bash render.sh
python3 formatos.py
```
