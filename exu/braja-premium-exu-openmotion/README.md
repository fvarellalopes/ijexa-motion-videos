# Brajá Premium Exu — Vídeo de Vendas (OpenMotion / HyperFrames)

Peça criada do zero em estrutura modular nativa do **OpenMotion / HyperFrames** (`hyperframes.json`, `index.html`, 6 subcomposições em `compositions/`, faixa de legendas editáveis `data-track-kind="captions"` e áudio nativo `<audio>`).

## Diferenciais desta entrega

- **Estratégia de vendas (Problema -> Solução -> Prova -> Ação):** abre atacando a dor real de quem compra guia genérica de prateleira (fio fraco, plástico, acabamento comum), faz inversão luminosa para o Creme Ateliê revelando o **Brajá Premium Exu**, comprova cada material em closes dominantes (7 fios de vidro, chicote de cristais facetados, caveiras de howlita natural, firmas de Murano, 6 búzios africanos naturais, punhal, caixão e tridente dourado de 5 cm), mostra a escala real de **120 cm** + entrega sem consagração e fecha no CTA do **TikTok Shop** com *Laroyê Exu! Exu é Mojubá!*
- **Voz nova:** locução feminina comercial/publicitária (*Sabrina Locutora*, Fish Audio `s3-pro-free`).
- **Trilha de atabaques (Google Flow Music, zero sinos):** trecho de alta energia da faixa *Heavier and Darker Atabaques* (sessão *Atabaques de Exu*), sem sinos nem efeitos metálicos, normalizada a `-14 LUFS / -1,5 dBTP`.
- **Design e motion novos:** tipografia `Cinzel` + `Plus Jakarta Sans` + `Cormorant Garamond`, contraste entre Obsidiana/Carmim (problema/prova) e Creme Ateliê `#FAF2E2` (solução/escala 120 cm), selos de prova um por vez em tela cheia e régua vertical animada de 120 cm.

## Como validar e regerar

```bash
MOTION_ROOT="/caminho/.local/share/openmotion/apps/0.2.0-9cb14d60dd52cca2"
node "$MOTION_ROOT/scripts/lint-project.mjs" "$MOTION_ROOT" .
"$MOTION_ROOT/node_modules/.bin/hyperframes" render . --output Braja-Premium-Exu-OpenMotion-9x16.mp4
node --experimental-strip-types "$MOTION_ROOT/scripts/verify-export.ts" \
  "$(pwd)/Braja-Premium-Exu-OpenMotion-9x16.mp4" \
  '{"width":1080,"height":1920,"fps":30,"duration":44.5,"audio":"required"}'
```

## Limitações declaradas

- A entrega foi validada e renderizada localmente pelo runtime do OpenMotion (`lint-project.mjs`, `hyperframes` e `verify-export.ts`); o servidor MCP `openmotion-local` (`127.0.0.1:4174`) não respondeu nesta sessão, portanto o projeto não foi aberto no painel visual do Studio (segue como pasta aberta e ZIP editável prontos para importação).
- Licença comercial da voz Fish Audio (`s3-pro-free`) e da trilha do Google Flow Music requer confirmação antes de mídia paga.
- Zona segura das legendas estimada para TikTok Shop, sem teste dentro do app real.
- Confirmação da variação do tridente entre as 4 fotos oficiais ainda pendente.
