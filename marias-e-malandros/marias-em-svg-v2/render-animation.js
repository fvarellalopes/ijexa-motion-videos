#!/usr/bin/env node
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { execFileSync } = require('node:child_process');
const { chromium } = require('playwright');

const root = __dirname;
const parts = path.join(root, 'parts');
const outDir = path.join(root, 'out');
const outMp4 = path.join(outDir, 'marias-pecas-vetoriais-v1.mp4');
const frameDir = fs.mkdtempSync(path.join(os.tmpdir(), 'marias-vector-frames-'));
fs.mkdirSync(outDir, {recursive:true});

function cleanSvg(raw, scene) {
  return raw
    .replace(/<\?xml[^>]*>\s*/,'')
    .replace(/<title>[\s\S]*?<\/title>/,'')
    .replace(/<desc>[\s\S]*?<\/desc>/,'')
    .replace(/<svg[^>]*>/, `<svg class="art" data-scene="${scene}" viewBox="0 0 1030 1287" preserveAspectRatio="xMidYMid meet">`)
    .replace(/<\/svg>\s*$/,'');
}

function addMotion(svg, offset, seed) {
  let i = 0;
  return svg.replace(/<g\s+([^>]*class="piece[^>]*)>/g, (m, attrs) => {
    const dirs = [[-1,-.8],[.8,-1],[1,.25],[-.85,.7],[.55,1],[-1,.2],[.9,-.6],[-.3,-1]];
    const [sx, sy] = dirs[(i + seed) % dirs.length];
    const radius = 210 + ((i * 71) % 260);
    const dx = Math.round(sx * radius + ((i*29)%55)-27);
    const dy = Math.round(sy * radius + ((i*43)%65)-32);
    const rot = ((i * 41 + seed*13) % 160) - 80;
    const scale = (0.48 + ((i * 17) % 36) / 100).toFixed(2);
    const delay = (offset + 0.55 + (i / Math.max(1, 120)) * 2.2 + ((i*7)%11)/100).toFixed(3);
    i++;
    return `<g ${attrs} style="--dx:${dx}px;--dy:${dy}px;--rot:${rot}deg;--scale:${scale};--delay:${delay}s">`;
  });
}

function html(nav, mul) {
  const n = addMotion(cleanSvg(nav,'navalha'), 0, 0);
  const m = addMotion(cleanSvg(mul,'mulambo'), 4.55, 3);
  return `<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><style>
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#fff;font-family:Arial,sans-serif;color:#252127}
#stage{position:relative;width:1080px;height:1920px;background:linear-gradient(#fff 0%,#fbf7f7 100%);overflow:hidden}
.headline{position:absolute;top:95px;left:80px;width:920px;text-align:center;font-size:42px;letter-spacing:3px;font-weight:700;color:#311c2c;z-index:4}
.sub{position:absolute;top:166px;left:130px;width:820px;text-align:center;font-size:22px;letter-spacing:1px;color:#755a70;z-index:4}
.scene{position:absolute;left:78px;top:292px;width:924px;height:1220px;opacity:0}
.scene .art{width:100%;height:100%;display:block;overflow:visible}
.scene-one{animation:sceneOne 9s ease both}.scene-two{animation:sceneTwo 9s ease both}
.structure{opacity:0;animation:structureIn .58s cubic-bezier(.16,1,.3,1) var(--structure-delay) both}
.piece{opacity:0;transform-box:fill-box;transform-origin:center;animation:pieceIn .58s cubic-bezier(.16,1,.3,1) var(--delay) both}
.scene-label{position:absolute;bottom:12px;left:0;width:100%;text-align:center;font-size:30px;letter-spacing:2px;font-weight:700;color:#3a1b35;opacity:0;z-index:5}
.scene-one .scene-label{animation:labelOne 9s ease both}.scene-two .scene-label{animation:labelTwo 9s ease both}
@keyframes pieceIn{0%{opacity:0;transform:translate(var(--dx),var(--dy)) rotate(var(--rot)) scale(var(--scale))}70%{opacity:1}100%{opacity:1;transform:translate(0,0) rotate(0) scale(1)}}
@keyframes structureIn{0%{opacity:0;stroke-dasharray:2000;stroke-dashoffset:2000}100%{opacity:1;stroke-dasharray:2000;stroke-dashoffset:0}}
@keyframes sceneOne{0%,5%{opacity:0}8%,45%{opacity:1}51%,100%{opacity:0}}
@keyframes sceneTwo{0%,50%{opacity:0}56%,93%{opacity:1}100%{opacity:0}}
@keyframes labelOne{0%,8%{opacity:0}13%,44%{opacity:1}50%,100%{opacity:0}}
@keyframes labelTwo{0%,55%{opacity:0}61%,92%{opacity:1}100%{opacity:0}}
</style></head><body><main id="stage">
<div class="headline">SUA MARIA PRECISA DE UMA GUIA?</div><div class="sub">Cada peça encontra seu lugar.</div>
<section class="scene scene-one"><div class="scene-label">MARIA NAVALHA</div>${n}</section>
<section class="scene scene-two"><div class="scene-label">MARIA MULAMBO</div>${m}</section>
</main><script>
const structures=[...document.querySelectorAll('.structure')];
structures.forEach((el,i)=>el.style.setProperty('--structure-delay',(i%4*.12+.35)+'s'));
window.setFrame=async(ms)=>{for(const a of document.getAnimations()) {a.pause();a.currentTime=ms} await new Promise(requestAnimationFrame)};
window.ready=true;
</script></body></html>`;
}

async function main(){
  const nav=fs.readFileSync(path.join(parts,'maria-navalha-vetorial.svg'),'utf8');
  const mul=fs.readFileSync(path.join(parts,'maria-mulambo-vetorial.svg'),'utf8');
  const browser=await chromium.launch({headless:true,executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
  const page=await browser.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  await page.setContent(html(nav,mul),{waitUntil:'load'});
  await page.waitForFunction(()=>window.ready===true);
  const fps=24, duration=9, total=Math.round(fps*duration);
  for(let frame=0;frame<total;frame++){
    await page.evaluate(t=>window.setFrame(t),frame/fps*1000);
    await page.screenshot({path:path.join(frameDir,`frame-${String(frame).padStart(4,'0')}.png`)});
  }
  await browser.close();
  execFileSync('ffmpeg',['-y','-hide_banner','-loglevel','error','-framerate',String(fps),'-i',path.join(frameDir,'frame-%04d.png'),'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',outMp4],{stdio:'inherit'});
  fs.rmSync(frameDir,{recursive:true,force:true});
  console.log(JSON.stringify({output:outMp4,fps,duration,frames:total}));
}
main().catch(e=>{console.error(e.stack||e);try{fs.rmSync(frameDir,{recursive:true,force:true})}catch{}process.exit(1)});
