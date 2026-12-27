// Por onde o fio passa: dobrado como na foto do produto, ou vestido. Sempre uma volta so.
import * as THREE from 'three';
import FOTO from './caminho.json';
const N = 900, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
// w = quanto a segunda perna se afasta da primeira, para o pingente da direita nao cair em cima dela. O ponto mais baixo da volta do pingente fica sempre no meio do fio (N / 2)
const PASSO = 20, mesas = new Map();
function mesa(w) {
  if (mesas.has(w)) return mesas.get(w); const c = new THREE.CatmullRomCurve3(FOTO.map(([x, y]) => { const t = Math.min(1, Math.max(0, (x - 519 + 155) / 93)); return V(x - 519 + w * (t * t * (3 - 2 * t) - .5), 558 - y, 0); }), true, 'centripetal'); c.arcLengthDivisions = 3000; const L = c.getLength(), q = c.getSpacedPoints(N).slice(0, N); let b = N / 2; for (let i = N / 2 - 40; i <= N / 2 + 40; i++) if (q[i].y < q[b].y) b = i;
  const xs = q.map(p => p.x), ys = q.map(p => p.y), cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2, mx = Math.max(...xs) - cx, my = Math.max(...ys) - cy; for (const p of q) { p.x -= cx; p.y -= cy; }
  const o = { L, mx, my, p: q.map((_, i) => q[(i + b - N / 2 + N) % N]) }; mesas.set(w, o); return o;
}
// na mesa, cada pendurado vira so o necessario para nao encostar em outro trecho do fio nem noutro pingente. itens: { k, s, alto, lg, r, pref, moeda }
export function arruma(L, itens, raio) {
  const tenta = w => {
    const m = mesa(w), k = L / m.L, P = m.p.map(p => [p.x * k, p.y * k]), postos = [], ang = new Map(); let folgaD = 1e9;
    for (const it of itens) {
      const u = ((it.s / L) % 1 + 1) % 1 * N, i0 = Math.floor(u) % N, a = P[i0], b = P[(i0 + 1) % N], x = a[0] + (b[0] - a[0]) * (u - Math.floor(u)), y = a[1] + (b[1] - a[1]) * (u - Math.floor(u)), fora = (it.alto + it.r + it.lg / 2 + 8) / L * N, hw = it.lg / 2; let bom = null, nota = -1e9;
      const pts = t => [[.15, .45], [.4, .95], [.65, 1], [.88, .8]].map(([f, g]) => { const d = it.r + 3 + it.alto * f; return [x + Math.sin(t) * d, y - Math.cos(t) * d, hw * g]; }), livre = t => { let d = 1e9; for (const [px, py, r] of pts(t)) { for (let i = 0; i < N; i += 2) { const e = Math.abs(i - i0); if (Math.min(e, N - e) < fora) continue; d = Math.min(d, Math.hypot(P[i][0] - px, P[i][1] - py) - r - raio); } for (const o of postos) if (!(it.moeda && o[3])) d = Math.min(d, Math.hypot(o[0] - px, o[1] - py) - r - o[2]); } return d; };
      const lim = it.k === 'd' ? [.3, .9] : it.k === 'e' ? [-.9, -.3] : [-1.25, 1.25]; for (let j = 0; j < 22; j++) { const t = it.pref + Math.ceil(j / 2) * (j % 2 ? .12 : -.12) * (it.pref > 0 ? -1 : 1); if (t < lim[0] - 1e-6 || t > lim[1] + 1e-6) continue; const v = livre(t); if (v > nota) { nota = v; bom = t; } if (v >= 4) { bom = t; nota = v; break; } }
      ang.set(it.k, bom ?? it.pref); if (it.k === 'd') folgaD = nota; for (const q of pts(bom ?? it.pref)) postos.push([...q, it.moeda]); it.folga = nota;
    } return { w, ang, folgaD, folga: Math.min(1e9, ...itens.map(i => i.folga)) };
  };
  if (!itens.some(i => i.k === 'd')) return tenta(0); const so = itens; itens = so.filter(i => !i.moeda); let m = null; for (let w = 0; w <= 360; w += PASSO) { const r = tenta(w); if (!m || r.folgaD > m.folgaD + 1) m = r; if (r.folgaD >= 6) break; } itens = so; return tenta(m.w);
}
// manequim: malha do corpo vestido e o volume dele, para a guia encostar de verdade em pescoco, ombros e busto
const CORPOS = {}; let CORPO = null;
export function carregaCorpo(g) {
  return CORPOS[g] ||= (async () => {
    const u = `/assets/montador/corpo-${g}`, [m, b] = await Promise.all([fetch(`${u}.json?v=9`).then(r => { if (!r.ok) throw 0; return r.json(); }), fetch(`${u}.bin?v=9`).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); })]);
    const pad = n => n + (4 - n % 4) % 4, a = pad(m.v * 6), c = a + pad(m.v * 3), d = c + pad(m.i * 2), [nx, ny, nz] = m.vol, V8 = new Int8Array(b, d, nx * ny * nz), h = m.h, [, oy, oz] = m.o;
    // distancia ate o corpo (mm); os dois lados sao iguais
    const sd = (x, y, z) => { let i = Math.abs(x) / h, j = (y - oy) / h, k = (z - oz) / h; i = Math.min(nx - 1.001, i); j = Math.min(ny - 1.001, Math.max(0, j)); k = Math.min(nz - 1.001, Math.max(0, k)); const a = i | 0, b = j | 0, c = k | 0, u = i - a, v = j - b, w = k - c, q = (a * ny + b) * nz + c, r = q + nz, s = q + ny * nz, t = s + nz; return .5 * ((1 - u) * ((1 - v) * (V8[q] * (1 - w) + V8[q + 1] * w) + v * (V8[r] * (1 - w) + V8[r + 1] * w)) + u * ((1 - v) * (V8[s] * (1 - w) + V8[s + 1] * w) + v * (V8[t] * (1 - w) + V8[t + 1] * w))); };
    const F = new Float32Array(nx * ny); for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { let k = nz - 1; const q = (i * ny + j) * nz; while (k > 0 && V8[q + k] > 0) k--; F[i * ny + j] = k > 0 && k < nz - 1 ? oz + h * (k + V8[q + k] / (V8[q + k] - V8[q + k + 1] || 1)) : -60; }
    const fr = (x, y) => { const i = Math.min(nx - 1.001, Math.abs(x) / h), j = Math.min(ny - 1.001, Math.max(0, (y - oy) / h)), a = i | 0, b = j | 0, u = i - a, v = j - b, q = a * ny + b; return (F[q] * (1 - v) + F[q + 1] * v) * (1 - u) + (F[q + ny] * (1 - v) + F[q + ny + 1] * v) * u; };
    return { g, m, sd, fr, pos: new Int16Array(b, 0, m.v * 3), tom: new Uint8Array(b, a, m.v * 3), idx: new Uint16Array(b, c, m.i), guarda: new Map() };
  })().catch(e => { delete CORPOS[g]; throw e; });
}
export const usaCorpo = c => { CORPO = c; };
export const frente = (x, y) => CORPO ? CORPO.fr(x, y) : 0;
export function corpoGeo(c) {
  const g = new THREE.BufferGeometry(), p = new Float32Array(c.pos.length); for (let i = 0; i < p.length; i++) p[i] = c.pos[i] / 10;
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aTom', new THREE.BufferAttribute(c.tom, 3, true)); g.setIndex(new THREE.BufferAttribute(c.idx, 1)); g.computeVertexNormals(); return g;
}
// o fio cai pelo proprio peso: meia volta, da nuca ao ponto mais baixo, e o outro lado e o espelho
function cai(C, L, r) {
  const M = 72, l = L / 2 / M, P = new Float64Array((M + 1) * 3), Q = new Float64Array(P.length), { sd } = C, R = r + .6;
  { // comeco perto do fim: em volta do pescoco e reto pela frente
    const nu = 62, lad = L < 520 ? 84 : 80, cam = [[0, 34, -nu - 34 - r], [44, 34, -nu + 4 - r], [lad - 4, 26, -14], [lad, 8, 26]]; let y = 8; const qd = Math.max(30, L / 2 - 210); for (const t of [.25, .5, .75, .9]) { const yy = 8 - qd * t; cam.push([lad * Math.pow(1 - t * t * t, .5), yy, C.fr(lad * .8, yy) + r + 16]); } cam.push([0, 8 - qd, C.fr(0, 8 - qd) + r + 16]);
    const cv = new THREE.CatmullRomCurve3(cam.map(c => V(...c)), false, 'centripetal'), q = cv.getSpacedPoints(M); q.forEach((v, i) => { P[i * 3] = v.x; P[i * 3 + 1] = v.y; P[i * 3 + 2] = v.z; }); Q.set(P);
  }
  const VI = 4, rv = 22 + r * 1.3, corda = 2 * rv * Math.sin(Math.min(1.4, VI * l / rv)), liga = (i, j, d, k, so) => { // espelha quem passa da ponta
    let a = i, sa = 1, b = j, sb = 1; if (a < 0) { a = -a; sa = -1; } if (b > M) { b = 2 * M - b; sb = -1; } a *= 3; b *= 3; const x = P[b] * sb - P[a] * sa, y = P[b + 1] - P[a + 1], z = P[b + 2] - P[a + 2], n = Math.sqrt(x * x + y * y + z * z) || 1e-6; if (so && n >= d) return; const f = (n - d) / n * .5 * k; P[a] += x * f * sa; P[a + 1] += y * f; P[a + 2] += z * f; P[b] -= x * f * sb; P[b + 1] -= y * f; P[b + 2] -= z * f; };
  const T = 700; for (let t = 0; t < T; t++) {
    const am = t < T * .4 ? .985 : .94, G = t < T * .35 ? .09 : .09 * Math.pow(.02, (t / T - .35) / .65);
    for (let i = 0; i <= M; i++) { const a = i * 3; for (let k = 0; k < 3; k++) { const v = (P[a + k] - Q[a + k]) * am; Q[a + k] = P[a + k]; P[a + k] += v; } P[a + 1] -= G; }
    for (let it = 0; it < 16; it++) { if (it & 1) for (let i = M - 1; i >= 0; i--) liga(i, i + 1, l, 1); else for (let i = 0; i < M; i++) liga(i, i + 1, l, 1); if (it % 4 === 0) for (let i = -VI + 1; i < M; i++) liga(i, i + VI * 2 > M * 2 ? M : i + VI * 2 <= 0 ? 0 : i + VI * 2, corda, .35, true); P[0] = 0; P[M * 3] = 0; }
    for (let i = 0; i <= M; i++) { const a = i * 3, d = sd(P[a], P[a + 1], P[a + 2]); if (d < R) { const x = P[a], y = P[a + 1], z = P[a + 2], e = 3; let gx = sd(x + e, y, z) - sd(x - e, y, z), gy = sd(x, y + e, z) - sd(x, y - e, z), gz = sd(x, y, z + e) - sd(x, y, z - e); const n = Math.sqrt(gx * gx + gy * gy + gz * gz) || 1, f = Math.min(9, R - d) / n; P[a] += gx * f; P[a + 1] += gy * f; P[a + 2] += gz * f; /* o pano segura um pouco */ for (let k = 0; k < 3; k++) Q[a + k] += (P[a + k] - Q[a + k]) * .16; } }
    P[0] = 0; P[M * 3] = 0;
  }
  const meio = [], v = i => V(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); for (let i = 0; i <= M; i++) meio.push(v(i)); const volta = meio.slice(1, -1).reverse().map(p => V(-p.x, p.y, p.z)); return { c: new THREE.CatmullRomCurve3([...meio, ...volta], true, 'centripetal'), queda: -P[M * 3 + 1] };
}
export function corpo(L, r) { const C = CORPO, k = Math.round(L / 5) + '/' + Math.round(r * 2); if (C.guarda.has(k)) return C.guarda.get(k); const { c, queda } = cai(C, Math.round(L / 5) * 5, r); c.arcLengthDivisions = 1200; const o = { p: c.getSpacedPoints(N).slice(0, N), queda }; if (C.guarda.size > 40) C.guarda.clear(); C.guarda.set(k, o); return o; }
export class Fio {
  constructor() { this.p = Array.from({ length: N }, () => V()); this.L = 1200; this.v = 0; this.n = null; }
  // v = 0 na mesa, 1 no corpo
  mede(L, v, r, w = 0, LA = L) { this.L = L; if (!CORPO) v = 0; this.v = v; const w0 = Math.floor(w / PASSO + 1e-6) * PASSO, tw = (w - w0) / PASSO, A = mesa(w0), B = tw > .001 ? mesa(w0 + PASSO) : A, k = L / A.L, kb = L / B.L, c = v > 0 ? corpo(LA, r) : null; for (let i = 0; i < N; i++) { const q = this.p[i].copy(A.p[i]).multiplyScalar(k); if (B !== A) { q.x += (B.p[i].x * kb - q.x) * tw; q.y += (B.p[i].y * kb - q.y) * tw; } if (c) q.lerp(c.p[i], v); } this.queda = c?.queda; this.n = null; }
  // direcao "para fora" ao longo do fio, sem torcer: serve para dividir a guia em varios fios. Parte do meio e vai para os dois lados
  normais() { const n = this.n = Array.from({ length: N }, () => V()), m = N / 2, t = V(), em = i => (i % N + N) % N, tg = i => t.subVectors(this.p[em(i + 2)], this.p[em(i - 2)]).normalize(); n[m].set(0, 0, 1); n[m].addScaledVector(tg(m), -n[m].dot(tg(m))).normalize(); for (const d of [1, -1]) for (let i = 1; i <= m - (d < 0 ? 0 : 1); i++) { const k = em(m + d * i), a = em(m + d * (i - 1)); n[k].copy(n[a]); tg(k); n[k].addScaledVector(t, -n[k].dot(t)).normalize(); } return n; }
  nor(s, o) { const l = this.n || this.normais(), u = ((s / this.L) % 1 + 1) % 1 * N, i = Math.floor(u); return o.lerpVectors(l[i], l[(i + 1) % N], u - i).normalize(); }
  em(s, o) { const u = ((s / this.L) % 1 + 1) % 1 * N, i = Math.floor(u); return o.lerpVectors(this.p[i], this.p[(i + 1) % N], u - i); }
  tan(s, o) { const u = ((s / this.L) % 1 + 1) % 1 * N, i = Math.floor(u); return o.subVectors(this.p[(i + 3) % N], this.p[(i - 2 + N) % N]).normalize(); }
}
export const meia = (L, w = 0) => { const m = mesa(Math.round(w / PASSO) * PASSO), k = L / m.L; return { x: m.mx * k, y: m.my * k }; }; // metade da largura e da altura da guia na mesa, em mm
