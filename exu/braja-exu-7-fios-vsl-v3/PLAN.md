# VSL v3 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (native, sem subagentes) — a solicitação do usuário já autorizou execução direta até o MP4.

**Goal:** Renderizar a v3 da VSL do Brajá de Exu 7 Fios (1080×1920/30fps/38,4s) com acabamento superior ao da v2, usando o mesmo pipeline local, e validar QA técnico + revisão visual do Design Critic.

**Architecture:** HTML+GSAP pausado exposto como `window.__frame(t)`, render quadro a quadro no Chromium headless via Playwright, mux com FFmpeg usando o master.wav da v2. Camadas: fundo < fio de luz (decorativo) < fotos/texto < legendas < vinheta/grão/lâmina.

**Tech Stack:** HTML/CSS, GSAP local, Playwright (Chromium 1208), Python (numpy/scipy para QA de brilho), FFmpeg.

**Spec:** `SPEC.md` (mesma pasta).

## Global Constraints
- Fotos: apenas `assets/uso/foto-real-inteira.jpg`, `foto-site-frente.png`, `foto-site-detalhes.png`, `foto-site-pingentes.png`.
- Margens de texto QA: left ≥40, right ≤1040, top ≥60, bottom ≤1700.
- Legenda: ≤948 px de largura, faixa vertical 168–1330 px (render usa bottom:236px).
- `.fio-luz` e derivados: z-index ≤2; fotos/painéis ≥3.
- Cena 2 usa object-fit:contain (peça inteira, sem cortar a base).
- Quadro 0: painel hero com opacity ≥0.9 e imagem carregada.

## Review Focus
- Legenda sobre foto clara (cena 2, 4): bloco escuro garante contraste.
- Corte da lâmina esconde a troca de cena: nenhum texto novo entra antes do fim da passada.
- Peça nunca cortada na base (cena 2 contain; cena 5 object-position não esconde o fim do fio).

---

### Task 1: Base v3
- [x] Copiar assets (hardlink), scripts, legendas e narracao da v2.
- [x] Escrever SPEC.md e este plano.

### Task 2: HTML v3
- [x] Adicionar camada `.fio-luz` (SVG 1080×1920, path contínuo, z-index 2) e ticks de canto.
- [x] Manter 6 cenas e legendas; ajustar z-index dos painéis para ≥3.

### Task 3: anim.js v3
- [x] Animar o fio de luz por cena (stroke-dashoffset), sem tocar na peça.
- [x] Reforçar parallax do gancho, régua da cena 2, chips da cena 3, cartões da cena 4.

### Task 4: QA programático
- [x] `node render.cjs qa` sem problemas (96 amostras, 0 problemas).
- [x] QA de quadro 0: painel visível (script Python com PIL na still t=0.00).
- [x] QA de camada: grep z-index do fio < z-index dos painéis.

### Task 5: Piloto 8 s + revisão
- [x] Renderizar stills 0-8 s (0,5 s) e montar folha de contato `piloto/piloto-v3.jpg`.
- [x] Enviar ao Design Critic (send_message com anexo) e incorporar correções objetivas.

### Task 6: Render final
- [x] `node render.cjs render` (1152 quadros) → ffmpeg → `Braj-de-Exu-7-Fios-VSL-v3.mp4`.
- [x] ffprobe: 1080×1920, 30fps, h264+aac, duração 38,4 s.
- [x] Extrair stills de conferência de conferência; limpar `quadros/` (disco em 94%).
- [x] README.md da v3 + ZIP do projeto editável.
