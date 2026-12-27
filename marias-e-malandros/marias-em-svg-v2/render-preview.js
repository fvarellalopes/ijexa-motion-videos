#!/usr/bin/env node
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const root = __dirname;
const out = path.join(root, 'preview');
fs.mkdirSync(out, { recursive: true });

async function main() {
  const browser = await chromium.launch({headless:true, executablePath:'/usr/bin/google-chrome', args:['--no-sandbox']});
  const page = await browser.newPage({viewport:{width:1030,height:1287}, deviceScaleFactor:1});
  const names = ['maria-navalha-vetorial.svg','maria-mulambo-vetorial.svg'];
  const results=[];
  for (const name of names) {
    const svg=fs.readFileSync(path.join(root,'parts',name),'utf8');
    await page.setContent(`<!doctype html><html><body style="margin:0;background:#fff">${svg}</body></html>`, {waitUntil:'load'});
    const valid = await page.evaluate((raw) => {
      const doc = new DOMParser().parseFromString(raw, 'image/svg+xml');
      return !doc.querySelector('parsererror') && doc.documentElement.localName === 'svg';
    }, svg);
    const file=path.join(out,name.replace('.svg','.png'));
    await page.screenshot({path:file});
    results.push({name,valid, file});
  }
  await browser.close();
  console.log(JSON.stringify(results));
}
main().catch(e=>{console.error(e.stack||e);process.exit(1)});
