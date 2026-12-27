/* Renderiza o vídeo quadro a quadro em 9:16 (30fps), roda QA de margens/sobreposições e gera stills de conferência. */
const fs = require("fs");
const path = require("path");
const { chromium } = require("/caminho/node_modules/playwright");

const CHROME = "/caminho/.hermes/tools/chromium-1208/chrome-linux64/chrome";
const ROOT = __dirname;
const FPS = 30;
const DUR = 37.0;

const modo = process.argv[2] || "qa";
const alvo = path.join(ROOT, "index.html");

(async () => {
  const browser = await chromium.launch({
    executablePath: CHROME,
    args: ["--no-sandbox", "--disable-gpu", "--font-render-hinting=none", "--force-color-profile=srgb"],
  });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const erros = [];
  page.on("pageerror", (e) => erros.push("pageerror: " + e.message));
  page.on("console", (m) => {
    if (m.type() === "error") erros.push("console: " + m.text());
  });

  await page.goto("file://" + alvo, { waitUntil: "load" });
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all(
      [...document.images].map((i) => (i.complete ? null : new Promise((r) => (i.onload = i.onerror = r))))
    );
  });

  const pronto = await page.evaluate(() => ({
    desenho: typeof window.__frame === "function",
    cristais: typeof window.__renderCrystals === "function",
    quadro: typeof window.__duracao === "number" ? window.__duracao : null,
    blocos: (window.__legendas || []).length,
    fontes: ["700 20px Manrope", "500 20px Bodoni"].map((f) => document.fonts.check(f)),
    faltando: [...document.images].filter((i) => !i.naturalWidth).map((i) => i.getAttribute("src")),
  }));
  console.log("pronto", JSON.stringify(pronto));
  if (erros.length) console.log("ERROS", erros.join(" | "));
  if (pronto.faltando.length) throw new Error("Imagens faltando: " + pronto.faltando.join(", "));

  if (modo === "qa") {
    const amostras = [];
    for (let t = 0; t <= DUR - 0.05; t += 0.25) amostras.push(Math.round(t * 100) / 100);
    const problemas = [];
    for (const t of amostras) {
      const out = await page.evaluate((tempo) => {
        window.__frame(tempo);
        const seletor =
          "h1,h2,.marca,.cap,.olho,.tag,.cor-pill,.mat-card,.beat-label,.tag-d,.kicker,.spec,.pilula,.saudacao,.nota,.bloco";
        const vis = [];
        for (const el of document.querySelectorAll(seletor)) {
          let op = 1, no = el;
          while (no && no !== document.body) {
            op *= parseFloat(getComputedStyle(no).opacity || "1");
            no = no.parentElement;
          }
          const r = el.getBoundingClientRect();
          if (op < 0.15 || r.width < 2 || r.height < 2) continue;
          vis.push({
            sel: el.className || el.tagName,
            txt: (el.textContent || "").trim().replace(/\s+/g, " ").slice(0, 42),
            l: Math.round(r.left), t: Math.round(r.top), rr: Math.round(r.right), b: Math.round(r.bottom),
            op: +op.toFixed(2),
          });
        }
        return vis;
      }, t);
      for (const v of out) {
        if (v.l < 44 || v.rr > 1036 || v.t < 80 || v.b > 1700) {
          problemas.push(`t=${t} fora da margem: ${v.txt} [${v.l},${v.t},${v.rr},${v.b}]`);
        }
      }
      for (let i = 0; i < out.length; i++) {
        for (let j = i + 1; j < out.length; j++) {
          const a = out[i], b = out[j];
          const ox = Math.min(a.rr, b.rr) - Math.max(a.l, b.l);
          const oy = Math.min(a.b, b.b) - Math.max(a.t, b.t);
          if (ox > 6 && oy > 6) {
            problemas.push(`t=${t} sobreposição: "${a.txt}" [${a.l},${a.t},${a.rr},${a.b}] x "${b.txt}" [${b.l},${b.t},${b.rr},${b.b}]`);
          }
        }
      }
    }
    console.log("amostras", amostras.length, "problemas", problemas.length);
    if (problemas.length) console.log(problemas.slice(0, 30).join("\n"));
    fs.writeFileSync(path.join(ROOT, "qa.txt"), problemas.join("\n") + "\n");
    await browser.close();
    return;
  }

  if (modo === "stills") {
    const dir = path.join(ROOT, "stills");
    fs.mkdirSync(dir, { recursive: true });
    const marcas = process.argv.slice(3).map(Number);
    for (const t of marcas) {
      await page.evaluate((x) => window.__frame(x), t);
      await page.screenshot({ path: path.join(dir, `t-${t.toFixed(2)}.png`) });
    }
    console.log("stills ok:", marcas.length);
    await browser.close();
    return;
  }

  const dir = path.join(ROOT, "quadros");
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const total = Math.round(DUR * FPS);
  const t0 = Date.now();
  for (let i = 0; i < total; i++) {
    const t = i / FPS;
    await page.evaluate((x) => window.__frame(x), t);
    await page.screenshot({ path: path.join(dir, `f-${String(i).padStart(5, "0")}.jpg`), type: "jpeg", quality: 95 });
    if (i % 150 === 0) console.log(`quadro ${i}/${total} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  console.log("render ok", total, "quadros em", ((Date.now() - t0) / 1000).toFixed(0), "s");
  if (erros.length) console.log("ERROS", erros.join(" | "));
  await browser.close();
})().catch((e) => {
  console.error("FALHOU", e);
  process.exit(1);
});
