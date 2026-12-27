// Teste "A guia do João" (10 s, sem voz): boneco nosso, feito por código, com a guia do montador vestida de verdade.
// O tronco do boneco nasce do mesmo volume em que a guia cai (o manequim do montador), alisado: as contas encostam nele.
// Cada quadro é função só do tempo: o relógio do motor é trocado por um relógio de quadros.
import * as THREE from 'three';
import { FORMAS } from './formas.js';
import { Cena } from './cena.js';
import { carrega, usaFormas, decodifica } from './estado.js';
const W = 1080, H = 1920, SS = 1.5, FPS = 30, DUR = 10, BASE = '/assets/montador/', N = 900;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const su = u => { u = cl(u); return u * u * u * (u * (6 * u - 15) + 10); }, sai = u => 1 - (1 - cl(u)) ** 3;
const quica = u => { u = cl(u); const c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; };
// valor ao longo do tempo: [[t, v], ...]; passa de um ao outro com suavidade (ou com mola, se m)
const chave = (t, l, m) => { if (t <= l[0][0]) return l[0][1]; for (let i = 1; i < l.length; i++) if (t < l[i][0]) { const u = (t - l[i - 1][0]) / (l[i][0] - l[i - 1][0]); return lerp(l[i - 1][1], l[i][1], m ? quica(u) : su(u)); } return l[l.length - 1][1]; };
// as versões da guia do João (Produtos Ijexá, partes/guia-do-joao.md): 1 toda preta, 3 com vermelho, 4 cartola, 6 final com 120 cm
const G = { 1: '1.L100.M.F1v.Pc2c.S02_8_37~dx_18p5_1~02_8_13~dx_18p5_1~02_8_12~dx_18p5_1~02_8_13', 3: '1.L100.M.F1v.Pc2c.Sx3x2~02_8_7~01_8_3~02_8_7~dx_18p5_1~01_8_3~02_8_7~01_8_3~dx_18p5_1~02_8_7~01_8_3~02_8_2~dx_18p5_1~02_8_5~01_8_3~02_8_5', 4: '1.L100.M.F1v.Pc2o.Sx3x2~02_8_7~01_8_3~02_8_7~dx_18p5_1~01_8_3~02_8_7~01_8_3~dx_18p5_1~02_8_7~01_8_3~02_8_2~dx_18p5_1~02_8_5~01_8_3~02_8_5', 6: '1.L120.M.F5i.Pc2o.Sx4x2~02_8_7~01_8_3~02_8_5~dx_18p5_1~02_8_2~01_8_3~02_8_7~01_8_3~02_8_1~dx_18p5_1~02_8_6~01_8_3~02_8_7~dx_18p5_1~01_8_3~02_8_7~01_8_3~02_8_3' };
// roteiro do teste, em segundos
const CORTE = 3.0, TROCAS = [[4.0, 3, 'Mais vermelho'], [5.2, 4, 'Outro pingente'], [6.4, 6, 'Mais comprida'], [7.9, 0, 'Agora sim']];
const UMBIGO = -377; // linha do umbigo do João (cós da calça), em mm no espaço do corpo
const PELE = 0x8d5a3b, CAMISA = 0xfbf8f1, CALCA = 0xece5d6, COS = 0xcdbd9c, CABELO = 0x1b1411;
let c, ST = {}, cv, x2, cb, RELOGIO = 0, boneco, cabeca, rosto, rx, fios, bracos = [], pernas, quadroAt = -1, estado = 1, Lheld = 1000;
const manda = (u, b) => fetch(u, { method: 'POST', body: b });

// ---------- o boneco ----------
function fazTronco(sd) {
  const z0 = -35, ys = [], NA = 72; for (let y = 46; y >= -600; y -= 4) ys.push(y); const R = ys.map(y => { const l = []; for (let a = 0; a < NA; a++) { const an = a / NA * Math.PI * 2, sx = Math.sin(an), cz = Math.cos(an), max = Math.min(y > 0 ? 62 : 250, 196 / Math.max(.001, Math.abs(sx)), cz < 0 ? 119 / Math.max(.001, -cz) : 1e9); /* o volume do manequim acaba em x = 208 e z = -160: dali para fora o boneco fica reto */ let r = 14, ant = sd(0, y, z0); for (; r < max; r += 2) { const d = sd(sx * r, y, z0 + cz * r); if (d > 0) { r -= 2 * d / (d - ant || 1); break; } ant = d; } l.push(Math.min(r, max)); } return l; });
  // alisa (visual de boneco) sem nunca passar do volume em que a guia cai
  const B = R.map((l, i) => l.map((_, a) => { let s = 0, w = 0; for (let di = -14; di <= 14; di += 2) for (let da = -6; da <= 6; da++) { const k = Math.exp(-(di * di) / 90 - (da * da) / 14), q = R[cl(i + di, 0, R.length - 1)][(a + da + NA) % NA]; s += q * k; w += k; } return Math.min(s / w, R[i][a]) - 1.2; }));
  const fim = [-612, -624, -634, -641, -645].map((y, k) => ({ y, f: Math.cos((k + 1) / 5.4 * Math.PI / 2) })); const pos = [], cor = [], idx = [], cA = new THREE.Color(CAMISA), cC = new THREE.Color(CALCA), cO = new THREE.Color(COS), cP = new THREE.Color(PELE), t = new THREE.Color();
  const poe = (y, l, f = 1) => { for (let a = 0; a <= NA; a++) { const an = (a % NA) / NA * Math.PI * 2, r = l[a % NA] * f; pos.push(Math.sin(an) * r, y, z0 + Math.cos(an) * r); const gola = 4 - 16 * Math.max(0, Math.cos(an)), ss = (a, b, v) => { const u = cl((v - a) / (b - a)); return u * u * (3 - 2 * u); }; t.copy(cC).lerp(cO, ss(UMBIGO - 19, UMBIGO - 14, y)).lerp(cA, ss(UMBIGO - 5, UMBIGO, y)).lerp(cP, ss(gola - 5, gola + 5, y)).toArray(cor, cor.length); } };
  ys.forEach((y, i) => poe(y, B[i])); fim.forEach(q => poe(q.y, B[B.length - 1], q.f)); const nl = ys.length + fim.length; for (let i = 0; i < nl - 1; i++) for (let a = 0; a < NA; a++) { const p = i * (NA + 1) + a, q = p + NA + 1; idx.push(p, q, p + 1, p + 1, q, q + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(cor, 3)); g.setIndex(idx); g.computeVertexNormals(); return new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .64, metalness: 0, envMapIntensity: .75 }));
}
const mat = (cor, r = .6) => new THREE.MeshStandardMaterial({ color: cor, roughness: r, metalness: 0, envMapIntensity: .75 });
const bola = (r, m) => new THREE.Mesh(new THREE.SphereGeometry(r, 40, 28), m), cil = m => new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 28, 1, true), m);
const poeOsso = (o, a, b, ra, rb = ra) => { o.position.copy(a).add(b).multiplyScalar(.5); const d = b.clone().sub(a), l = d.length(); o.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); o.scale.set((ra + rb) / 2, l, (ra + rb) / 2); };
function fazBoneco(sd) {
  const g = new THREE.Group(), pele = mat(PELE, .58), camisa = mat(CAMISA, .66), calca = mat(CALCA, .7); g.add(fazTronco(sd));
  const pesc = cil(pele); poeOsso(pesc, V(0, 16, -35), V(0, 100, -30), 57.5); g.add(pesc);
  // cabeça: grande, lisa, sem encaixe; o rosto é um desenho que troca
  cabeca = new THREE.Group(); cabeca.position.set(0, 62, -32); const cr = bola(1, pele); cr.scale.set(150, 156, 146); cr.position.set(0, 152, 10); cabeca.add(cr);
  const cab = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 20, 0, Math.PI * 2, 0, 1.32), new THREE.MeshStandardMaterial({ color: CABELO, roughness: 1, metalness: 0, envMapIntensity: 0 })); cab.scale.set(157, 163, 153); cab.position.copy(cr.position); cab.rotation.x = -.42; cabeca.add(cab);
  for (const s of [-1, 1]) { const o = bola(1, pele); o.scale.set(16, 27, 22); o.position.set(s * 148, 140, 4); cabeca.add(o); }
  rosto = document.createElement('canvas'); rosto.width = rosto.height = 512; rx = rosto.getContext('2d'); const tex = new THREE.CanvasTexture(rosto); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const cara = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 40, Math.PI / 2 - .95, 1.9, Math.PI / 2 - .8, 1.6), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: .6, metalness: 0, envMapIntensity: .6, depthWrite: false })); cara.scale.set(150.7, 156.7, 146.7); cara.position.copy(cr.position); cara.userData.tex = tex; cabeca.add(cara); cabeca.userData.cara = cara; g.add(cabeca);
  // braços: ombro, manga curta, antebraço e mão em luva
  for (const s of [-1, 1]) { const o = { s, om: V(s * 180, -76, -46), ombro: bola(50, camisa), cima: cil(camisa), cot: bola(1, pele), baixo: cil(pele), mao: bola(1, pele), barra: bola(1, camisa) }; o.ombro.position.copy(o.om); g.add(o.ombro, o.cima, o.cot, o.baixo, o.mao, o.barra); bracos.push(o); }
  // pernas e pés (só aparecem no corpo inteiro)
  pernas = new THREE.Group(); for (const s of [-1, 1]) { const p = cil(calca); poeOsso(p, V(s * 78, -590, -38), V(s * 84, -1085, -38), 70, 58); const j = bola(64, calca); j.position.set(s * 78, -600, -38); const pe = bola(1, mat(0xf4efe4, .7)); pe.scale.set(66, 40, 112); pe.position.set(s * 86, -1108, 6); const bar = bola(1, calca); bar.scale.set(60, 26, 60); bar.position.set(s * 84, -1082, -38); pernas.add(p, j, pe, bar); } g.add(pernas);
  return g;
}
// braço de dois ossos até onde a mão precisa estar
function poeBraco(o, alvo) {
  const l1 = 236, l2 = 226, S = o.om, d = alvo.clone().sub(S), n = Math.min(d.length(), l1 + l2 - 2), dir = d.normalize(), a = (l1 * l1 - l2 * l2 + n * n) / (2 * n), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)), dica = V(o.s * .55, -.75, -.35), per = dica.addScaledVector(dir, -dica.dot(dir)).normalize(), cot = S.clone().addScaledVector(dir, a).addScaledVector(per, h), mao = S.clone().addScaledVector(dir, n);
  poeOsso(o.cima, S, cot, 46, 40); poeOsso(o.baixo, cot, mao, 35, 29); o.cot.position.copy(cot); o.cot.scale.setScalar(37.5); o.barra.position.copy(S).lerp(cot, .74); o.barra.scale.setScalar(44); o.mao.position.copy(mao); o.mao.scale.set(40, 45, 36); o.mao.quaternion.copy(o.baixo.quaternion);
}
// o rosto: olhos, sobrancelhas e boca num desenho. e = { olhar:[x,y], abre, sob:[esq,dir] (altura), inc:[esq,dir] (inclinação), boca (-1 a 1), oh (boca aberta) }
function desenhaRosto(e) {
  const x = rx; x.clearRect(0, 0, 512, 512); x.lineCap = 'round';
  for (const s of [-1, 1]) { const cx = 256 + s * 74, cy = 262; x.fillStyle = 'rgba(205,92,70,.20)'; x.beginPath(); x.ellipse(256 + s * 122, 330, 34, 22, 0, 0, 7); x.fill();
    x.fillStyle = '#fffaf2'; x.beginPath(); x.ellipse(cx, cy, 33, 42 * Math.max(.08, e.abre), 0, 0, 7); x.fill(); if (e.abre > .2) { x.save(); x.beginPath(); x.ellipse(cx, cy, 33, 42 * e.abre, 0, 0, 7); x.clip(); x.fillStyle = '#1d120c'; x.beginPath(); x.ellipse(cx + e.olhar[0] * 11, cy + e.olhar[1] * 15, 21, 25, 0, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(cx + e.olhar[0] * 11 + 8, cy + e.olhar[1] * 15 - 10, 6.5, 0, 7); x.fill(); x.restore(); } else { x.strokeStyle = '#1d120c'; x.lineWidth = 7; x.beginPath(); x.moveTo(cx - 30, cy + 2); x.quadraticCurveTo(cx, cy + 12, cx + 30, cy + 2); x.stroke(); }
    const k = s < 0 ? 0 : 1, by = 196 - e.sob[k] * 26, inc = e.inc[k] * s; x.strokeStyle = '#1b1411'; x.lineWidth = 13; x.beginPath(); x.moveTo(cx - 36, by + inc * 16); x.quadraticCurveTo(cx, by - 9, cx + 36, by - inc * 16); x.stroke(); }
  x.strokeStyle = '#5a2418'; x.lineWidth = 11; if (e.oh > .05) { x.fillStyle = '#4a1a14'; x.beginPath(); x.ellipse(256, 372, 17 + 6 * e.oh, 6 + 17 * e.oh, 0, 0, 7); x.fill(); } else { const l = 44 + 16 * Math.max(0, e.boca); x.beginPath(); x.moveTo(256 - l, 366 - e.boca * 9); x.quadraticCurveTo(256, 366 + e.boca * 46, 256 + l, 366 - e.boca * 9); x.stroke(); if (e.boca > .75) { x.fillStyle = '#fffaf2'; x.beginPath(); x.moveTo(256 - l + 9, 367 - e.boca * 6); x.quadraticCurveTo(256, 366 + e.boca * 40, 256 + l - 9, 367 - e.boca * 6); x.closePath(); x.fill(); x.stroke(); } }
  cabeca.userData.cara.userData.tex.needsUpdate = true;
}
const ROSTOS = { neutro: { olhar: [0, 0], abre: 1, sob: [0, 0], inc: [0, 0], boca: .12, oh: 0 }, curioso: { olhar: [0, .5], abre: 1, sob: [.7, .7], inc: [0, 0], boca: 0, oh: .35 }, confuso: { olhar: [.2, -.3], abre: 1, sob: [.9, -.1], inc: [.5, -.4], boca: -.35, oh: 0 }, pensando: { olhar: [0, 1], abre: .8, sob: [.2, .2], inc: [-.2, -.2], boca: -.05, oh: 0 }, feliz: { olhar: [0, 0], abre: 1, sob: [.6, .6], inc: [0, 0], boca: 1, oh: 0 }, piscando: { olhar: [0, 0], abre: 0, sob: [0, 0], inc: [0, 0], boca: .12, oh: 0 } };
const mistura = (a, b, u) => ({ olhar: [lerp(a.olhar[0], b.olhar[0], u), lerp(a.olhar[1], b.olhar[1], u)], abre: lerp(a.abre, b.abre, u), sob: [lerp(a.sob[0], b.sob[0], u), lerp(a.sob[1], b.sob[1], u)], inc: [lerp(a.inc[0], b.inc[0], u), lerp(a.inc[1], b.inc[1], u)], boca: lerp(a.boca, b.boca, u), oh: lerp(a.oh, b.oh, u) });
// rosto ao longo do tempo: [t, nome]; troca em 0,18 s
const FACES = [[0, 'neutro'], [.5, 'curioso'], [1.5, 'confuso'], [2.5, 'neutro'], [3.05, 'pensando'], [4.05, 'curioso'], [4.7, 'pensando'], [5.25, 'curioso'], [5.9, 'pensando'], [6.45, 'curioso'], [7.4, 'pensando'], [7.95, 'feliz']], PISCA = [1.15, 3.55, 6.0, 9.0];
function rostoEm(t) { let i = 0; while (i + 1 < FACES.length && FACES[i + 1][0] <= t) i++; let e = ROSTOS[FACES[i][1]]; if (i) e = mistura(ROSTOS[FACES[i - 1][1]], e, su((t - FACES[i][0]) / .18)); for (const p of PISCA) if (t >= p && t < p + .13) e = { ...e, abre: Math.abs((t - p) / .13 * 2 - 1) }; return e; }

// ---------- a guia segurada nas mãos: entre as mãos o fio fica quase reto, com a firma no meio; o resto cai em U ----------
const MAO_X = 92, ZH = 178;
function segurada(L, yh, bal) {
  const topo = 196, a = MAO_X, alvo = L - topo; let lo = 100, hi = 900; for (let i = 0; i < 30; i++) { const b = (lo + hi) / 2, P = Math.PI * (3 * (a + b) - Math.sqrt((3 * a + b) * (a + 3 * b))) / 2; if (P < alvo) lo = b; else hi = b; } const D = (lo + hi) / 2, pts = [];
  for (let i = 0; i < 40; i++) { const x = i / 40 * a; pts.push([x, yh - 20 * (1 - (x / a) ** 2)]); } for (let i = 0; i <= 400; i++) { const f = i / 400 * Math.PI; pts.push([a * Math.cos(f) + bal * Math.sin(f) ** 2, yh - D * Math.sin(f)]); } for (let i = 39; i >= 1; i--) { const x = -i / 40 * a; pts.push([x, yh - 20 * (1 - (x / a) ** 2)]); }
  const ac = [0]; for (let i = 1; i <= pts.length; i++) { const p = pts[i % pts.length], q = pts[i - 1]; ac.push(ac[i - 1] + Math.hypot(p[0] - q[0], p[1] - q[1])); } const tot = ac[pts.length], o = []; let j = 0; for (let i = 0; i < N; i++) { const s = i / N * tot; while (ac[j + 1] < s) j++; const u = (s - ac[j]) / (ac[j + 1] - ac[j] || 1), p = pts[j], q = pts[(j + 1) % pts.length]; o.push(V(lerp(p[0], q[0], u), lerp(p[1], q[1], u), ZH)); } return o;
}
// fios soltos ao lado da firma: a guia vai aberta, sem o nó final
function fazFios() {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0x17120f, roughness: .8 }), mv = new THREE.MeshStandardMaterial({ color: 0xb3161d, roughness: .8 });
  [[-26, 96, 10, 0], [14, 112, -6, 0], [40, 84, 4, 1], [-6, 124, 2, 0], [-44, 70, -8, 0]].forEach(([x, y, z, v], i) => { const cu = new THREE.CatmullRomCurve3([V(0, 0, 0), V(x * .12, y * .3, z * .3), V(x * .6, y * .72, z), V(x, y, z * 1.4 + (i % 2 ? 9 : -9))]); g.add(new THREE.Mesh(new THREE.TubeGeometry(cu, 24, 1.15, 6, false), v ? mv : m)); });
  const fita = new THREE.Mesh(new THREE.CylinderGeometry(3.6, 3.6, 13, 14), new THREE.MeshStandardMaterial({ color: 0xf3efe6, roughness: .7 })); fita.position.y = 8; g.add(fita); return g;
}

// ---------- tempo ----------
const seg = t => t < CORTE; // a guia está nas mãos
const alturaMaos = t => chave(t, [[0, -170], [.25, -170], [1.25, 12], [2.45, 12], [2.95, 150]]) + (t > 1.25 && t < 2.45 ? 5 * Math.sin((t - 1.25) * 3.1) : 0);
function pose(t) {
  desenhaRosto(rostoEm(t)); const olhaGuia = t < CORTE ? chave(t, [[0, .2], [1.2, .12], [1.9, .02], [2.45, .1], [2.95, 0]]) : chave(t, [[3.0, -.1], [3.5, .2], [7.5, .2], [7.95, -.02]]);
  cabeca.rotation.set(olhaGuia + (t > 7.95 ? -.05 * quica((t - 7.95) / .5) : 0), .06 * Math.sin(t * .9), t > 7.95 ? .09 * quica((t - 7.95) / .6) : t > 1.5 && t < 2.5 ? .07 * su((t - 1.5) / .3) * (1 - su((t - 2.3) / .2)) : 0);
  for (const o of bracos) { let a; if (seg(t)) a = V(o.s * (MAO_X + 4), alturaMaos(t) - 6, ZH - 14); else { const desce = sai((t - CORTE) / .7), abre = t > 8 ? quica((t - 8) / .55) : 0, rep = V(o.s * 232, -505, -22).lerp(V(o.s * 262, -430, 60), abre); a = V(o.s * 150, 150, 120).lerp(rep, desce); } poeBraco(o, a); }
}
function camera(t, o = {}) {
  const alt = o.alt ?? chave(t, [[0, 1190], [2.9, 1160], [3.0, 1150], [10, 1120]]), y = o.y ?? chave(t, [[0, -150], [3, -150], [10, -155]]), yaw = o.yaw ?? (t < CORTE ? lerp(-.17, -.07, t / CORTE) : lerp(.10, -.06, (t - CORTE) / (DUR - CORTE))), pit = o.pit ?? .03, d = alt / 2 / Math.tan(c.cam.fov * Math.PI / 360);
  c.cx.yaw = c.alvo.yaw = yaw; c.cx.pit = c.alvo.pit = pit; c.cam.position.set(Math.sin(yaw) * Math.cos(pit) * d, y + Math.sin(pit) * d, Math.cos(yaw) * Math.cos(pit) * d); c.cam.near = 60; c.cam.far = d + 2600; c.cam.updateProjectionMatrix(); c.cam.lookAt(0, y, 0); c.cam.updateMatrixWorld();
}
// avança o motor quadro a quadro até o quadro n (as trocas da guia acontecem no quadro certo)
async function ate(n) {
  for (let k = quadroAt + 1; k <= n; k++) { const t = k / FPS; RELOGIO = 5000 + k * 1000 / FPS;
    for (const [tt, v] of TROCAS) if (v && Math.round(tt * FPS) === k) { estado = v; c.monta(ST[v], { passo: 4 }); await new Promise(r => setTimeout(r, 0)); await new Promise(r => setTimeout(r, 0)); }
    c.sujo = true; c.tt = t; c.passo(1000 / FPS); quadroAt = k; }
}
function desenha(t, o = {}) {
  pose(t); camera(t, o); if (fios) { fios.visible = !!c.fp; if (c.fp) { fios.position.copy(c.fp); const h = seg(t); fios.rotation.set(h ? .12 : Math.PI - .25, 0, h ? .08 : 0); fios.position.y += h ? 4 : -4; fios.position.z += h ? 0 : -6; } }
  c.r.render(c.s, c.cam);
  const g = x2.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#f7eedd'); g.addColorStop(.62, '#f1e3c9'); g.addColorStop(1, '#e3cfaa'); x2.globalAlpha = 1; x2.fillStyle = g; x2.fillRect(0, 0, W, H); { const r = x2.createRadialGradient(W / 2, H * .46, 200, W / 2, H * .46, 1250); r.addColorStop(0, 'rgba(255,252,244,.55)'); r.addColorStop(1, 'rgba(255,252,244,0)'); x2.fillStyle = r; x2.fillRect(0, 0, W, H); }
  x2.save(); x2.imageSmoothingQuality = 'high'; x2.filter = 'drop-shadow(10px 22px 26px rgba(90,58,24,.22))'; x2.drawImage(cb, 0, 0, W, H); x2.restore();
  if (o.limpo) return;
  for (let i = 0; i < TROCAS.length; i++) { const [a, , txt] = TROCAS[i], z = i + 1 < TROCAS.length ? TROCAS[i + 1][0] : DUR; if (t >= a && t < z) { const u = cl((t - a) / .133), e = lerp(1.12, 1, sai(u)); x2.save(); x2.globalAlpha = cl(u * 2.5); x2.translate(W / 2, 1720); x2.scale(e, e); x2.font = '112px Titulo'; x2.textAlign = 'center'; x2.fillStyle = '#8E0B22'; x2.fillText(txt, 0, 0); x2.restore(); } }
  { const u = (t - (CORTE - .1)) / .1, w = t < CORTE ? cl(u) ** 2 : (1 - cl((t - CORTE) / .22)) ** 1.5; if (w > 0) { x2.globalAlpha = w; x2.fillStyle = '#fffaf0'; x2.fillRect(0, 0, W, H); x2.globalAlpha = 1; } }
  x2.font = '30px Texto'; x2.textAlign = 'center'; x2.fillStyle = 'rgba(107,74,31,.75)'; x2.fillText('teste de estilo · boneco e guia em 3D · sem voz', W / 2, 1868);
}
const png = async n => manda('/png?n=joao-' + n, await new Promise(r => cv.toBlob(r, 'image/png')));

(async () => {
  try {
    const q = new URLSearchParams(location.search); carrega(await fetch(BASE + 'catalogo.json').then(r => r.json())); usaFormas(FORMAS);
    for (const [n, f] of [['Titulo', 'DMSerifDisplay-Regular.ttf'], ['Texto', 'NunitoSans-800.ttf']]) { const w = new FontFace(n, `url(/fontes/${f})`); await w.load(); document.fonts.add(w); }
    for (const k in G) { const { st, avisos } = decodifica(G[k]); if (avisos.length) await manda('/log', 'erro: peças desconhecidas ' + avisos); ST[k] = st; }
    cv = document.createElement('canvas'); cv.width = W; cv.height = H; document.body.append(cv); x2 = cv.getContext('2d');
    cb = document.createElement('canvas'); const dv = document.createElement('div'); dv.style.cssText = `width:${W}px;height:${H}px;position:absolute;left:0;top:0;visibility:hidden`; dv.append(cb); document.body.append(dv);
    c = new Cena(cb, true, a => manda('/log', 'aviso ' + a)); c.leve = false; c.acorda = () => {}; c.quadro = () => {}; c.r.setPixelRatio(1); c.r.setSize(W * SS, H * SS, false); c.W = W; c.H = H; c.cam.aspect = W / H; cb.addEventListener('webglcontextlost', () => manda('/log', 'erro: contexto perdido'));
    // carrega o corpo e todas as peças das quatro versões antes de começar
    c.vista = 'corpo'; c.monta(ST[1], { seco: true }); await c.veste('m'); c.v = c.vAlvo = 1; for (const k of [6, 4, 3, 1]) { c.monta(ST[k], { seco: true }); for (let i = 0; i < 45; i++) { c.passo(16, true); await new Promise(r => setTimeout(r, 25)); } await manda('/log', `versao ${k}: L ${c.LA} queda ${c.fio.queda?.toFixed(0)} fundo do U ${(8 - c.fio.queda).toFixed(0)} umbigo ${UMBIGO} => ${(UMBIGO - (8 - c.fio.queda)).toFixed(0)} mm abaixo`); }
    // o boneco no lugar do manequim
    c.tronco.userData.corpo.visible = false; c.tronco.userData.chao.visible = false; boneco = fazBoneco(c.corpoAtual.sd); c.g.add(boneco); fios = fazFios(); c.g.add(fios); c.s.add(new THREE.HemisphereLight(0xfff6e8, 0xc9a680, .55));
    // o fio: comprimento do corpo acompanha a troca (o U desce aos poucos), e nas mãos segue o desenho "segurada"
    const mede = c.fio.mede.bind(c.fio); c.fio.mede = (L, v, r, w) => { mede(L, v, r, w, L); const t = c.tt ?? 0; if (seg(t)) { const h = segurada(L, alturaMaos(t), 9 * Math.sin(t * 2.3)); for (let i = 0; i < N; i++) c.fio.p[i].copy(h[i]); c.fio.n = null; } };
    c.camera = () => {}; c.calmo = false; performance.now = () => RELOGIO; RELOGIO = 5000; c.B.forEach(b => { b.nasce = -1e9; }); c.firmaNasce = -1e9; for (const k in c.pings) if (c.pings[k]) c.pings[k].nasce = -1e9; c.L = c.LA;
    if (q.get('x')) { // imagens paradas de conferência
      await ate(DUR * FPS - 1); const tf = DUR - .05; pernas.visible = true;
      desenha(tf, { alt: 1760, y: -400, yaw: -.22, limpo: 1 }); await png('corpo'); desenha(tf, { alt: 1760, y: -400, yaw: Math.PI - .5, limpo: 1 }); await png('costas');
      { desenha(tf, { alt: 560, y: -300, yaw: 0, pit: 0, limpo: 1 }); const pr = y => { const p = V(0, y, 80).project(c.cam); return (1 - p.y) / 2 * H; }, yu = pr(UMBIGO), yf = pr(8 - c.fio.queda), mm = UMBIGO - (8 - c.fio.queda); x2.setLineDash([18, 12]); x2.lineWidth = 4; for (const [y, cor, txt] of [[yu, '#1f6f43', 'linha do umbigo'], [yf, '#8E0B22', `fundo do U: ${(mm / 10).toFixed(1).replace('.', ',')} cm abaixo`]]) { x2.strokeStyle = cor; x2.beginPath(); x2.moveTo(60, y); x2.lineTo(W - 60, y); x2.stroke(); x2.font = '40px Texto'; x2.textAlign = 'left'; const lw = x2.measureText(txt).width; x2.fillStyle = 'rgba(255,252,244,.92)'; x2.beginPath(); x2.roundRect(56, y - 58, lw + 28, 50, 14); x2.fill(); x2.fillStyle = cor; x2.fillText(txt, 70, y - 20); } x2.setLineDash([]); await png('medida'); await manda('/log', `medida: fundo do U ${mm.toFixed(0)} mm abaixo da linha do umbigo (1 a 2 dedos = 20 a 40 mm)`); }
      for (const n of ['neutro', 'curioso', 'confuso', 'pensando', 'feliz']) { pose(tf); desenhaRosto(ROSTOS[n]); cabeca.rotation.set(0, 0, 0); camera(tf, { alt: 480, y: 215, yaw: -.12, pit: 0 }); c.r.render(c.s, c.cam); x2.fillStyle = '#f3e7d0'; x2.fillRect(0, 0, W, H); x2.drawImage(cb, 0, 0, W, H); await png('rosto-' + n); }
    } else if (q.get('q')) for (const t of q.get('q').split(',').map(Number)) { await ate(Math.round(t * FPS)); desenha(t); await png(t.toFixed(2)); }
    else { const n = DUR * FPS, ac = new OffscreenCanvas(W, H).getContext('2d', { willReadFrequently: true }); let fila = Promise.resolve(); for (let f = 0; f < n; f++) { await ate(f); desenha(f / FPS); ac.drawImage(cv, 0, 0); const dd = ac.getImageData(0, 0, W, H).data; await fila; fila = manda('/quadro', dd); } await fila; }
  } catch (e) { await manda('/log', 'ERRO ' + (e.stack || e)); }
  await manda('/fim', 'x');
})();
addEventListener('error', e => manda('/log', 'ERRO ' + e.message));
