# Cinco lançamentos de 25/12/2026

Dois vídeos de cada peça (vertical, 1080 x 1920): um para WhatsApp e redes, outro para o TikTok Shop, sem contato externo.

- `roteiros.md`: falas e tempos. `catalogo.json`: anúncio, preço, fotos e o que foi conferido em cada peça.
- `entrega/legendas`: SRT e VTT. Os MP4 ficam no Google Drive "Vídeos Contas de Ijexá".
- `originais`: fotos do Google Fotos, sem alteração. As filmagens (MOV) ficam só no Google Fotos e no PC desktop, em `/caminho/no/desktop/motion-ijexa/lancamentos-2512/originais`.
- `projeto`: projeto editável. Textos, cenas e tempos em `videos.py`; falas em `audio/falas.json`.

O render roda só no PC desktop: `bash no-desktop.sh "bash rende-tudo.sh mul"` (nomes: mul, cig, pom, mar, pad; acrescente `--loja` para TikTok Shop).
Prova rápida: `bash no-desktop.sh "python3 videos.py folha mul"`.
