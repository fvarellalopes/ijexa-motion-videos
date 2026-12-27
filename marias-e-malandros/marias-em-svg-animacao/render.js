#!/usr/bin/env node

const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { execFileSync } = require('node:child_process');
const { chromium } = require('playwright');

const ROOT = __dirname;
const sourcePath = path.join(ROOT, 'maria-padilha-refined2.svg');
const outDir = path.join(ROOT, 'out');
const outMp4 = path.join(outDir, 'maria-padilha-montagem-v1.mp4');
const frameDir = fs.mkdtempSync(path.join(os.tmpdir(), 'maria-svg-frames-'));

fs.mkdirSync(outDir, { recursive: true });

function makeAnimatableSvg(svg) {
  // Keep the model's original SVG transforms. Each individual use becomes a
  // wrapper whose CSS transform is the animated entrance from a different side.
  let pieceIndex = 0;
  svg = svg.replace(/<use\s+([^>]*?)\s*\/>/g, (full, attrs) => {
    if (attrs.includes('href="#dress-outline"')) return full;
    const i = pieceIndex++;
    return `<g class="piece" data-piece="${i}"><use ${attrs}/></g>`;
  });

  svg = svg.replace('<svg ', '<svg id="art" preserveAspectRatio="xMidYMid meet" ');
  svg = svg.replace('id="background"', 'id="background" class="background-layer"');
  svg = svg.replace('id="dress"', 'id="dress" class="dress-layer"');
  svg = svg.replace('id="neckline-cords"', 'id="neckline-cords" class="structure-layer cords-layer"');
  svg = svg.replace('id="necklace-clasp"', 'id="necklace-clasp" class="structure-layer clasp-layer"');
  svg = svg.replace('id="pendant"', 'id="pendant" class="structure-layer pendant-layer"');
  svg = svg.replace('id="waist-adjustment"', 'id="waist-adjustment" class="structure-layer waist-layer"');
  return { svg, pieceCount: pieceIndex };
}

function pageHtml(svg, pieceCount) {
  return `<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<style>
  :root { color-scheme: light; }
  * { box-sizing: border-box; }
  html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #fff; }
  #stage { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #fff; }
  #art-wrap { position: absolute; left: 60px; top: 330px; width: 960px; height: 960px; }
  #art { width: 960px; height: 960px; display: block; overflow: visible; }
  .background-layer { opacity: 0; animation: bgIn .42s ease-out both; }
  .dress-layer { opacity: 0; transform-box: fill-box; transform-origin: 50% 50%; animation: dressIn .72s cubic-bezier(.16, 1, .3, 1) .16s both; }
  .structure-layer { opacity: 0; transform-box: fill-box; transform-origin: 50% 50%; }
  .cords-layer { animation: edgeIn .7s cubic-bezier(.16, 1, .3, 1) .32s both; }
  .clasp-layer { animation: edgeIn .68s cubic-bezier(.16, 1, .3, 1) 3.68s both; }
  .pendant-layer { animation: pendantIn .82s cubic-bezier(.16, 1, .3, 1) 4.02s both; }
  .waist-layer { animation: waistIn .76s cubic-bezier(.16, 1, .3, 1) 4.50s both; }
  .piece { opacity: 0; transform-box: fill-box; transform-origin: 50% 50%; animation: pieceIn .62s cubic-bezier(.16, 1, .3, 1) var(--delay) both; }
  @keyframes bgIn { from { opacity: 0; } to { opacity: 1; } }
  @keyframes dressIn { from { opacity: 0; transform: translateY(18px) scale(.985); } to { opacity: 1; transform: translateY(0) scale(1); } }
  @keyframes edgeIn { from { opacity: 0; transform: translate(var(--edge-x), var(--edge-y)) rotate(var(--edge-r)) scale(.92); } to { opacity: 1; transform: translate(0, 0) rotate(0) scale(1); } }
  @keyframes pendantIn { from { opacity: 0; transform: translateY(-180px) rotate(-28deg) scale(.55); } to { opacity: 1; transform: translate(0, 0) rotate(0) scale(1); } }
  @keyframes waistIn { from { opacity: 0; transform: translateY(220px) rotate(20deg) scale(.72); } to { opacity: 1; transform: translate(0, 0) rotate(0) scale(1); } }
  @keyframes pieceIn { from { opacity: 0; transform: translate(var(--dx), var(--dy)) rotate(var(--rot)) scale(var(--scale)); } to { opacity: 1; transform: translate(0, 0) rotate(0) scale(1); } }
</style>
</head>
<body>
<main id="stage"><div id="art-wrap">${svg}</div></main>
<script>
  const pieces = [...document.querySelectorAll('.piece')];
  const directions = [
    [-1, -0.35], [0.78, -1], [1, 0.3], [-0.72, 1],
    [-1, 0.5], [0.25, -1], [1, -0.65], [-0.85, 0.8],
    [0.95, 0.7], [-0.35, -1], [1, -0.1], [-1, -0.8]
  ];
  const counts = ${pieceCount};
  pieces.forEach((el, i) => {
    const [sx, sy] = directions[i % directions.length];
    const radius = 240 + ((i * 83) % 220);
    const dx = Math.round(sx * radius + (((i * 37) % 65) - 32));
    const dy = Math.round(sy * radius + (((i * 53) % 75) - 37));
    const rot = ((i * 47) % 181) - 90;
    const scale = (0.42 + ((i * 17) % 44) / 100).toFixed(2);
    const delay = (0.52 + (i / Math.max(1, counts - 1)) * 4.18 + ((i * 11) % 9) / 100).toFixed(3);
    el.style.setProperty('--dx', dx + 'px');
    el.style.setProperty('--dy', dy + 'px');
    el.style.setProperty('--rot', rot + 'deg');
    el.style.setProperty('--scale', scale);
    el.style.setProperty('--delay', delay + 's');
  });
  for (const [id, x, y, r] of [
    ['neckline-cords', -180, -40, -22],
    ['necklace-clasp', 130, -120, 28]
  ]) {
    const el = document.getElementById(id);
    if (el) { el.style.setProperty('--edge-x', x + 'px'); el.style.setProperty('--edge-y', y + 'px'); el.style.setProperty('--edge-r', r + 'deg'); }
  }
  window.setFrame = async (ms) => {
    for (const anim of document.getAnimations()) { anim.pause(); anim.currentTime = ms; }
    await new Promise(requestAnimationFrame);
  };
  window.ready = true;
</script>
</body>
</html>`;
}

async function main() {
  const source = fs.readFileSync(sourcePath, 'utf8');
  const { svg, pieceCount } = makeAnimatableSvg(source);
  const browser = await chromium.launch({ headless: true, executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.setContent(pageHtml(svg, pieceCount), { waitUntil: 'load' });
  await page.waitForFunction(() => window.ready === true);

  const fps = 24;
  const duration = 6.4;
  const totalFrames = Math.round(duration * fps);
  for (let frame = 0; frame < totalFrames; frame++) {
    const ms = (frame / fps) * 1000;
    await page.evaluate((time) => window.setFrame(time), ms);
    await page.screenshot({ path: path.join(frameDir, `frame-${String(frame).padStart(4, '0')}.png`) });
  }
  await browser.close();

  execFileSync('ffmpeg', [
    '-y', '-hide_banner', '-loglevel', 'error',
    '-framerate', String(fps), '-i', path.join(frameDir, 'frame-%04d.png'),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', outMp4
  ], { stdio: 'inherit' });

  fs.rmSync(frameDir, { recursive: true, force: true });
  console.log(JSON.stringify({ output: outMp4, pieceCount, fps, duration, frames: totalFrames }));
}

main().catch((error) => {
  console.error(error.stack || error);
  try { fs.rmSync(frameDir, { recursive: true, force: true }); } catch {}
  process.exit(1);
});
