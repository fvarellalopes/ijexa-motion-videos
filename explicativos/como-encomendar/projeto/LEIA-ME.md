# Como encomendar | Contas de Ijexá

Reel de 33 s, 1080 × 1920, com locução sintética local em português, trilha instrumental e legendas incorporadas. O SRT permite usar as mesmas legendas em outro editor.

| Tempo | Assunto | Foto do catálogo |
| --- | --- | --- |
| 0–4 s | Sua peça sob medida | Guia Luxo Iemanjá (Rosa Branca), 01.webp |
| 4–9 s | Escolha do modelo | Guia Luxo Oxóssi, 01.webp. Brajá Premium de Oxum — Modelo Imperial, 08.jpg |
| 9–15 s | Medida, materiais, cores, acabamento e orçamento | Guia Luxo Iemanjá (Rosa Branca), 04.webp. Guia Premium Maria Navalha, 06.webp |
| 15–21 s | Pedido pelo site ou WhatsApp, seguido do pagamento | Guia Luxo Oxum, 01.webp |
| 21–27 s | Feito à mão em Francisco Beltrão e rastreio no envio | Brajá Premium de Oxum — Modelo Imperial, 08.jpg |
| 27–33 s | Logo e WhatsApp | Logo oficial da Contas de Ijexá |

As fotos mostram exemplos reais de catálogo. O ateliê e o envio são apresentados por texto e animação gráfica. O prazo varia conforme a peça e é combinado no orçamento.

[Passo a passo e botão de WhatsApp da loja](https://contasdeijexa.com.br/como-encomendar)

## Edição local

Abra esta pasta no HyperFrames. O texto e as faixas de cenas e legendas estão em index.html, a direção visual em estilo.css e a animação em movimento.js. As fotos, o logo, a cartela de ornamentos do site, as fontes e as duas faixas de áudio ficam em assets.

```sh
npx hyperframes@0.9.65 preview
npx hyperframes@0.9.65 render --quality delivery --fps 30 --workers 2 -o como-encomendar.mp4
```

Para mudar a locução, edite roteiro.json. O script narrar.py regenera a voz e os tempos com kokoro-onnx 0.6.1, o modelo local Kokoro v1.0 e o pacote de vozes no cache do HyperFrames. Depois rode montar.py para reconstruir index.html e o SRT. Ajustes manuais no HTML podem ser incorporados em montar.py antes de regenerar.
