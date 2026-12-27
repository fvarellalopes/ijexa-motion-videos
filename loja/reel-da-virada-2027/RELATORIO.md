# Reel 1 · Campanha "Virada e Início de 2027" (Oxalá)

**Status:** pronto para revisão do usuário (nada publicado)
**Pasta do projeto editável:** `/caminho/do/projeto/Reel-Virada-2027-Reel1`

## Arquivos entregues (1080×1920, 30 fps, H.264 + AAC, legendas queimadas)

- **Recomendada (sem narração, só trilha local livre de direitos):** `Reel-1-Virada-2027-v3-sem-narracao.mp4` — 38,8 s, 1164 quadros, 12,8 MB. Funciona no mudo e com trilha, sem dependência de licença de voz externa.
- **Versão com áudio/narração preservada:** `Reel-1-Virada-2027-v3.mp4` — 38,8 s, 1164 quadros, 12,9 MB (trilha local + narração Fish Audio; tratar como prévia interna até validação de licença comercial da voz e escuta humana completa).
- **Versão anterior (v1, mais curta, 31,0 s, sem narração):** `Reel-1-Virada-2027-Oxala.mp4` — 31,0 s, 930 quadros, 6,0 MB (preservada na pasta, não sobrescrita).
- **Folha de revisão visual da v3:** `revisao-reel1-v3.jpg` (6 quadros-chave em 360×640).
- **Projeto editável:** `scripts/gera_v2.py`, `scripts/paralelo.py`, `scripts/build_audio.py`, `scripts/qa_layout.py`, `assets/fotos/`, `assets/marca/`, `assets/audio/`.

## Foto oficial por bloco (v3)

| Bloco | Tempo (v3) | Título na tela | Legenda queimada | Foto oficial |
|---|---|---|---|---|
| 1 | 0,4–6,3 s | O branco da virada tem raízes de terreiro. | O branco do Réveillon tem raízes nas tradições afro-brasileiras. | `gpc-oxl-branco-002_capa.webp` (Guia de Cristais Oxalá) |
| 2 | 6,3–13,5 s | Respeito à tradição de cada casa. | Em muitas casas, a cor remete a Oxalá. E cada fundamento merece respeito. | `glx-oxl-001_capa.webp` (Guia Luxo Oxalá) |
| 3 | 13,5–21,5 s | Guia ou brajá feita para a sua casa. | Na Contas de Ijexá, você conversa sobre uma guia ou brajá sob medida. | `glx-oxl-001_foto-2.webp` (Guia Luxo Oxalá) |
| 4 | 21,5–28,4 s | Valor e prazo aprovados antes. | Combinamos cores, materiais e medida. Você aprova valor e prazo antes. | `braja_4.jpg` (Brajá Premium de Oxalá) |
| 5a | 28,4–34,0 s | Enviada sem cruzamento, lavagem ritual ou consagração. | peça feita à mão, conforme a sua casa | Cartão tipográfico (fundo creme) |
| 5b | 34,0–38,8 s | Encomende para 2027 · Chame no WhatsApp | (46) 92000-2084 · contasdeijexa.com.br · Enviada sem cruzamento, lavagem ritual ou consagração | Cartão final com logo oficial |

## Trecho inferior da guia e conferência visual

- **Peça inteira em todos os planos com produto (blocos 1 a 4):** conferido visualmente na folha `revisao-reel1-v3.jpg`. Em todos os quatro cartões a peça aparece inteira do topo até o pingente inferior, sem cortes, sem sobreposição de legenda e sem duplicar ou deslocar contas/pingentes.
- **Zona segura e contraste:** rótulo em y=262, legenda termina em ~1435 px (acima da faixa de UI de Reels/TikTok); contraste texto/fundo 10,4:1 a 16,1:1; selo do logo em tinta escura sobre creme no cartão final.
- **Decodificação:** `ffmpeg -v error -xerror -f null -` sem erros na v3, v3-sem-narracao e v1.

## Lacunas e observações

- **Duração:** a v3 ficou em **38,8 s** (acima dos 27–30 s pedidos inicialmente) porque o cronograma acompanhou o ritmo da narração gravada; se preferir estritamente dentro de 27–30 s no visual claro da v3, posso re-renderizar em ~29 s (sem narração). A v1 (`Reel-1-Virada-2027-Oxala.mp4`) tem 31,0 s.
- **Fotos descartadas:** `braja-premium-de-oxala_capa.png` (arquivo HTML 404), `braja_3` e `braja_7` (duplicatas exatas de GPC/GLX por hash), e `braja_1` (contém texto promocional sobreposto na imagem).
- **Licença/escuta:** na v3 com narração, a voz Fish Audio não teve escuta humana completa nem verificação de licença comercial — por isso a versão recomendada para aprovação imediata é `Reel-1-Virada-2027-v3-sem-narracao.mp4`.
- Nada publicado, agendado ou enviado para nuvem.
