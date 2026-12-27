# Sua guia, como sua entidade merece!

Filme narrado de 20 segundos, a 24 quadros por segundo. A frase e as seis artes vêm da [página inicial](https://contasdeijexa.com.br/). Destino sugerido para o botão do vídeo em uma campanha futura: [Personalizar](https://personalizar.contasdeijexa.com.br/). O telefone é o do [WhatsApp da loja](https://wa.me/5546920002084).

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

O catálogo liga cada arte e foto à sua origem. Movimento.srt e Movimento.vtt registram os textos da tela. Narracao.srt e Narracao.vtt acompanham a fala. As fotos de Exu e Pombagira têm 725 px de largura, por isso os closes podem ficar mais suaves. A trilha usa uma variação do arranjo instrumental local de Oxum Imperial. O vídeo vertical é o principal. Os demais formatos enquadram a mesma animação em uma moldura vinho.

O projeto abre pelo index.html em HyperFrames 0.9.7. Edite os movimentos em animar.py e o som em musica.py. Para refazer dentro da pasta, use Python 3 com NumPy e SciPy, HyperFrames e FFmpeg com drawtext. Os MP4 ficam no nível acima.

```bash
python3 textos.py
bash render.sh
python3 formatos.py
```

## Narração

As oito falas estão em fala0.wav a fala7.wav. Voz sintética Camila Fabri, modelo gratuito Fish Audio. Conferir a licença antes de veicular em mídia paga. O texto está em fala.txt. Para mudar a locução, substitua a gravação correspondente e atualize a linha do texto. Em mixar.py, ajuste entradas e níveis. Execute python3 mixar.py e depois python3 animar.py. O projeto toca mix.wav, com voz e trilha. A faixa voz.wav contém só a narração. O render completo usa o mesmo áudio. Trabalhe em pasta separada para preservar a versão sem voz.
