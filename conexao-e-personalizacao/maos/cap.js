// Grava a cena das mãos do protótipo como parte do filme: fundo escuro, sem pingente, sem raios, textos do roteiro.
// v=maos1: abertura, 0 a 8 s. v=maos2: fechamento, 40 a 44,5 s. q=t1,t2: quadros de prova.
import TXT from '../src/textos.json';
const W = 1080, H = 1920, Z = 1.5, cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, su = u => { u = cl(u); return u * u * u * (u * (6 * u - 15) + 10); }, sai = u => 1 - (1 - cl(u)) ** 3;
const manda = (u, b) => fetch(u, { method: 'POST', body: b });
const trilho = (t, ks) => { if (t <= ks[0][0]) return ks[0][1]; for (let i = 0; i < ks.length - 1; i++) if (t < ks[i + 1][0]) return lerp(ks[i][1], ks[i + 1][1], su((t - ks[i][0]) / (ks[i + 1][0] - ks[i][0]))); return ks[ks.length - 1][1]; };
// tempo do filme -> rolagem do protótipo: mãos com espaço, entrelaçam, o fio corre, a firma fecha, viram luz e a guia se abre
const ROLA = [[0, .72], [2.5, .95], [3.3, 1.30], [4.9, 2.22], [5.55, 2.56], [7.0, 2.96], [7.15, 3.30], [8.0, 4.76]], ZOOM = [[0, 1.16], [2.6, 1.40], [4.6, 1.10], [7.0, 1.06], [8.0, 1.0]], CY = [[0, 1090], [2.6, 1090], [4.6, 1230], [7.0, 1250], [8.0, 960]];
export async function captura(c) {
  const q = new URLSearchParams(location.search), v = q.get('v') || 'maos1', x2 = new OffscreenCanvas(W, H).getContext('2d', { willReadFrequently: true });
  const F = (n, t) => `${t}px ${n === 's' ? 'Titulo' : 'Texto'}`;
  const bate = (t, a, z, txt, y, tam, cor, f = 's') => { if (t < a || t >= z) return; const u = cl((t - a) / .133), e = lerp(1.12, 1, sai(u)), o = cl((z - t) / .25); x2.save(); x2.globalAlpha = cl(u * 2.5) * o; x2.translate(W / 2, y); x2.scale(e, e); x2.font = F(f, tam); x2.fillStyle = cor; x2.textAlign = 'center'; x2.shadowColor = 'rgba(20,7,10,.55)'; x2.shadowBlur = 18; txt.split('\n').forEach((l, i) => x2.fillText(l, 0, i * tam * 1.08)); x2.restore(); };
  try {
    for (const [n, f] of [['Titulo', 'DMSerifDisplay-Regular.ttf'], ['Texto', 'NunitoSans-800.ttf']]) { const w = new FontFace(n, `url(/fontes/${f})`); await w.load(); document.fonts.add(w); }
    await manda('/log', 'dims ' + c.dims()); const [w0, hl] = c.dims(); c.renderer.setPixelRatio(Z); c.renderer.setSize(w0, hl, false); c.A.dustU.uPx.value = c.dims()[2] * Z / (2 * Math.tan(Math.PI / 12)); c.A.hands.forEach(h => h.auras.forEach(m => { m.material.opacity = .55; }));
    c.A.update(.7, 0, 0, 0); await new Promise(r => setTimeout(r, 300)); // o protótipo tem uma entrada de 2 s no primeiro quadro: já passou
    const passo = t => { const fim = t >= 40, T = fim ? 2.9 : trilho(t, ROLA), time = 30 + t; c.story(T); c.shared.uTime.value = time; c.A.update(T, time, 0, 0); c.A.halo.material.uniforms.uA.value *= .22 * (1 - su((time - 30 - 5.9) / .7)) + .03; c.A.dustU.uA.value *= .5; return [T, fim]; };
    const desenha = t => { const [T, fim] = passo(t); c.renderer.render(c.A.scene, c.A.cam);
      const esc = fim ? 1 : 1 - su((t - 7.25) / .5), z = fim ? 1.04 + .03 * (t - 40) / 4.5 : trilho(t, ZOOM), cy = fim ? 1120 : trilho(t, CY);
      x2.globalAlpha = 1; x2.globalCompositeOperation = 'source-over'; let g = x2.createRadialGradient(W / 2, 1000, 200, W / 2, 1000, 1150); g.addColorStop(0, '#ffffff'); g.addColorStop(.55, '#FFFDF6'); g.addColorStop(1, '#f4ead8'); x2.fillStyle = g; x2.fillRect(0, 0, W, H);
      if (esc > 0) { g = x2.createRadialGradient(W / 2, 1060, 80, W / 2, 1060, 1250); g.addColorStop(0, '#4A0E1A'); g.addColorStop(.5, '#2C0A12'); g.addColorStop(1, '#14070A'); x2.globalAlpha = esc; x2.fillStyle = g; x2.fillRect(0, 0, W, H); x2.globalAlpha = 1; }
      const sw = W * Z / z, sh = H * Z / z, sx = cl(W * Z / 2 - sw / 2, 0, W * Z - sw), sy = cl(cy * Z - sh * (cy / H), 0, H * Z - sh); x2.imageSmoothingQuality = 'high'; x2.drawImage(c.canvas, sx, sy, sw, sh, 0, 0, W, H);
      const CR = '#FFF6E6', OU = '#F2C14E';
      if (!fim) { bate(t, -1, 4.35, TXT.abre, 330, 92, CR); bate(t, 4.5, 7.3, TXT.frase, 330, 124, OU); const u = Math.abs(t - 8) / .14; if (u < 1 && t < 8) { x2.globalAlpha = (1 - u) ** 1.5; x2.fillStyle = '#fffaf0'; x2.fillRect(0, 0, W, H); x2.globalAlpha = 1; } }
      else { bate(t, 40, 99, 'Personalize a sua', 330, 124, OU); bate(t, 40.5, 99, 'com a orientação da sua casa', 430, 52, CR, 'n'); bate(t, 41.0, 99, 'Enviada sem cruzamento ou consagração.', 1630, 46, CR, 'n'); } };
    const aquece = t => { if (t < 40) for (let s = Math.max(0, t - 6); s < t; s += .1) passo(s); };
    if (q.get('q')) for (const t of q.get('q').split(',').map(Number)) { const i0 = performance.now(); aquece(t); desenha(t); await manda('/log', 'q ' + t + ' ' + Math.round(performance.now() - i0) + ' ms'); const b = await x2.canvas.convertToBlob({ type: 'image/png' }); await manda(`/png?n=maos-${t.toFixed(2)}`, b); }
    else { const t0 = v === 'maos2' ? 40 : 0, n = v === 'maos2' ? 135 : 240, a = +(q.get('a') || 0), z = Math.min(n, +(q.get('z') || n)); aquece(t0 + a / 30); let fila = Promise.resolve();
      for (let f = a; f < z; f++) { desenha(t0 + f / 30); const dd = x2.getImageData(0, 0, W, H).data; await fila; fila = manda('/quadro', dd); if (f % 30 === 0) manda('/log', `quadro ${f}/${n}`); } await fila; }
  } catch (e) { await manda('/log', 'ERRO ' + (e.stack || e)); }
  await manda('/fim', 'x');
}
