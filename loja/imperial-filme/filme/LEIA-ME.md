# Imperial | Contas de Ijexá

Filme instrumental de 20 segundos a 24 quadros por segundo. Trilha própria a 96 bpm, com acordes, baixo, percussão e sinos sintetizados. Cada compasso marca uma mudança de plano. Sem fala. As legendas reproduzem os letreiros principais.

| Tempo | Foto | Movimento e texto |
|---|---|---|
| 0 a 2,5 | 5 | Recuo a partir dos búzios. A pergunta “Quantos fios?” ou B “Viu os búzios?” |
| 2,5 a 5 | 2 | Aproximação dos nove fios |
| 5 a 7,5 | 4 | Entrada nos cristais âmbar do chicote |
| 7,5 a 10 | 3 | Giro suave nos búzios naturais |
| 10 a 15 | 6, 3, 7 | Aceleração dos cortes e revelação do Brajá Premium de Oxum |
| 15 a 17,5 | 1 | Recuo no manequim, modelo Imperial |
| 17,5 a 20 | 5 | Retorno ao detalhe inicial e convite à encomenda |

[Produto e destino sugerido para o link do post](https://contasdeijexa.com.br/product/braja-premium-de-oxum-modelo-imperial/). O filme mostra o domínio da loja. Fontes das fotos em catalogo.json, na ordem numérica. Cada linha de roteiros.json registra início, foto, escalas inicial e final, ponto de zoom, título e subtítulo.

## Edição local
Extraia em pasta própria. No diretório do index.html, use Python 3 com NumPy e SciPy, FFmpeg e HyperFrames 0.9.7. Edite shots em criar.py. A composição intermediária tem 22,5 segundos porque guarda a abertura B no fim. O áudio é incorporado na exportação. Para refazer tudo execute em ordem.

```bash
python3 musica.py
bash render.sh 1080 1920
python3 exportar.py
```

Para exportar só o vertical principal após renderizar, use `python3 exportar.py Oxum-9x16-A`. Os resultados ficam na pasta acima do projeto, em masters, leves e textos.
