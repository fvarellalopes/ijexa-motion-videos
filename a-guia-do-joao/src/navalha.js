// Silhueta de Maria Navalha: chapéu de aba com fita e rosa, cabelo comprido, blusa de ombro largo e saia longa rodada.
// Uma mão toca a aba do chapéu (cumprimento), a outra segura a saia. Sem rosto e sem navalha.
// Mesma assinatura do pintaVeludo: pintaNavalha(x, w, h, o). O desenho é o mesmo na cena 2 (escura) e na cena 11 (acesa).
const PI2 = Math.PI * 2;
function curva(x, pts) { // passa macio por todos os pontos e fecha
  const n = pts.length, q = i => pts[(i + n) % n]; x.beginPath(); x.moveTo(...q(0)); for (let i = 0; i < n; i++) { const [a, b, c, d] = [q(i - 1), q(i), q(i + 1), q(i + 2)], k = 1 / 6; x.bezierCurveTo(b[0] + (c[0] - a[0]) * k, b[1] + (c[1] - a[1]) * k, c[0] - (d[0] - b[0]) * k, c[1] - (d[1] - b[1]) * k, c[0], c[1]); } x.closePath(); }
function membro(x, pts, w0, w1) { // braço: traço que afina, com cotovelo redondo
  const N = 40; for (let i = 0; i <= N; i++) { const u = i / N, a = 1 - u, X = a * a * pts[0][0] + 2 * a * u * pts[1][0] + u * u * pts[2][0], Y = a * a * pts[0][1] + 2 * a * u * pts[1][1] + u * u * pts[2][1]; x.beginPath(); x.arc(X, Y, w0 + (w1 - w0) * u, 0, PI2); x.fill(); } }
// medidas em fração da altura; x = 0 no eixo do corpo
export const NAV = { eixo: .5, chapeu: { x: -.004, y: .150, giro: -.17 } };
function noChapeu(x, f) { x.save(); x.translate(NAV.chapeu.x, NAV.chapeu.y); x.rotate(NAV.chapeu.giro); f(); x.restore(); }
function forma(x) {
  // saia rodada, puxada de lado pela mão, com barra em ondas
  curva(x, [[-.050, .440], [-.060, .475], [-.098, .60], [-.150, .76], [-.212, .925], [-.196, .962], [-.150, .948], [-.105, .978], [-.052, .957], [.0, .985], [.055, .960], [.108, .980], [.160, .950], [.214, .958], [.248, .915], [.232, .80], [.205, .68], [.172, .575], [.120, .535], [.066, .475], [.050, .440]]); x.fill();
  // tronco: ombros à mostra pela gola larga, cintura
  curva(x, [[-.022, .262], [-.060, .280], [-.092, .298], [-.090, .335], [-.066, .385], [-.052, .440], [-.054, .470], [.054, .470], [.052, .440], [.066, .385], [.090, .335], [.092, .298], [.060, .280], [.022, .262]]); x.fill();
  x.fillRect(-.020, .215, .040, .07); // pescoço
  // cabelo comprido, em ondas, atrás dos ombros
  curva(x, [[-.034, .160], [-.056, .195], [-.060, .235], [-.076, .270], [-.070, .312], [-.082, .350], [-.052, .372], [-.030, .330], [.030, .330], [.056, .378], [.088, .352], [.076, .312], [.084, .270], [.064, .235], [.058, .195], [.036, .160]]); x.fill();
  x.beginPath(); x.ellipse(0, .188, .040, .050, 0, 0, PI2); x.fill(); // cabeça
  noChapeu(x, () => { x.beginPath(); x.moveTo(-.118, .010); x.bezierCurveTo(-.085, -.010, -.060, -.012, 0, -.012); x.bezierCurveTo(.060, -.012, .085, -.012, .118, -.004); x.bezierCurveTo(.098, .022, .050, .026, 0, .026); x.bezierCurveTo(-.050, .026, -.095, .028, -.118, .010); x.fill(); // aba
    x.beginPath(); x.moveTo(-.056, .004); x.bezierCurveTo(-.056, -.035, -.050, -.070, -.036, -.082); x.bezierCurveTo(-.022, -.092, -.010, -.074, .002, -.074); x.bezierCurveTo(.014, -.074, .024, -.094, .038, -.082); x.bezierCurveTo(.052, -.068, .056, -.035, .056, .004); x.closePath(); x.fill(); }); // copa com o vinco
  membro(x, [[-.082, .306], [-.205, .335], [-.150, .245]], .0205, .0165); membro(x, [[-.150, .245], [-.140, .215], [-.106, .180]], .0165, .0125); // braço que toca a aba
  x.beginPath(); x.ellipse(-.103, .176, .013, .019, .7, 0, PI2); x.fill();
  membro(x, [[.082, .306], [.128, .39], [.138, .455]], .0205, .0165); membro(x, [[.138, .455], [.148, .50], [.158, .555]], .0165, .0125); x.beginPath(); x.ellipse(.160, .562, .0125, .019, -.3, 0, PI2); x.fill(); // braço que segura a saia
}
function rosa(x, cx, cy, r, cor, risco) { x.fillStyle = cor; for (let i = 0; i < 6; i++) { const a = i / 6 * PI2; x.beginPath(); x.arc(cx + Math.cos(a) * r * .52, cy + Math.sin(a) * r * .52, r * .56, 0, PI2); x.fill(); } x.strokeStyle = risco; x.lineWidth = r * .13; x.lineCap = 'round'; x.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * PI2 * 1.9, q = r * .08 + r * .68 * i / 40; x[i ? 'lineTo' : 'moveTo'](cx + Math.cos(a) * q, cy + Math.sin(a) * q); } x.stroke(); }
function detalhes(x, o) { // fita e rosa do chapéu, faixa da cintura e pregas: é isso que diz quem ela é
  const f = o.fita || '#8f1524'; noChapeu(x, () => { x.fillStyle = f; x.beginPath(); x.moveTo(-.0565, -.004); x.quadraticCurveTo(0, .010, .0565, -.004); x.lineTo(.0555, -.026); x.quadraticCurveTo(0, -.012, -.0555, -.026); x.closePath(); x.fill(); rosa(x, .050, -.016, .021, o.rosa || '#b31c2c', o.risco || '#5c0d18'); });
  x.fillStyle = f; x.beginPath(); x.moveTo(-.0525, .438); x.quadraticCurveTo(0, .450, .0525, .438); x.lineTo(.0555, .460); x.quadraticCurveTo(0, .473, -.0555, .460); x.closePath(); x.fill();
  x.strokeStyle = o.prega || 'rgba(150,40,58,.30)'; x.lineWidth = .0028; x.lineCap = 'round'; for (const [a, b, c, d] of [[-.034, -.06, -.13, .90], [-.012, -.02, -.045, .92], [.012, .03, .05, .92], [.036, .09, .145, .90]]) { x.beginPath(); x.moveTo(a, .485); x.quadraticCurveTo(b, .66, c, d); x.stroke(); } }
// o = { borra, glow, c0, c1, some, soGlow, fita, rosa, risco, prega, semDetalhe }
// O contorno é pintado uma vez, à parte, e só depois borrado: borrar traço por traço é muito lento.
// Pinte sempre numa tela à parte: o fim apaga a barra da saia, e apagaria também o fundo.
export function pintaNavalha(x, w, h, o = {}) {
  const T = x.getTransform(), k = Math.hypot(T.a, T.b) || 1, fol = 120, folha = f => { const q = document.createElement('canvas'); q.width = Math.ceil((w + 2 * fol) * k); q.height = Math.ceil((h + 2 * fol) * k); const y = q.getContext('2d'); y.scale(k, k); y.translate(fol + w * NAV.eixo, fol); y.scale(h, h); f(y); return q; }, poe = q => x.drawImage(q, -fol, -fol, w + 2 * fol, h + 2 * fol);
  if (o.glow !== 0) { const q = folha(y => { y.fillStyle = o.glow || 'rgba(255,196,104,.85)'; y.globalCompositeOperation = 'source-over'; forma(y); }); x.filter = `blur(${(o.borra || 34) * k}px)`; poe(q); poe(q); if (o.oco) { x.filter = 'none'; x.globalCompositeOperation = 'destination-out'; poe(folha(y => { y.fillStyle = '#000'; forma(y); })); x.globalCompositeOperation = 'source-over'; } }
  if (!o.soGlow) { const q = folha(y => { const g = y.createLinearGradient(0, 0, 0, 1); g.addColorStop(0, o.c0 || '#2a1220'); g.addColorStop(1, o.c1 || '#43182b'); y.fillStyle = g; forma(y); if (!o.semDetalhe) detalhes(y, o); }); x.filter = `blur(${(o.nitido ?? 1.6) * k}px)`; poe(q); }
  x.filter = 'none'; x.globalCompositeOperation = 'destination-out'; const f = x.createLinearGradient(0, h * .80, 0, h); f.addColorStop(0, 'rgba(0,0,0,0)'); f.addColorStop(1, `rgba(0,0,0,${o.some ?? 1})`); x.fillStyle = f; x.fillRect(-fol, h * .80, w + 2 * fol, h * .2 + fol); x.globalCompositeOperation = 'source-over'; }
// ---------- a versão que se acende (cena 11): entra no lugar de fazVeludo() e veludoLuz() ----------
// w = largura do quadro. u = segundos desde o começo da cena 11. Tempos iguais aos do Veludo aprovado.
const su = u => { u = u < 0 ? 0 : u > 1 ? 1 : u; return u * u * u * (u * (6 * u - 15) + 10); }, cl = v => v < 0 ? 0 : v > 1 ? 1 : v;
export function fazNavalha() { const w = 520, h = 900, m = 110, um = o => { const q = document.createElement('canvas'); q.width = w + 2 * m; q.height = h + 2 * m; const x = q.getContext('2d'); x.translate(m, m); pintaNavalha(x, w, h, o); return q; };
  return { w: w + 2 * m, h: h + 2 * m, corpo: um({ glow: 0, c0: '#120a18', c1: '#1d0c1b', some: 1, fita: '#c81f2c', rosa: '#e23440', risco: '#5c0d18', prega: 'rgba(214,60,66,.42)' }), halo: um({ glow: 'rgb(255,30,22)', soGlow: 1, oco: 1, borra: 40, some: 1 }), borda: um({ glow: 'rgb(255,74,48)', soGlow: 1, oco: 1, borra: 9, some: 1 }) }; }
export function navalhaLuz(x2, N, u, o = {}) {
  const sai = 1 - su((u - 6.0) / .9), entra = su((u - 2.4) / 1.2) * sai; if (entra <= 0) return; const fogo = (su((u - 3.1) / 1.9) + .3 * Math.exp(-(((u - 5.05) / .28) ** 2))) * sai, bate = 1 + .05 * Math.sin(u * 3.3), cx = (o.x ?? 885) + 3 * Math.sin(u * .9), cy = o.y ?? 760, e = (o.e ?? .86) + .01 * Math.sin(u * 1.2), dw = N.w * e, dh = N.h * e, X = cx - dw / 2, Y = cy - dh / 2;
  x2.save(); x2.globalAlpha = cl(fogo * .85 * bate); x2.drawImage(N.halo, X, Y, dw, dh); x2.globalAlpha = cl(fogo * .85 * bate); x2.drawImage(N.borda, X, Y, dw, dh); x2.restore();
  x2.save(); x2.globalAlpha = cl(entra); x2.drawImage(N.corpo, X, Y, dw, dh); x2.restore(); }
