# Cristais em movimento

Teste vertical com o vídeo narrado de 20 s em base.mp4. A imagem e o som vêm da edição Movimento. O áudio foi copiado sem nova compressão. Os cristais são elementos gráficos separados das fotos dos produtos.

- cortes.js contém a função createCrystalGeometryByCut do Motion Studio fornecido no canal. A cópia local do Three.js é a revisão 147, com licença em LICENSE. O Studio apontava para a revisão 128.
- cena.js cria as geometrias, calcula as rotações, a câmera em perspectiva, a luz refletida e as trajetórias laterais. A variável d controla a passagem pelo centro a cada 2,5 s até a última troca de produto.
- compor.py desenha as faces projetadas na CPU com Pillow e usa FFmpeg para compor o resultado sobre o filme. Não requer navegador ou rede. Este teste adapta as geometrias do Studio, com iluminação própria, sem reproduzir o material de vidro do WebGL.
- Para mudar o movimento, edite cena.js. Execute o comando abaixo dentro da pasta com Node.js, Python 3, Pillow e FFmpeg instalados. A saída é Cristais-3D.mp4. O vídeo base precisa ter 480 quadros, 24 fps e 1080 × 1920.
- O vídeo base inclui voz sintética do Fish Audio. A autorização comercial para mídia paga permanece sem confirmação.

```bash
python3 compor.py
```
