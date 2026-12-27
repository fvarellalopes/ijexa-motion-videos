# Guias Luxo e Premium

Reel da Contas de Ijexá. Vídeo de 15 segundos em 1080 × 1920, a 30 fps. A locução foi dispensada. A trilha instrumental foi composta para este corte e os acentos seguem as trocas de cena a cada 2,4 s.

## Abrir e exportar

Na pasta extraída, use Node.js 22 ou superior, FFmpeg, FFprobe e um navegador Chromium para render. A produção usou Node 24.21.0, HyperFrames 0.9.65 e FFmpeg 8.0.1.

```sh
npx --yes hyperframes@0.9.65 preview
npx --yes hyperframes@0.9.65 check --json
npx --yes hyperframes@0.9.65 render --strict --no-best-effort --quality delivery --video-bitrate 10M -o reel.mp4
```

O arquivo index.html monta seis cenas. Edite os textos e enquadramentos em compositions/ e mantenha os caminhos de assets/ relativos. A animação usa GSAP, incluído no projeto. Os detalhes são recortes das fotos do catálogo.

## Fotos do site

- [Guia Luxo Oxum](https://cdn.zyrosite.com/cdn-ecommerce/store_01M658G6K1N35NEMR7VWGT2291/assets/6f1af01c-7f30-4021-a15e-b68ce54a23b0.webp)
- [Guia Luxo Oxóssi](https://cdn.zyrosite.com/cdn-ecommerce/store_01M658G6K1N35NEMR7VWGT2291/assets/de2fdd2e-3c97-4e6a-a15d-467ed0adbce8.webp)
- [Guia Premium Iansã](https://cdn.zyrosite.com/cdn-ecommerce/store_01M658G6K1N35NEMR7VWGT2291/assets/c09b051f-ff93-4a22-8076-64d9d35f386b.webp)
- [Guia Premium Nanã](https://cdn.zyrosite.com/cdn-ecommerce/store_01M658G6K1N35NEMR7VWGT2291/assets/b2d96ac9-35f5-4418-aba4-fca8d838d875.webp)


[Guias Luxo](https://contasdeijexa.com.br/guias-luxo/) · [Guia Premium](https://contasdeijexa.com.br/guias-premium/)

## Fluxo para próximos vídeos

1. Motion Ijexá revisa fontes, storyboard, enquadramento e ritmo. Use referências para estudar decisões de composição e montagem e valide os nomes das peças no catálogo.
2. HyperFrames e GSAP animam o projeto localmente. FFmpeg codifica o vídeo e extrai frames para revisão. FFprobe confere duração, resolução, taxa de quadros e presença de áudio. [HyperFrames](https://github.com/heygen-com/hyperframes) · [GSAP](https://gsap.com/docs/v3/GSAP/Timeline/) · [FFprobe](https://ffmpeg.org/ffprobe.html)
3. Quando houver fala, transcreva com Whisper ou whisper.cpp e revise a sincronia e os nomes próprios. Use yt-dlp para fontes cujo download esteja autorizado. Em um projeto já em React, Remotion é uma alternativa ao HyperFrames. [Whisper](https://github.com/openai/whisper) · [whisper.cpp](https://github.com/ggml-org/whisper.cpp) · [yt-dlp](https://github.com/yt-dlp/yt-dlp) · [Remotion](https://www.remotion.dev/docs/)
4. Revise o primeiro frame, um quadro de cada produto e a chamada final na escala de celular. Confira a área segura do formato de publicação e faça a mesma checagem no MP4 exportado.
