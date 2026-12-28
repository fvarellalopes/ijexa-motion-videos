# Gravação: a parte técnica, passo a passo
Para vídeos de boneco 3D feitos por código (João, Ana, "A guia arrebentou"). Escrito em 28/12/2026 por quem grava. Tudo aqui já foi usado em vídeo entregue. **Num vídeo novo, mude o roteiro e as cenas; não reinvente este caminho.**

## 1. O que precisa existir
| Coisa | Onde está |
|---|---|
| Motor do montador de guias (`cena.js`, `formas.js`, `estado.js`, `caminho.js`, `feixe.js`) | `quem-e-a-sua-pombagira/src/` |
| Servidor de gravação (`servidor.mjs`), `voz.py`, `checa.sh`, `quadros5.sh` | `quem-e-a-sua-pombagira/` |
| Toques de atabaque (`toques.py` e batidas) | `motores/toques-de-atabaque/` |
| Bonecos (`boneco.js`, `ana.js`) e filme de partida | `a-guia-do-joao/src/` ou `a-guia-arrebentou/src/` |
| Catálogo do montador, fontes, sons, fotos da loja, voz gravada | Só no ambiente da equipe. Não vão para o repositório |
| Máquina de gravação, chave da voz e identificador da voz | Só no ambiente da equipe: `USUARIO@DESKTOP`, `/caminho/da/chave/...`, `ID_DA_VOZ` |

**Pasta de trabalho:** copie a pasta do último vídeo parecido para uma nova (`projeto-vN`). Nunca edite a pasta de um vídeo aprovado: ela é a prova de que ele sai igual.

## 2. Ordem do trabalho
1. **Falas** em `audio/falas-<video>.json`, palavra por palavra do roteiro aprovado.
2. **Voz:** uma leitura inteira do roteiro (`audio/gerar.py nome`), três leituras para escolher, sem acelerar. `audio/cortar.py` acha o começo e o fim de cada frase.
3. **Linha do tempo** em `linha-<video>.py`: começo de cada cena, hora de cada frase, textos. Gera `site/tempo-<video>.json` e as legendas SRT e VTT. A duração do vídeo sai da voz, não o contrário.
4. **Cenas** em `src/<video>.js`. Cada quadro depende só do tempo (`filme(t)`), sem estado guardado entre quadros.
5. **Imagens paradas**, uma por cena, para a revisão de design: `bash tf-arr.sh "0,5.2,12"`.
6. **Prova de 3 s** das cenas com movimento novo (`testa-arr.sh`) e conferência quadro a quadro.
7. **Gravação inteira** em partes: `bash no-desktop.sh "bash grava-<video>.sh"`.
8. **Som, junção e conferência:** `bash no-desktop.sh "bash fim-arr.sh"`.
9. **Folhas de quadros e bordas:** `folhas-arr.sh` e `bordas-arr.py`.
10. **Pasta de entrega** com os dois MP4, legendas, `legenda-do-post.md` e `LEIA-ME.md`.

## 3. Comandos
```bash
# montar o código do vídeo
npx esbuild src/arrebentou.js --bundle --format=esm --outfile=site/arrebentou.js
# imagens paradas nos segundos dados (folha em provas/tf.jpg)
bash no-desktop.sh 'bash tf-arr.sh 0,0.9,1.5,4.0'
# gravar tudo: 6 partes de 3 em 3, depois os dois finais (loja e whats)
bash no-desktop.sh 'bash grava-arrebentou.sh'
# regravar só algumas partes (0 a 5) depois de um ajuste
bash no-desktop.sh 'SO="0 2" bash grava-arrebentou.sh'
# som, junção e conferência
bash no-desktop.sh 'bash fim-arr.sh'
# bordas de todos os quadros
bash no-desktop.sh 'python3 bordas-arr.py ../entrega-vN/tiktok-shop/video.mp4'
```
`servidor.mjs <nome> pg=<pagina>.html p=ana v=loja|whats a=<quadro inicial> z=<quadro final>` abre o navegador sem janela, recebe os quadros e grava `troca5-<nome>-<a>.mkv` na pasta temporária. Com `tf=` ou `c=` grava imagens PNG em `provas/`.

## 4. Números que já estão acertados
| Assunto | Valor |
|---|---|
| Imagem | 1080×1920, 30 quadros por segundo |
| Partes | Trecho comum em 6 partes, 3 por vez; os dois finais separados (só o final muda entre as versões) |
| Tempo de gravação | Cerca de 7 minutos para 65 s de vídeo no desktop |
| Arquivo final | `libx264 -preset slow -crf 21 -maxrate 1350k -bufsize 2700k`, áudio AAC 160k. Fica perto de 11 MB, abaixo dos 20 MB do Telegram |
| Volume | −14 LUFS no vídeo inteiro. Voz ao menos 15 dB acima de música e sons |
| Frases que se comparam (dois lados) | Diferença de até 1 dB entre elas, medida no som pronto |
| Música | Samba de cabula leve (`toques.toca('cabula', ...)`), entra na segunda cena, para numa pergunta, última batida no fim |
| Fala na tela | Pastilha creme, 1 a 4 palavras, y 1500 |
| Texto fixo | Pastilha vinho, letra menor, y 215. Entra quando a fala parecida já passou |
| Limite de texto | Nada abaixo de 1.550 px. Botão da versão WhatsApp 40 px mais baixo que o do TikTok |
| Câmera | Nenhuma cena fica parada: aproximação lenta de 1 a 3% |

## 5. Conferência técnica (antes de dizer "pronto")
- `checa.sh`: tamanho, duração, número de quadros, decodificação inteira, volume, trechos parados ou pretos.
- `bordas-arr.py`: compara a linha da borda com a linha 12 px para dentro, em todos os quadros. Limite 14. Pés encostados na borda dão alarme falso: olhar o recorte.
- Folha do vídeo inteiro (1 quadro por segundo) e folha de todos os quadros de cada movimento novo.
- sha256 dos dois MP4, e de novo depois de copiar.
- Dizer sempre o que **não** foi conferido: ouvir o som e ver o vídeo rodando só uma pessoa faz.

## 6. Erros que já custaram tempo
| Erro | Como evitar |
|---|---|
| Ajuste de código que falhou no meio e gravou o vídeo antigo de novo | Conferir que o ajuste entrou (procurar o texto novo) antes de gravar |
| Faixa na borda de baixo nas cenas vistas de cima | O plano que esconde o corpo corta a mesa: com a câmera aberta, subir um pouco o enquadramento (centro 409, não 404) e medir as bordas |
| Conta atravessando dedo | Conferir todos os quadros do movimento, não três instantes |
| Boneco de olho arregalado numa cena calma | Começar do rosto calmo (`caraEntrega`) e não do `neutro` |
| Boneco com toco no lugar do polegar | Usar `boneco.js` e `ana.js` de `a-guia-arrebentou/src/`: o polegar tem duas falanges. Os de `a-guia-do-joao/` são os antigos |
| Olhar para cima em vez de para baixo | `olhar: [0, +]` é para baixo |
| Gravação muito lenta | A pose só pode ser refeita quando muda |
| Frase mais forte que as outras mesmo depois do corte | Medir no som pronto: o limitador muda o resultado |
| Disco da máquina enchendo | Cada gravação deixa uma pasta temporária do navegador de uns 170 MB: apagar as suas no fim (o `grava-arrebentou.sh` já apaga) |
| Guia mais comprida que o combinado | A conta azul-clara do catálogo tem tamanho próprio: medir o comprimento depois de montar e refazer com a contagem certa (`guiaVelhaEm`) |
| Aspas simples dentro do comando remoto | O comando vai entre aspas: use aspas duplas dentro, ou ponha num arquivo `.sh` |

## 7. Limites que valem sempre
- Gravar, comprimir vídeo e 3D nunca rodam no servidor da equipe: só na máquina de gravação. Se ela pedir confirmação de acesso, uma pessoa confirma.
- Guardar as partes gravadas até a aprovação final. Não apagar nada que não seja desta gravação.
- Enviar ao Drive, ao Telegram e a este repositório só quando a coordenação liberar. Aqui só entram código, roteiros e legendas.
