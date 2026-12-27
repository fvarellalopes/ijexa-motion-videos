# Como encomendar · V4 | Contas de Ijexá

Reel vertical de 39 s com fotografias originais ampliadas. As guias e o brajá aparecem em planos inteiros sem moldura e os closes ocupam toda a largura. A locução usa a voz brasileira Letícia do Fish Audio, no modelo S2.1 Pro Free, com indicações de curiosidade, pausa, ênfase e convite colocadas no texto de cada tomada. O roteiro falado foi reescrito e as legendas foram realinhadas. O SRT contém as legendas incorporadas no MP4.

| Cena | Foto oficial |
| --- | --- |
| Abertura | Guia Luxo Iemanjá (Rosa Branca), 01.webp |
| Escolha do modelo | Guia Luxo Oxóssi, 01.webp. Brajá Premium de Oxum — Modelo Imperial, 08.jpg |
| Detalhes | Guia Luxo Iemanjá (Rosa Branca), 04.webp. Guia Premium Maria Navalha, 06.webp |
| Pedido e pagamento | Guia Luxo Oxum, 05.webp |
| Envio | Brajá Premium de Oxum — Modelo Imperial, 08.jpg |
| Fecho | Logo oficial da Contas de Ijexá |

O prazo é combinado no orçamento. As fotos da cena de envio ilustram uma peça de catálogo. O destino do CTA foi conferido no [passo a passo oficial da loja](https://contasdeijexa.com.br/como-encomendar).

Na V3, as fotos de peça inteira foram ampliadas na vertical, com o recorte nas margens brancas, e as legendas passaram para o terço inferior. Os closes se prolongam até perto do rodapé.

## Áudio

A voz, a trilha instrumental da marca e os efeitos estão em faixas separadas. Os cortes usam papel e as entradas de detalhe e de marca usam toque de vidro. Os efeitos de AardsReal foram adaptados e são CC0. [Papel](https://freesound.org/people/AardsReal/sounds/842183/) · [Vidro](https://freesound.org/people/AardsReal/sounds/842180/)

## Edição local

Abra a pasta no HyperFrames. As cenas e os eventos de áudio estão em index.html, os enquadramentos em estilo.css e a animação em movimento.js.

```sh
npx hyperframes@0.9.65 preview
npx hyperframes@0.9.65 render --quality delivery --crf 20 --max-bitrate 2700k --fps 30 --workers 2 -o como-encomendar.mp4
```

O texto da voz fica em roteiro.json. As sete tomadas em WAV estão em tomadas/. O script narrar.py remonta a faixa e calcula os tempos com Faster-Whisper (modelo base local), NumPy, SoundFile e FFmpeg. O script montar.py recria o HTML e o SRT a partir dos tempos. Para recriar uma tomada alterada, guarde a anterior fora de tomadas/ e rode fish.py com FISH_KEY_FILE apontando para a chave no cofre. O script solicita o modelo gratuito indicado acima.
