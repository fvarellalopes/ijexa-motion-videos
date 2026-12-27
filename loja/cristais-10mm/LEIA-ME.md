# Guias de Exu em cristais de 10 mm

Quatro produtos, dois vídeos de cada (vertical, 1080 x 1920). A pasta também tem a Guia de Pombagira Cigana (vídeo 5), que não é de 10 mm e foi feita com a imagem ilustrativa do anúncio.

| Pasta | O que tem |
|---|---|
| `entrega/whatsapp` | versão com site e número, chama para o WhatsApp |
| `entrega/tiktok-shop` | versão sem contato externo, chama para o link da loja |
| `entrega/legendas` | legendas SRT e VTT de cada vídeo |
| `originais` | fotos e filmagens do Google Fotos, sem alteração |
| `tiktok-shop-fotos` | fotos que estão nos anúncios |
| `projeto` | projeto editável |
| `catalogo.json` | nome, preço, descrição, fotos e vídeos de cada produto |
| `roteiros.md` | falas e tempos |
| `textos-sugeridos-para-corrigir.md` | sugestão para dois anúncios (nada foi alterado na loja) |

## Para editar

Precisa de Python 3 com numpy, scipy e Pillow, e do ffmpeg. Dentro de `projeto`:

- `python3 videos.py folha capa` gera uma prova rápida em `provas/` (nomes: `capa`, `tir`, `cav`, `tran`, `cig`)
- `bash rende1.sh "capa" "capa --loja"` refaz os dois vídeos da Capa Preta, com som
- `python3 documentos.py` refaz legendas, roteiros e catálogo
- `python3 validar.py` confere os arquivos finais

Textos, cenas e tempos ficam em `videos.py`. As falas ficam em `audio/falas.json` e `audio/falas-tiktok.json`.

Render mais rápido: `bash rende-no-desktop.sh "capa" "capa --loja"` usa o PC desktop e devolve os vídeos em `projeto/provas/desktop`, sem substituir os finais.

Som atual: `python3 som_toques.py capa` (e `--loja`) usa o toque de cada entidade, montado em `../toques`. Precisa do vídeo mudo em `projeto/provas/<nome>-mudo.mp4`, feito com `python3 videos.py render capa`. O `som.py` antigo continua no projeto.
