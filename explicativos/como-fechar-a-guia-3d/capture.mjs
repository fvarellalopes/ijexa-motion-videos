import { createRequire } from 'node:module';
import { createCanvas, loadImage } from '/caminho/compartilhado/motion-studio-ijexa/node_modules/@napi-rs/canvas/index.js';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const CHROME_PATH = '/caminho/.cache/hyperframes/chrome/chrome-headless-shell/linux-152.0.7977.30/chrome-headless-shell-linux64/chrome-headless-shell';
const WORK_DIR = '/caminho/do/projeto/blog-fechar-guia-3d';
const OUT_DIR = '/caminho/compartilhado/blog-fechar-guia';
const SCENE_URL = 'file://' + path.join(WORK_DIR, 'scene.html');

const W = 1280;
const H = 720;
const FPS = 30;
const TIMELINE_PATH = path.join(WORK_DIR, 'audio-locutor', 'timeline_v7.json');
const AUDIO_M4A = path.join(WORK_DIR, 'audio-locutor', 'narracao_locutor_v7_norm.m4a');
const TOTAL = fs.existsSync(TIMELINE_PATH)
  ? JSON.parse(fs.readFileSync(TIMELINE_PATH, 'utf8')).total_duration
  : 92.832;
const TOTAL_FRAMES = Math.round(TOTAL * FPS);
const WORKERS = 4;

async function launchBrowser() {
  return chromium.launch({
    args: [
      '--no-sandbox',
      '--use-gl=angle',
      '--use-angle=swiftshader',
      '--enable-webgl',
      '--ignore-gpu-blocklist',
      '--allow-file-access-from-files',
    ],
  });
}

async function renderChunk(workerId, startFrame, endFrame, outSegment, width = W, height = H, urlSuffix = '') {
  const browser = await launchBrowser();
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  await page.goto(SCENE_URL + urlSuffix, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);

  const ff = spawn('ffmpeg', [
    '-y', '-v', 'error',
    '-f', 'image2pipe',
    '-vcodec', 'mjpeg',
    '-r', String(FPS),
    '-i', 'pipe:0',
    '-an',
    '-c:v', 'libx264',
    '-profile:v', 'high',
    '-level', '4.1',
    '-pix_fmt', 'yuv420p',
    '-crf', '18',
    '-preset', 'medium',
    outSegment,
  ], { stdio: ['pipe', 'inherit', 'inherit'] });

  const t0 = Date.now();
  for (let f = startFrame; f < endFrame; f++) {
    await page.evaluate((t) => window.renderAt(t), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95, timeout: 120000 });
    if (!ff.stdin.write(buf)) {
      await new Promise((r) => ff.stdin.once('drain', r));
    }
    if ((f - startFrame) % 50 === 0) {
      const dt = ((Date.now() - t0) / 1000).toFixed(0);
      console.log(`[${width}x${height} W${workerId}] ${f - startFrame}/${endFrame - startFrame} (${dt}s)`);
    }
  }
  ff.stdin.end();
  await new Promise((resolve, reject) => {
    ff.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`W${workerId} ffmpeg exited ${code}`))));
  });
  await browser.close();
  console.log(`[${width}x${height} W${workerId}] DONE (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
}

async function renderFormat({ name, width, height, urlSuffix, mp4Name, posterName, posterTime = 1.8, skipPoster = false }) {
  // 1. Capture crisp 3D studio poster
  if (!skipPoster) {
    const browser = await launchBrowser();
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    await page.goto(SCENE_URL + urlSuffix, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.evaluate((t) => window.renderAt(t), posterTime);
    const posterPath = path.join(OUT_DIR, posterName);
    fs.writeFileSync(posterPath, await page.screenshot({ type: 'png' }));
    console.log(`Saved ${name} poster:`, posterPath);
    await browser.close();
  }

  // 2. Render parallel segments
  const chunkSize = Math.ceil(TOTAL_FRAMES / WORKERS);
  const segments = [];
  const jobs = [];
  for (let w = 0; w < WORKERS; w++) {
    const s = w * chunkSize;
    const e = Math.min(TOTAL_FRAMES, s + chunkSize);
    if (s >= e) continue;
    const segPath = path.join(WORK_DIR, `seg_${name}_${w}.mp4`);
    segments.push(segPath);
    jobs.push(renderChunk(w, s, e, segPath, width, height, urlSuffix));
  }
  await Promise.all(jobs);

  // 3. Concat + mux normalized AAC audio with +faststart
  const listPath = path.join(WORK_DIR, `concat_${name}.txt`);
  fs.writeFileSync(listPath, segments.map((p) => `file '${p}'`).join('\n') + '\n');
  const mp4Path = path.join(OUT_DIR, mp4Name);
  const hasAudio = fs.existsSync(AUDIO_M4A);
  const ffArgs = hasAudio
    ? [
        '-y', '-v', 'error',
        '-f', 'concat', '-safe', '0',
        '-i', listPath,
        '-i', AUDIO_M4A,
        '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'copy',
        '-c:a', 'copy',
        '-shortest',
        '-movflags', '+faststart',
        mp4Path,
      ]
    : [
        '-y', '-v', 'error',
        '-f', 'concat', '-safe', '0',
        '-i', listPath,
        '-c', 'copy',
        '-movflags', '+faststart',
        mp4Path,
      ];
  await new Promise((resolve, reject) => {
    const ff = spawn('ffmpeg', ffArgs, { stdio: 'inherit' });
    ff.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`concat ${name} exited ${code}`))));
  });

  for (const p of segments) fs.rmSync(p, { force: true });
  fs.rmSync(listPath, { force: true });
  console.log(`Saved final ${name} MP4 (${TOTAL.toFixed(3)}s, audio=${hasAudio}):`, mp4Path);
}

async function run() {
  const mode = process.argv[2] || '--preview';
  fs.mkdirSync(OUT_DIR, { recursive: true });

  if (mode === '--preview-v5b') {
    const browser = await launchBrowser();
    // Combined sheet: 2x2 grid of 16:9 (960x540 each => 1920x1080) + 1 tall 9:16 panel on right (608x1080) => 2528x1080
    const sw = 960, sh = 540, vw = 608, vh = 1080;
    const sheet = createCanvas(sw * 2 + vw, sh * 2);
    const sctx = sheet.getContext('2d');

    // Left 2x2: 4c -> 5a -> 5b -> 6 in 16:9
    {
      const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
      await page.goto(SCENE_URL, { waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);

      const frames = [
        { t: 28.1, label: '4c · Contas rentes + nós no meio' },
        { t: 29.2, label: '5a · 1º meio-nó no espaço curto' },
        { t: 31.9, label: '5b · 3 nós compactos rente à conta' },
        { t: 39.6, label: '6 · Selagem (~5 mm) rente à conta' },
      ];
      for (let i = 0; i < frames.length; i++) {
        await page.evaluate((t) => window.renderAt(t), frames[i].t);
        const img = await loadImage(await page.screenshot({ type: 'png' }));
        const col = i % 2, row = Math.floor(i / 2);
        sctx.drawImage(img, 0, 0, 1280, 720, col * sw, row * sh, sw, sh);
        sctx.strokeStyle = 'rgba(31,28,24,0.25)';
        sctx.lineWidth = 2;
        sctx.strokeRect(col * sw + 1, row * sh + 1, sw - 2, sh - 2);
        const txt = `${frames[i].label} (t=${frames[i].t.toFixed(1)}s)`;
        sctx.font = 'bold 15px sans-serif';
        const tw = sctx.measureText(txt).width;
        sctx.fillStyle = 'rgba(31,28,24,0.86)';
        sctx.fillRect(col * sw + sw - tw - 28, row * sh + 54, tw + 16, 26);
        sctx.fillStyle = '#FAF7F2';
        sctx.fillText(txt, col * sw + sw - tw - 20, row * sh + 72);
      }
      await page.close();
    }

    // Right tall panel: 5b in 9:16 vertical
    {
      const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
      await page.goto(SCENE_URL + '?aspect=9x16', { waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);
      await page.evaluate(() => window.renderAt(31.9));
      const img = await loadImage(await page.screenshot({ type: 'png' }));
      sctx.drawImage(img, 0, 0, 1080, 1920, sw * 2, 0, vw, vh);
      sctx.strokeStyle = 'rgba(31,28,24,0.25)';
      sctx.lineWidth = 2;
      sctx.strokeRect(sw * 2 + 1, 1, vw - 2, vh - 2);
      const txt = '9:16 · 5b (nós compactos rente à conta)';
      sctx.font = 'bold 16px sans-serif';
      const tw = sctx.measureText(txt).width;
      sctx.fillStyle = 'rgba(31,28,24,0.86)';
      sctx.fillRect(sw * 2 + 14, vh - 40, tw + 18, 28);
      sctx.fillStyle = '#FAF7F2';
      sctx.fillText(txt, sw * 2 + 23, vh - 21);
      await page.close();
    }

    const outPath = path.join(OUT_DIR, 'preview-ajustes-v5b.png');
    fs.writeFileSync(outPath, sheet.toBuffer('image/png'));
    console.log('Saved v5b continuity preview:', outPath);
    await browser.close();
    return;
  }

  if (mode === '--preview-v5') {
    const browser = await launchBrowser();

    // 1) 16:9 preview sheet (6 frames: Step 4 in 3 moments + Step 5 in 2 moments + Step 6)
    {
      const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
      await page.goto(SCENE_URL, { waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);

      const frames16 = [
        { t: 25.8, label: '4a · Entrando na firma' },
        { t: 26.9, label: '4b · Aproximando na firma' },
        { t: 28.1, label: '4c · Juntos no meio da firma' },
        { t: 29.2, label: '5a · Laço do meio-nó abraçando o fio' },
        { t: 31.9, label: '5b · 3 nós naturais + nova legenda' },
        { t: 39.6, label: '6 · Selagem (~5 mm) + nós na firma' },
      ];
      const sw = 960, sh = 540;
      const sheet = createCanvas(sw * 2, sh * 3);
      const sctx = sheet.getContext('2d');

      for (let i = 0; i < frames16.length; i++) {
        await page.evaluate((t) => window.renderAt(t), frames16[i].t);
        const buf = await page.screenshot({ type: 'png' });
        const img = await loadImage(buf);
        const col = i % 2;
        const row = Math.floor(i / 2);
        sctx.drawImage(img, 0, 0, 1280, 720, col * sw, row * sh, sw, sh);
        sctx.strokeStyle = 'rgba(31,28,24,0.22)';
        sctx.lineWidth = 2;
        sctx.strokeRect(col * sw + 1, row * sh + 1, sw - 2, sh - 2);
        const txt = `${frames16[i].label} (t=${frames16[i].t.toFixed(1)}s)`;
        sctx.font = 'bold 15px sans-serif';
        const tw = sctx.measureText(txt).width;
        sctx.fillStyle = 'rgba(31,28,24,0.84)';
        sctx.fillRect(col * sw + sw - tw - 28, row * sh + 54, tw + 16, 26);
        sctx.fillStyle = '#FAF7F2';
        sctx.fillText(txt, col * sw + sw - tw - 20, row * sh + 72);
      }
      const out16 = path.join(OUT_DIR, 'preview-ajustes-v5-16x9.png');
      fs.writeFileSync(out16, sheet.toBuffer('image/png'));
      console.log('Saved 16:9 v5 preview:', out16);
      await page.close();
    }

    // 2) 9:16 vertical preview sheet (4 frames: Step 1, Step 4b, Step 4c, Step 5)
    {
      const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
      await page.goto(SCENE_URL + '?aspect=9x16', { waitUntil: 'load' });
      await page.evaluate(() => document.fonts.ready);

      const frames9 = [
        { t: 8.6,  label: '9:16 · Passo 1 (nó corrediço)' },
        { t: 26.9, label: '9:16 · Passo 4b (entrando)' },
        { t: 28.1, label: '9:16 · Passo 4c (meio da firma)' },
        { t: 31.9, label: '9:16 · Passo 5 (nós laterais)' },
      ];
      const sw = 540, sh = 960;
      const sheet = createCanvas(sw * 4, sh);
      const sctx = sheet.getContext('2d');

      for (let i = 0; i < frames9.length; i++) {
        await page.evaluate((t) => window.renderAt(t), frames9[i].t);
        const buf = await page.screenshot({ type: 'png' });
        const img = await loadImage(buf);
        sctx.drawImage(img, 0, 0, 1080, 1920, i * sw, 0, sw, sh);
        sctx.strokeStyle = 'rgba(31,28,24,0.22)';
        sctx.lineWidth = 2;
        sctx.strokeRect(i * sw + 1, 1, sw - 2, sh - 2);
        const txt = `${frames9[i].label}`;
        sctx.font = 'bold 16px sans-serif';
        const tw = sctx.measureText(txt).width;
        sctx.fillStyle = 'rgba(31,28,24,0.84)';
        sctx.fillRect(i * sw + 12, sh - 38, tw + 18, 28);
        sctx.fillStyle = '#FAF7F2';
        sctx.fillText(txt, i * sw + 21, sh - 19);
      }
      const out9 = path.join(OUT_DIR, 'preview-ajustes-v5-9x16.png');
      fs.writeFileSync(out9, sheet.toBuffer('image/png'));
      console.log('Saved 9:16 v5 preview:', out9);
      await page.close();
    }

    await browser.close();
    return;
  }

  if (mode === '--preview-slipknot') {
    const browser = await launchBrowser();
    const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    await page.goto(SCENE_URL, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);

    const frames = [
      { t: 4.5,  label: '1a · Argola base (close-up)' },
      { t: 6.4,  label: '1b · Alça dobrada por dentro' },
      { t: 8.6,  label: '1c · Nó corrediço pronto' },
      { t: 10.6, label: '2a · Com folga da conta' },
      { t: 14.5, label: '2b · Apertado rente à conta' },
      { t: 20.5, label: '3 · Cruzando na firma' },
    ];
    const sw = 960, sh = 540;
    const sheet = createCanvas(sw * 2, sh * 3);
    const sctx = sheet.getContext('2d');

    for (let i = 0; i < frames.length; i++) {
      await page.evaluate((t) => window.renderAt(t), frames[i].t);
      const buf = await page.screenshot({ type: 'png' });
      const img = await loadImage(buf);
      const col = i % 2;
      const row = Math.floor(i / 2);
      sctx.drawImage(img, 0, 0, W, H, col * sw, row * sh, sw, sh);
      // Subtle grid divider
      sctx.strokeStyle = 'rgba(31,28,24,0.22)';
      sctx.lineWidth = 2;
      sctx.strokeRect(col * sw + 1, row * sh + 1, sw - 2, sh - 2);
      // Clean label badge placed cleanly at bottom-right (zero HUD overlap)
      const txt = `${frames[i].label} (t=${frames[i].t.toFixed(1)}s)`;
      sctx.font = 'bold 15px sans-serif';
      const tw = sctx.measureText(txt).width;
      sctx.fillStyle = 'rgba(31,28,24,0.84)';
      sctx.fillRect(col * sw + sw - tw - 24, row * sh + sh - 34, tw + 16, 26);
      sctx.fillStyle = '#FAF7F2';
      sctx.fillText(txt, col * sw + sw - tw - 16, row * sh + sh - 16);
    }

    const outPath = path.join(OUT_DIR, 'preview-no-corredico-3d.png');
    fs.writeFileSync(outPath, sheet.toBuffer('image/png'));
    console.log('Saved slip-knot preview:', outPath);
    await browser.close();
    return;
  }

  if (mode === '--preview') {
    const browser = await launchBrowser();
    const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    await page.goto(SCENE_URL, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);

    const times = [1.4, 7.2, 13.0, 17.4, 20.5, 24.4, 27.6, 30.2, 33.2, 35.6];
    const sw = 640, sh = 360;
    const sheet = createCanvas(sw * 2, sh * 5);
    const sctx = sheet.getContext('2d');

    for (let i = 0; i < times.length; i++) {
      await page.evaluate((t) => window.renderAt(t), times[i]);
      const buf = await page.screenshot({ type: 'png' });
      const img = await loadImage(buf);
      const col = i % 2;
      const row = Math.floor(i / 2);
      sctx.drawImage(img, 0, 0, W, H, col * sw, row * sh, sw, sh);
      sctx.fillStyle = 'rgba(31,28,24,0.78)';
      sctx.fillRect(col * sw + sw - 82, row * sh + sh - 30, 74, 24);
      sctx.fillStyle = '#FAF7F2';
      sctx.font = 'bold 13px sans-serif';
      sctx.fillText(`t=${times[i].toFixed(1)}s`, col * sw + sw - 72, row * sh + sh - 13);
    }

    const outPath = path.join(WORK_DIR, 'preview-3d-contact.png');
    fs.writeFileSync(outPath, sheet.toBuffer('image/png'));
    console.log('Saved 3D preview:', outPath);
    await browser.close();
    return;
  }

  if (mode === '--preview-v7b') {
    const browser = await launchBrowser();
    const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
    await page.goto(SCENE_URL, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);

    const frames = [
      { t: 52.0, label: 'Passo 4c · Firma mais visível + nós no meio' },
      { t: 82.0, label: 'Passo 6 · Pontinha ao lado da base azul da chama' },
    ];
    const sw = 1280, sh = 720;
    const sheet = createCanvas(sw * 2, sh);
    const sctx = sheet.getContext('2d');
    for (let i = 0; i < frames.length; i++) {
      await page.evaluate((t) => window.renderAt(t), frames[i].t);
      const img = await loadImage(await page.screenshot({ type: 'png' }));
      sctx.drawImage(img, 0, 0, sw, sh, i * sw, 0, sw, sh);
      sctx.strokeStyle = 'rgba(31,28,24,0.3)';
      sctx.lineWidth = 3;
      sctx.strokeRect(i * sw + 1, 1, sw - 2, sh - 2);
      const txt = `${frames[i].label} (t=${frames[i].t.toFixed(1)}s)`;
      sctx.font = 'bold 20px sans-serif';
      const tw = sctx.measureText(txt).width;
      sctx.fillStyle = 'rgba(31,28,24,0.88)';
      sctx.fillRect(i * sw + sw - tw - 32, 64, tw + 20, 32);
      sctx.fillStyle = '#FAF7F2';
      sctx.fillText(txt, i * sw + sw - tw - 22, 87);
    }
    const outPath = path.join(WORK_DIR, 'check-v7b-2frames.png');
    fs.writeFileSync(outPath, sheet.toBuffer('image/png'));
    console.log('Saved 2-frame check:', outPath);
    await browser.close();
    return;
  }

  if (mode === '--render') {
    await renderFormat({
      name: '16x9',
      width: 1280,
      height: 720,
      urlSuffix: '',
      mp4Name: 'como-amarrar-guia.mp4',
      posterName: 'como-amarrar-guia-poster.png',
      posterTime: 4.0,
    });
    return;
  }

  if (mode === '--render-9x16') {
    await renderFormat({
      name: '9x16',
      width: 720,
      height: 1280,
      urlSuffix: '?aspect=9x16&hd=1',
      mp4Name: 'como-amarrar-guia-vertical.mp4',
      posterName: 'como-amarrar-guia-vertical-poster.png',
      posterTime: 4.0,
      skipPoster: true,
    });
    return;
  }

  if (mode === '--render-both') {
    await renderFormat({
      name: '16x9',
      width: 1280,
      height: 720,
      urlSuffix: '',
      mp4Name: 'como-amarrar-guia.mp4',
      posterName: 'como-amarrar-guia-poster.png',
      posterTime: 4.0,
    });
    await renderFormat({
      name: '9x16',
      width: 720,
      height: 1280,
      urlSuffix: '?aspect=9x16&hd=1',
      mp4Name: 'como-amarrar-guia-vertical.mp4',
      posterName: 'como-amarrar-guia-vertical-poster.png',
      posterTime: 4.0,
    });
    return;
  }
}

run().catch((err) => {
  console.error(err);
  process.exit(1);
});
