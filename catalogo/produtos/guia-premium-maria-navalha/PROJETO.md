# Guia Premium Maria Navalha

Reel vertical da Contas de Ijexá. O texto aprovado está em narracao.txt. A voz escolhida no Fish Audio foi gerada em português brasileiro e os tempos de palavra estão em tempos-fish.json. As 34 legendas reproduzem a narração aprovada. O encerramento convida o público a mandar mensagem no direct do Instagram.

As seis fotos reais vêm da ficha do produto e foram recuperadas da cópia local do catálogo. galeria-fontes.json vincula cada arquivo ao endereço original. Os enquadramentos de detalhe preservam a composição da guia. A foto da peça inteira mostra a montagem no manequim.

- [Ficha da Guia Premium Maria Navalha](https://contasdeijexa.com.br/product/guia-premium-maria-navalha/)
- [História e devoção a Maria Navalha do Cabaré](https://www.axeumbanda.com.br/entidades/malandros/maria-navalha-cabare/)
- [Tradição de oferendas a Maria Navalha](https://www.axeumbanda.com.br/oferendas/oferenda-para-maria-navalha/)
- [A falange dos Malandros e Malandras](https://salveamalandragem.blogspot.com/2013/01/a-falange-dos-malandros-e-malandras-na.html)
- [A Lapa, a boemia e a malandragem](https://periodicos.ufjf.br/index.php/libertas/article/view/18454)
- [O chapéu-panamá nas ruas cariocas](https://periodicos.uff.br/antropolitica/article/view/41856)

Para editar, use planos.json para o enquadramento e as entradas de cena, legendas.txt para as quebras de legenda, e visual.css e motion.js para composição e movimento. Execute montar.py para reconstruir index.html, o SRT e a mistura de som. Abra index.html com a prévia do HyperFrames ou renderize com HyperFrames 0.10.10. Os áudios e todas as fotos necessárias estão incluídos.

Para trocar o texto falado, atualize narracao.txt e regenere a voz com voz-fish.py, fornecendo o caminho de uma credencial do Fish Audio. O render local do projeto já pronto usa o áudio incluído.
