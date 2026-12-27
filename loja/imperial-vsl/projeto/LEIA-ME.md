# Imperial | Filme de venda de 23 segundos

[Produto e fotos](https://contasdeijexa.com.br/product/braja-premium-de-oxum-modelo-imperial/) • [WhatsApp da loja](https://wa.me/5546920002084) • [Instagram](https://www.instagram.com/contasdeijexa/)

## Roteiro visual
- 0 a 2,08 s • Pergunta sobre personalização. Recuo da foto 5.
- 2,08 a 5,18 s • Nome da peça, foto 7 inteira e foto 1 no manequim.
- 5,18 a 8,58 s • Aproximação do chicote e das pérolas nas fotos 4 e 3.
- 8,58 a 12,37 s • Nove fios e búzios em detalhe nas fotos 2 e 5.
- 12,37 a 14,66 s • Encomenda artesanal na foto 6.
- 14,66 a 18,30 s • Instagram e WhatsApp nas fotos 3 e 4.
- 18,30 a 23 s • Foto 6 e sugestão de mensagem para a cliente iniciar a conversa. A frase entre aspas é um exemplo, sem atribuição a cliente.

## Como editar
Abra a pasta em HyperFrames 0.9.7. Edite as cenas e legendas em montar.py. O áudio está em mix.wav. O arquivo audio.py usa os blocos de locução originais do catálogo, reorganiza as frases, ajusta velocidade, equalização e volume e mistura com a trilha e os efeitos. Para trocar o áudio recalcule os tempos em montar.py. Requer Python com NumPy e SciPy, FFmpeg e HyperFrames. Rode dentro da pasta do projeto.

```bash
python3 audio.py
bash render.sh
```

O vídeo sai na pasta superior. SRT e VTT acompanham a fala. A legenda já aparece na imagem.
