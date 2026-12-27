# Revisão Motion Ijexá do piloto (2026-12-11)

Piloto conferido quadro a quadro (extração a 360px de largura). Problemas encontrados e corrigidos na versão final:

1. **Texto estourando a base:** nas cenas 2 e 3 do piloto, o título em 5 linhas passava do rodapé e cortava. Na revisão o corpo da fonte é adaptativo (72->44 no 9:16) e o script afirma/para se o texto não couber com margem.
2. **CTA encostando na borda:** botão do piloto terminava a 40px da base (2%). Agora: 180px de reserva no 9:16 (9,4%) e 110px no 4:5 (8,1%). Margens laterais de 70px; faixa superior da marca com 180px (9:16) / 150px (4:5).
3. **Texto embutido na foto dourada:** a arte original traz "Braja Premium de Oxum" no topo e o botão "PERSONALIZE O SEU" embutidos; no piloto apareciam cortados. Recorte novo (0,02/0,24/0,95/0,825) remove os dois, pingente inteiro.
4. **Produto cortado/espremido:** todas as fotos agora entram inteiras (contain) sobre fundo desfocado da própria foto, sem crop de pingente/tassel. No piloto a foto dourada vinha pequena com faixas.

Regras conferidas: fotos reais dos assets/ ligadas às cenas do roteiro; nenhum texto promete efeito/proteção ritual; nenhuma pessoa vestindo guia nestas fotos (manequins), portanto a regra do umbigo não se aplica a estes quadros. Áudio: sem faixa de áudio, igual ao piloto (música/locução seguem pendentes de decisão).

## Arquivos finais (output/, todos 30,0s, 30fps, 900 quadros, H.264, decode OK)
- funil-guia-prateleira_9x16_hook-a_final.mp4 (1080x1920)
- funil-guia-prateleira_9x16_hook-b_final.mp4 (1080x1920)
- funil-guia-prateleira_9x16_hook-c_final.mp4 (1080x1920)
- funil-guia-prateleira_4x5_hook-a_final.mp4 (1080x1350)
- funil-guia-prateleira_4x5_hook-b_final.mp4 (1080x1350)
- funil-guia-prateleira_4x5_hook-c_final.mp4 (1080x1350)
- legendas_hook-a/b/c.srt e .vtt (cue 1 muda por hook; resto igual)

Projeto editável: revisao_motion.py (gera scenes_final/<formato>_<hook>/01-05.jpg) + make_scenes.py/roteiro.md originais preservados. Piloto original mantido em output/funil-guia-prateleira_9x16_hook-a.mp4.

## Lacunas / não testado
- Sem locução/música (decisão pendente no roteiro); vídeos mudos com texto queimado.
- Elegibilidade de anúncio religioso no TikTok não confirmada nesta revisão.
- Destino /montar-sua-guia/ é parte do site (protótipo lp/index.html), não testado aqui.
- Nada publicado em ads. Publicação só com OK do usuário.

## Cortes 15s (pedido de qualidade, 2026-12-11)

Estrutura: gancho 3s (cena 01) + problema 8s (cena 02) + CTA 4s (cena 05), reaproveitando as cenas finais 9:16 já validadas (scenes_final/9x16_<hook>/), sem as cenas 03/04. Legenda queimada legível a 360px, reserva inferior de 180px, peças inteiras (pingente dourado e tassel visíveis por completo nos quadros extraídos aos 1,5s/7s/13s de cada hook).

- output/funil-guia-prateleira_9x16_hook-a_15s_final.mp4, idem hook-b e hook-c (1080x1920, 15,0s, 450 quadros, 30fps, H.264, decode OK, sem faixa de audio)
- output/legendas_hook-a_15s.srt/.vtt (idem b/c): cues 0-3s gancho, 3-11s problema, 11-15s CTA
- UTM por hook segue hook-a|b|c no destino. Audio (locucao/musica) segue pendente do usuario; cortes mudos com texto queimado. Nada publicado em ads.

## Voz com Fish Audio free (s3-pro-free, 2026-12-11)

- Modelo: header `model: s3-pro-free` (mesmo modelo do s3-pro, gratis sob fair use). Voz da biblioteca: "Camila Fabri" (ID_REMOVIDO), feminina de anuncio em pt-BR, escolhida entre padrao/Criativo apos teste: transcreveu 100% no ASR do proprio Fish, F0 mediano ~246 Hz.
- Frases geradas por cena (audio/linha_*.wav, script audio/gerar_voz_fish.py): hook-a 2,80s, hook-b 3,03s (fala termina aos 2,85s), hook-c 3,00s, problema 4,50s, conversa 6,36s, confirma 3,02s, cta 2,27s.
- Montagem: cada frase entra no inicio da sua cena (atraso de 150ms), atempo leve nas frases longas para reduzir buracos de silencio (problema 0,95/0,75 no 15s, conversa 0,88, confirma 0,85), loudnorm I=-16 TP=-1,5. Video copiado sem reencode das versoes mudas validadas.
- QA: transcricao ASR do audio final do hook A 30s e do hook B 15s voltou com todas as frases integras em portugues.
- Arquivos _voz.mp4: 9x16 e 4x5 de 30s (hooks A/B/C) + 9x16 de 15s (A/B/C), todos com faixa AAC, duracao exata 30,0s/15,0s, decode OK. Versoes mudas seguem intactas para comparacao A/B.
- Pendente do usuario: aprovar a voz (trocar a voz e regerar leva minutos) e a decisao de musica/trilha. Nada publicado em ads.

## Feed 15s 4:5, versao site e teste Flow (2026-12-11)

- Feed curto: output/funil-guia-prateleira_4x5_hook-a/b/c_15s_final.mp4 (1080x1350, 15,0s) e _voz (mesma locucao dos 9:16 de 15s). Fecha o pacote de feed: 30s e 15s, mudo e com voz.
- Site: paginas conferidas sem <video> embutido. Gerada versao melhorada do hook A para o site (transicoes suaves pelo preto em vez de corte seco, fade de abertura/encerramento, 28,0s): output/funil-guia-prateleira_9x16_hook-a_site_voz.mp4 e _site_mudo.mp4 (autoplay). Transicao cruzada foi testada e rejeitada (texto fantasma duplicado no meio).
- Flow (conta da loja na aba): projeto novo, foto real dourada animada com Omni 1.2 Flash, 1 geracao de 12 creditos aprovada pelo agente do Flow. Saida flow/teste_flow_hook-a_pushin_720x1280.mp4 (720x1280, 4,0s, 24fps, decode OK, faixa AAC com media -22,7dB). Quadros amostrados (0,1s a 3,9s): push-in suave, conchas/ordem/pingente estaveis, sem morph visivel; o zoom fecha e corta as pontas superiores das tramas no fim, como esperado de um push-in. Clipe-teste ainda nao integrado aos finais (sem texto/CTA); integracao depende de aprovacao.

## UGC no Flow com Omni (2026-12-11, a pedido apos nao gostar dos videos parados)

- Usuario nao aprovou os videos de foto parada e pediu UGC: pessoa segurando guia simples e depois as detalhadas nossas, com o mesmo texto. Gerados no Flow com Omni 1.2 Flash (12 creditos cada, 2 geracoes, conta da loja):
  - flow/ugc1_simples_guia-prateleira_720x1280.mp4 — maos segurando colar simples de contas brancas/azuis claras sem pingente (gerado por texto). Quadros amostrados 0,2s-3,8s: maos normais, sem defeito visivel.
  - flow/ugc2_detalhada_dourada_720x1280.mp4 — maos segurando a guia dourada real (foto de referencia flow_gold.jpg). Amostragem 0,2s-3,8s: 10 conchas na mesma ordem, 1 pingente laranja unico, sem duplicar; as tramas ficam mais finas que no manequim porque a peca esta suspensa nas maos. Nao e a foto identica: e geracao baseada na foto.
- Montagem flow/ugc_montar.py: output/funil-guia-prateleira_9x16_hook-a_ugc_mudo.mp4 e _ugc_voz.mp4 (1080x1920, 15,0s, decode OK). Estrutura: simples 0-4s com hook A, detalhada 4-11s em camera lenta (1,75x) com texto do problema, CTA 11-15s (cena 05 reaproveitada). Voz Fish reaproveitada (hook-a/problema/cta). Audio dos clipes do Flow descartado (quase mudo nos dois).
- Painel do texto da cena detalhada ficou mais baixo/baixo (1660px) para o pingente aparecer; o texto dessa cena e menor que o padrao anterior.
- Lacunas: 720p de origem ampliado para 1080 (look de celular, coerente com UGC); fidelidade conferida em quadros amostrados, nao em todos os 96 quadros; direitos comerciais da geracao nao conferidos; nada publicado.

## Flow Omni, take novo com rosto (2026-12-11, pedido "tenta fazer no flow omni")

- Novo take gerado no Flow com Omni 1.2 Flash (12 creditos, conta da loja): flow/ugc3_rosto_detalhada_720x1280.mp4. Mulher de ~30 anos se filmando em casa, segurando a guia dourada erguida ao lado do rosto, a partir da foto real flow_gold.jpg. Prompt usa "guia" (nunca a palavra em ingles, regra do canal).
- Conferencia em quadros amostrados (0,2s a 3,8s): rosto e maos naturais; a guia aparece inteira suspensa a partir de ~1s, conchas em ordem nos dois lados da queda, 1 pingente laranja unico embaixo, sem pingente inventado nas amostras. Tramas mais finas que na foto do manequim, mesma limitacao do take anterior so com maos.
- Audio do clipe: so ruido (media -54,6dB; transcricao retornou [noise]). Nao ha fala gerada.
- Montagem flow/ugc2_montar.py: output/funil-guia-prateleira_9x16_hook-a_ugc2_mudo.mp4 e _ugc2_voz.mp4 (1080x1920, 15,0s, decode OK). Mesma estrutura do UGC anterior trocando a cena detalhada pelo take com rosto: simples 0-4s (hook A), detalhada com rosto 4-11s em camera lenta 1,75x (texto do problema, painel baixo para o pingente aparecer), CTA 11-15s. Voz Fish reaproveitada.
- Lacunas: 720p ampliado; conferencia por amostragem; uso comercial da geracao nao conferido; texto da cena detalhada menor que o padrao; nada publicado.
