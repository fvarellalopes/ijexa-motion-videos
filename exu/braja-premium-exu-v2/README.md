# Brajá Premium Exu v2 — Vídeo de Produto Mobile-First (TikTok Shop)

Versão refeita com foco total em leitura no celular e destaque máximo da peça real:
- **Foto dominante de borda a borda:** palco de produto em `1080×1320 px` (~69% da altura total em 9:16), com margens brancas vazias removidas nas fotos originais para ampliar a presença real da peça na tela.
- **Tipografia grande mobile-first:** títulos em `80–112 px`, subtítulos e rótulos em `32–42 px`, legendas queimadas palavra a palavra em `56 px` ExtraBold, botão de CTA em `42 px`.
- **Cristais 3D (Three.js):** geometrias lapidadas do Motion Studio Ijexá atuando nas bordas e transições sem obstruir a peça.
- **Áudio:** narração feminina em português (Fish Audio `s3-pro-free`), trilha da marca e efeitos sintetizados localmente normalizados a `-14 LUFS / -1,5 dBTP`.

## Como regerar

```bash
node render.cjs qa
node render.cjs stills 0.15 2.00 5.60 9.60 15.20 19.50 22.00 24.60 28.80 34.50
node render.cjs render
ffmpeg -y -framerate 30 -i quadros/f-%05d.jpg -i assets/audio/master.wav \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -level 4.1 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest Braja-Premium-Exu-v2-9x16.mp4
```

## Limitações declaradas

- Licença comercial da voz `s3-pro-free` (Fish Audio) ainda requer confirmação antes de anúncios pagos.
- Zona segura das legendas estimada para TikTok Shop, sem teste dentro do app real.
- Locução conferida por alinhamento e decodificação; escuta humana final recomendada.
