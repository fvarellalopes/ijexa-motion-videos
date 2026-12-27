#!/usr/bin/env node
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const root = __dirname;
const inputDir = path.join(root, 'photo-svg');
const previewDir = path.join(root, 'preview-photo-svg');
fs.mkdirSync(previewDir, { recursive: true });

async function main() {
  const browser = await chromium.launch({ headless: true, executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const page = await browser.newPage({ viewport: { width: 1024, height: 1024 }, deviceScaleFactor: 1 });
  const files = fs.readdirSync(inputDir).filter((name) => name.endsWith('.svg')).sort();
  const results = [];
  for (const name of files) {
    const svg = fs.readFileSync(path.join(inputDir, name), 'utf8');
    const parse = await page.evaluate((source) => {
      const doc = new DOMParser().parseFromString(source, 'image/svg+xml');
      const error = doc.querySelector('parsererror');
      return { valid: !error, error: error ? error.textContent.slice(0, 240) : null };
    }, svg);
    if (!parse.valid) throw new Error(`${name}: XML inválido: ${parse.error}`);
    await page.setContent(`<style>html,body{margin:0;width:1024px;height:1024px;background:#fff;overflow:hidden}svg{display:block;width:1024px;height:1024px}</style>${svg}`, { waitUntil: 'load' });
    await page.screenshot({ path: path.join(previewDir, name.replace(/\.svg$/, '.png')) });
    results.push({ file: name, validXml: true });
  }
  await browser.close();
  console.log(JSON.stringify(results));
}

main().catch((error) => { console.error(error.stack || error); process.exit(1); });
