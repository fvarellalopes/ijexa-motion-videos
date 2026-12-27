# Guias Luxo e Premium · versão 2

Reel vertical de 15 segundos. O projeto usa os recortes e as fotos do catálogo da Contas de Ijexá, os ornamentos reais do tema, a trilha instrumental da primeira edição e locução local em português com Kokoro. Cada cena em compositions/ tem sua própria animação. As legendas ficam no HTML de cada cena e os arquivos de voz ficam em assets/.

## Abrir e exportar

Extraia o ZIP em uma pasta. Use Node.js 22 ou superior, FFmpeg, FFprobe e Chromium. Abra a prévia e renderize com HyperFrames.

```sh
npx --yes hyperframes@0.9.65 preview
npx --yes hyperframes@0.9.65 check --json
npx --yes hyperframes@0.9.65 render --strict --no-best-effort --quality delivery -o reel.mp4
```

## Origem dos materiais

- Fotos reais e detalhes recortados de Oxóssi, Oxum, Iansã e Nanã. [Guias Luxo](https://contasdeijexa.com.br/guias-luxo/) · [Guia Premium](https://contasdeijexa.com.br/guias-premium/)
- Logo, divisória e recortes da cartela de ornamentos do repositório local contasdeijexawp, revisão 1224012. Os arquivos de origem ficam em assets/logo-contas-de-ijexa.png e assets/ornamentos/.
- A chamada final usa o contato comercial da loja. [WhatsApp da Contas de Ijexá](https://wa.me/5546920002084)
- Narração em português do Brasil sintetizada no servidor. [Kokoro](https://github.com/thewh1teagle/kokoro-onnx)
