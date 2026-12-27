# Contas de Ijexá — guias em três cortes

- **Maria Navalha** · 10,8 s · HyperFrames e GSAP. O close abre o filme, o plano inteiro aparece sobre um arco bordô e o filme volta aos pingentes antes da assinatura. Edite `hyperframes/index.html` e `hyperframes/estilo.css`.
- **Maria Mulambo** · 9,6 s · Remotion. Três enquadramentos se aproximam de regiões diferentes da foto. O retrato inteiro entra no fundo violeta. Edite `remotion/index.tsx` e `remotion/estilo.css`.
- **Duas guias** · 8 s · Python e FFmpeg. Os cortes alternam planos fechados e composições em dois painéis. O fecho mostra as duas fotos inteiras lado a lado. Edite os enquadramentos e a ordem em `ffmpeg/montar.py`.

Os três filmes usam fotos de acervo feitas no manequim. As fotos em JPEG, os recortes com transparência e as três trilhas instrumentais estão no pacote. Os recortes isolam o fundo para composição e não têm animação independente das contas ou pendentes. A versão de duas guias mantém os fundos fotográficos nos retratos finais.

## Renderizar localmente

No diretório `hyperframes/`, abra a prévia com `npx hyperframes@0.10.10 preview` e renderize com `npx hyperframes@0.10.10 render -o ../entrega/maria-navalha-editorial.mp4 --resolution portrait --quality delivery`.

No diretório `remotion/`, rode `npm ci`, depois `npx remotion render index.tsx MariaMulamboV2 ../entrega/maria-mulambo-detalhes.mp4 --crf=17`.

Para a montagem em Python, instale Pillow em seu ambiente local e tenha FFmpeg com libx264 no PATH. Na pasta raiz, crie a pasta `entrega` e rode `python3 ffmpeg/montar.py`.

O script opcional `preparar.py` documenta o preparo das fotos e a geração das trilhas. Ele requer as fotos-mestre do acervo na pasta indicada no código, NumPy, SciPy e Pillow. Para renderizar com o material incluído, pule esse script.
