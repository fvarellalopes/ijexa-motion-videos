// Filme "Personalize a sua guia": cada quadro é função só do tempo. As peças vêm do montador 3D do site; o fio segue a foto da loja.
import * as THREE from 'three';
import { FORMAS, material, estudio, giro, ESC_U } from './formas.js';
import { Cena, relevo, matPing, rgb } from './cena.js';
import { carrega, porId, espessura, usaFormas, vazio, seqDe, CATALOGO, hFirma, fixo } from './estado.js';
import { FEIXE } from './feixe.js';
import FOTO5 from './foto5.json';
import MARCAS from './marcas5.json';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const su = u => { u = cl(u); return u * u * u * (u * (6 * u - 15) + 10); }, sai = u => 1 - (1 - cl(u)) ** 3, ent = u => cl(u) ** 2.2, passa = (t, a, d) => cl((t - a) / d);
const quica = u => { u = cl(u); const c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; };
const acaso = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const W = 1080, H = 1920, Y = V(0, 1, 0), CREME = '#fffdf8', TINTA = '#3a2210', VERM = '#ad1520', BASE = '/assets/montador/';

// ---------- a guia: 201 lugares no fio; cada lugar passa por quatro estados ----------
const O = 'cri-dourado', T_ = 'cri-vermelho-tr', P_ = 'cri-preto', R_ = 'cri-vermelho', MED = 'con-medalha-exu', BOL = 'con-metal-dourada';
const meiaD = () => { const l = []; for (let i = 0; i < 6; i++) l.push(O, P_, P_, P_, T_, P_, P_, P_); l.push(O, MED); for (let i = 0; i < 5; i++) l.push(O, P_, P_, P_, T_, P_, P_, P_); l.push(O, BOL, O, P_, P_, P_, P_, O); return l; };
const LUG = []; { const m = meiaD(), D = [...m, BOL, ...m.slice().reverse()]; for (const d of D) if (d === MED) { LUG.push({ c: P_, d: null, med: 1 }, { c: T_, d: MED, med: 1 }, { c: P_, d: null, med: 1 }); } else if (d === BOL) LUG.push({ c: T_, d: BOL, bol: 1 }); else LUG.push({ c: d, d }); }
const NL = LUG.length, MEIO = (NL - 1) / 2, grupo = (i, n) => Math.abs(Math.floor((i - MEIO + (n - 1) / 2) / n)); LUG.forEach((x, i) => { x.v = grupo(i, 7) % 2 === 0 || i < 8; if (i === 8) x.v = false; });
const HERO = 4; // a conta que troca na abertura
const verm = id => (x, i) => x.v ? id : P_, SEQ1 = (x, i) => grupo(i, 3) % 2 ? P_ : R_, SEQ2 = (x, i) => Math.abs(i - MEIO) % 6 === 0 ? R_ : Math.abs(i - MEIO) % 6 === 3 ? O : P_, SEQF = x => x.c;
const MEDS = LUG.map((x, i) => x.d === MED ? i : -1).filter(i => i >= 0), BOLS = LUG.map((x, i) => x.bol ? i : -1).filter(i => i >= 0);

// ---------- caminho do fio ----------
const NP = FOTO5.p.length, HF = 20.8; let Lf = 0;
const pxmm = () => Lf / FOTO5.L, cx0 = 516, cy0 = 640;
function em(s, o, t = V()) { const m = FOTO5.meio, f = ((s / LA) % 1 + 1) % 1, u = f < .5 ? f * 2 * m : m + (f - .5) * 2 * (NP - m), at = u => { const i = Math.floor(u) % NP, a = FOTO5.p[(i + NP) % NP], b = FOTO5.p[(i + 1 + NP) % NP], k = u - Math.floor(u); return [(a[0] + (b[0] - a[0]) * k - cx0) * K, -(a[1] + (b[1] - a[1]) * k - cy0) * K]; }; const p = at(u), a = at(u + 3 + NP), b = at(u - 2 + NP); o.set(p[0], p[1], 0); t.set(a[0] - b[0], a[1] - b[1], 0).normalize(); return t; }
let LA = 1, K = 1;

// ---------- cena ----------
let rimA, rimB, r, s, cam, luz, g, malhas = new Map(), fotos = {}, linha, ping = {}, gl, cv, x2, IMG = {}, C, TT, VER, bra;
const SS = 2, WT = 230, DT = 150, ESC = { 'pin-tridente-setas': .87, 'pin-cadeado': .84, 'pin-exu-figura': .95, 'pin-medalhao-tridentes': .92 };
function malha(forma, acab) { const k = forma + '/' + acab; let m = malhas.get(k); if (!m) { const geo = FORMAS[forma].geo(); geo.setAttribute('aColor', new THREE.InstancedBufferAttribute(new Float32Array(1200 * 3), 3)); m = new THREE.InstancedMesh(geo, material(acab, forma, false), 1200); m.frustumCulled = false; m.count = 0; g.add(m); malhas.set(k, m); } return m; }
async function molde(id) { const P = porId.get(id), [d, tex] = await Promise.all([fetch(`${BASE}pin/${id}.json`).then(r => r.json()), new THREE.TextureLoader().loadAsync(`${BASE}pin/${id}.webp`)]); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 16; return { P, d, tex }; }
async function pecaFoto(id) { const { P, d, tex } = await molde(id), ge = d.giro ? giro(d.giro, P.prop) : relevo({ ...d, a: [d.t[0] / 2, d.t[1] / 2] }, P); if (!d.giro) ge.scale(1 / P.mm, 1 / P.mm, 1 / P.mm); const m = new THREE.InstancedMesh(ge, matPing(tex, P), 40); m.frustumCulled = false; m.count = 0; m.foto = 1; g.add(m); malhas.set(id, m); }
const OURO = { color: 0xe2ad4a, metalness: 1, roughness: .25 };
async function pingente(id) { const { P, d, tex } = await molde(id), G = new THREE.Group(), c = new THREE.MeshStandardMaterial(P.metal === 'prateado' ? { ...OURO, color: 0xc4cedd } : OURO), ge = relevo(d, P), mt = Object.assign(matPing(tex, P), { emissiveIntensity: .19, metalness: .72, roughness: .30, envMapIntensity: 1.25 }), corpo = new THREE.Mesh(ge, mt), alca = new THREE.Mesh(new THREE.TorusGeometry(4.6, 1.15, 16, 48), c), elo = new THREE.Mesh(new THREE.TorusGeometry(2.5, .55, 12, 36), c); alca.rotation.order = 'ZYX'; alca.scale.z = 1.4; G.add(alca, elo, corpo); corpo.rotation.z = ge.userData.prumo; G.userData = { alca, elo, corpo, alto: ge.userData.alto, prumo: ge.userData.prumo }; G.visible = false; g.add(G); ping[id] = G; }

const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), S = V(), a_ = V(), b_ = V(), e_ = V(), p_ = V(), c_ = V(), d_ = V();
const claro = new Map(); const corDe = id => { if (!claro.has(id)) { const c = rgb(porId.get(id)).clone(); if (id === O) c.setRGB(226 / 255, 148 / 255, 44 / 255, THREE.SRGBColorSpace); if (id === P_ || id === 'fir-preta') c.setRGB(.0034, .0036, .0052); claro.set(id, c); } return claro.get(id); };
function bota(id, mm, pos, q, esc = 1) { const p = porId.get(id), ft = p.forma === 'foto' || p.forma === 'giro', m = ft ? malhas.get(id) : malha(p.forma, p.acab); if (esc <= .005) return; const j = m.count++; m.setMatrixAt(j, M4.compose(pos, q, S.setScalar(mm * esc))); if (!ft) corDe(id).toArray(m.geometry.attributes.aColor.array, j * 3); }
const deFrente = (tan, o, inv) => { a_.copy(tan); if (inv) a_.negate(); e_.set(0, 0, 1); b_.crossVectors(a_, e_).normalize(); e_.crossVectors(b_, a_); M4.makeBasis(b_, a_, e_); return o.setFromRotationMatrix(M4); };
const mmDe = id => { const P = porId.get(id); return P.forma === 'foto' || P.forma === 'giro' ? P.mm : 8; }, larg = id => id ? espessura(id, mmDe(id)) : 0;

// estado da guia em t: p = { hero, cor, seq, med, fir, pc, pe, pd, fios, foto }
// lista de trocas: cada peça chega no seu tempo e a anterior sai
const EN = .30, SA = .32, en = x => x[2] || EN, vez = (L, t) => { let k = -1; for (let j = 0; j < L.length; j++) if (t >= L[j][0] - en(L[j])) k = j; return k; };
const naTroca = (L, t) => L.map((x, k) => ({ id: x[1], q: x[0], entra: passa(t, x[0] - en(x), en(x)), sai: k + 1 < L.length ? passa(t, L[k + 1][0] - en(L[k + 1]), L[k + 1][2] ? .18 : SA) : 0 })).filter(x => x.entra > 0 && x.sai < 1);
const medida = (L, t, f) => { let w = f(L[0][1]); for (let k = 1; k < L.length; k++) w = lerp(w, f(L[k][1]), su((t - L[k][0] + en(L[k])) / (en(L[k]) + .06))); return w; };
const batida = (L, t) => { const k = vez(L, t); return k < 0 ? 0 : passa(t, L[k][0], .8); };
function guia(t, p) {
  for (const m of malhas.values()) m.count = 0;
  const L = [], fios = p.fios || 0, HFt = medida(p.tf, t, hFirma), e0 = p.te.length ? en(p.te[0]) / EN : 1, abre = p.te.length ? passa(t, p.te[0][0] - e0 * (EN + .35), .45 * e0) : 0, lm = p.te.length ? medida(p.te, t, larg) : 0; let soma = HFt;
  LUG.forEach((x, i) => { const c = larg(x.c); let w = c; if (x.med) w = x.d ? lerp(c, lm, su(abre)) : lerp(c, 0, su(abre)); else if (x.bol) w = lerp(c, larg(BOL), su(abre)); L.push(w); soma += w; });
  LA = soma; K = LFIM / FOTO5.L; // o desenho do fio fica parado; a folga some no conjunto
  let q = HFt / 2; const s0 = L.map(w => { const c = q + w / 2; q += w; return c; });
  // encaixe na foto: puxa cada conta para o lugar que ela tem na peça da loja
  const kf = p.foto || 0; if (kf > 0) s0.forEach((s, i) => { s0[i] = lerp(s, WARP(s / soma) * soma, kf); });
  const pancada = (i0, k, amp = 1) => { if (k <= 0 || k >= 1) return () => 0; const o = Math.sin(k * 16) * Math.exp(-k * 5) * amp; return i => { const d = i - i0; return d ? Math.sign(d) * o * Math.exp(-Math.abs(d) / 4) : 0; }; };
  const ph = pancada(HERO, p.heroBate, 1.3), pm = pancada(MEDS[0], batida(p.te, t), 1.3), pf = pancada(-1, p.tf.length > 1 && vez(p.tf, t) > 0 ? batida(p.tf, t) : 0, 1.1);
  const tan = V();
  for (let i = 0; i < NL; i++) {
    const x = LUG[i], u = i / (NL - 1); let id = x.v ? R_ : P_, hop = 0, gira = i * .8, ds = 0, lado = 0, e = 1, mexeu = false; if (i === HERO && p.hero > 0) id = O; const ch = p.cheg ? p.cheg(i) : 1; if (ch <= 0) continue;
    for (let k = 0; k < p.ondas.length; k++) { const W_ = p.ondas[k], dl = W_.mix ? .24 : .30, w = cl((passa(t, W_.t, W_.d) * (1 + dl) - u) / dl); if (w <= 0) continue; mexeu = true; const vai = W_.f(x, i); if (w >= 1) { id = vai; continue; } const h = Math.sin(Math.PI * w);
      if (W_.mix) { hop = h * (13 + 12 * acaso(i, 1 + k)); lado = h * (acaso(i, 2 + k) - .5) * 24; ds = h * (acaso(i, 3 + k) - .5) * 38; gira += su(w) * Math.PI * (2 + 2 * Math.floor(acaso(i, 4) * 2)); e = 1 - .12 * h; if (w > .5) id = vai; }
      else if (vai !== id) { hop = h * 10; gira += su(w) * Math.PI * 2; e = 1 - .24 * h; if (w > .5) id = vai; } }
    let s = s0[i] + ds + ph(i) + pm(i) + pf(i) - (i > NL / 2 ? pf(i - NL) * 0 : 0); em(s, p_, tan); a_.copy(tan);
    b_.set(-tan.y, tan.x, 0); p_.addScaledVector(b_, lado); p_.z += hop;
    if (ch < 1) { const q = 1 - sai(ch); p_.addScaledVector(b_, (i % 2 ? 46 : -46) * q); p_.z += 70 * q; p_.y += 30 * q; e *= .4 + .6 * ch; gira += q * 5; }
    if (p.boom > 0) { const B = p.boom, a = acaso(i, 9) * 6.283, rr = 26 + 44 * acaso(i, 8); p_.x += Math.cos(a) * rr * B + p_.x * .18 * B; p_.y += Math.sin(a) * rr * B + p_.y * .18 * B; p_.z += (20 + 70 * acaso(i, 7)) * B; gira += B * 6 * (acaso(i, 6) - .3); }
    if (i === HERO && p.hero >= 0 && p.hero < 1 && !mexeu) { // a vermelha salta, a dourada chega
      const o = p.hero0, n = p.hero; Q.setFromUnitVectors(Y, tan); Q2.setFromAxisAngle(Y, gira); Q.multiply(Q2);
      if (o < 1) { c_.copy(p_); const k = ent(o); c_.x += 34 * o + 10 * k; c_.y += 18 * Math.sin(o * 2.2) - 46 * k; c_.z += 46 * sai(o); Q2.setFromAxisAngle(d_.set(.4, .7, .3).normalize(), o * 7); d_.copy(c_); bota(R_, 8, d_, Q.clone().premultiply(Q2)); }
      if (n > 0) { const k = 1 - sai(n); c_.copy(p_); c_.x += 60 * k; c_.y += 26 * k; c_.z += 70 * k; Q.setFromUnitVectors(Y, tan); Q2.setFromAxisAngle(d_.set(.2, .9, .4).normalize(), k * 6); bota(O, 8, c_, Q.premultiply(Q2)); }
      continue;
    }
    if (x.med && abre > 0) { // as contas do meio saem; as peças entram uma depois da outra
      if (abre < 1) { const so = abre, k = sai(so); c_.copy(p_); c_.addScaledVector(b_.set(-tan.y, tan.x, 0), (acaso(i, 5) - .5) * 60 * k + 14 * k); c_.y -= 40 * so * so; c_.z += 60 * k; Q.setFromAxisAngle(d_.set(acaso(i, 6), .6, acaso(i, 7)).normalize(), so * 6 + i); bota(id, 8, c_, Q, 1 - ent(so)); }
      if (x.d) for (const z of naTroca(p.te, t)) { const k = 1 - sai(z.entra), o = z.sai, P = porId.get(z.id); if (P.forma === 'foto' || P.forma === 'giro') deFrente(tan, Q, tan.y < 0); else Q.setFromUnitVectors(Y, tan); Q2.setFromAxisAngle(d_.copy(tan), k * Math.PI * 1.6 + o * 2.2); Q.premultiply(Q2); c_.copy(p_); c_.z += 70 * k + 55 * sai(o); b_.set(-tan.y, tan.x, 0); c_.addScaledVector(b_, 30 * k - 46 * ent(o)); c_.y -= 40 * o * o; bota(z.id, mmDe(z.id), c_, Q, 1 - ent(o)); }
      continue;
    }
    if (x.bol && abre > .5) id = BOL; const mm = mmDe(id);
    if (p.nf && p.nf.u > 0 && id !== BOL) { // n0 fios viram n1: cada fio novo se solta de um que já estava
      const { n0, n1, u: uu } = p.nf, w = Math.PI * 2 / (mm * 12), lug = (n, k) => [n < 2 ? 0 : mm * FEIXE[n][0], (k % n) / n * Math.PI * 2, n < 2 ? 0 : (((k % n) * .382) % 1 - .5) * L[i]]; b_.set(-tan.y, tan.x, 0);
      for (let k = 0; k < n1; k++) { const A0 = lug(n0, k), A1 = lug(n1, k); if (n0 < 2) A0[1] = A1[1]; let da = A1[1] - A0[1]; if (da > Math.PI) da -= Math.PI * 2; if (da < -Math.PI) da += Math.PI * 2; const R = lerp(A0[0], A1[0], uu), a = A0[1] + da * uu + s * w; c_.copy(p_).addScaledVector(b_, Math.cos(a) * R); c_.z += Math.sin(a) * R; c_.addScaledVector(tan, lerp(A0[2], A1[2], uu)); d_.copy(tan).addScaledVector(b_, -Math.sin(a) * R * w); d_.z += Math.cos(a) * R * w; d_.normalize(); Q.setFromUnitVectors(Y, d_); Q2.setFromAxisAngle(Y, gira + k); bota(id, mm, c_, Q.multiply(Q2)); }
      continue; }
    Q.setFromUnitVectors(Y, tan); Q2.setFromAxisAngle(Y, gira); bota(id, mm, p_, Q.multiply(Q2), e);
  }
  // firma
  em(0, p_, tan); for (const z of naTroca(p.tf, t)) { const k = z.q < -50 ? 0 : 1 - sai(z.entra), o = z.sai, P = porId.get(z.id), ft = P.forma === 'giro' || P.forma === 'foto'; c_.copy(p_); c_.y -= 48 * k + 34 * sai(o) + 50 * ent(o); c_.x += 28 * k - 8 * o; c_.z += 56 * k + 46 * sai(o); if (ft) deFrente(tan, Q, 1); else Q.setFromUnitVectors(Y, tan); Q2.setFromAxisAngle(d_.copy(tan), k * Math.PI * 1.7); Q.premultiply(Q2); Q2.setFromAxisAngle(d_.set(0, 0, 1), -k * 1.0 + o * 1.5); Q.premultiply(Q2); const es = 1 - ent(o) * .999; if (z.id === 'fir-preta-buzio') { bota('fir-preta', 11.4, c_, Q, es); d_.set(0, 0, 3.2 * es).applyQuaternion(Q); c_.add(d_); } bota(z.id, ft ? fixo(P) || 11.2 : 10.8, c_, Q, es); }
  for (const m of malhas.values()) { m.visible = m.count > 0; m.instanceMatrix.needsUpdate = true; if (!m.foto) m.geometry.attributes.aColor.needsUpdate = true; }
  // pingentes
  linha.visible = !(p.nf && p.nf.u > .5);
  for (const G of Object.values(ping)) G.visible = false;
  const pende = (id, i, chega, sair, lado, repouso, tl, raio = 4.3) => {
    if (chega <= 0 || sair >= 1) return; const G = ping[id], u = G.userData; G.visible = true; em(s0[i], p_, tan); const k = 1 - sai(chega), rg = lerp(raio, 8.6, fios), bal = Math.exp(-Math.max(0, t - tl) * 2.1) * Math.sin((t - tl) * 8.5) * (t > tl && tl > -50 ? .36 : 0) + .012 * Math.sin(t * 1.7 + i);
    G.position.copy(p_); G.position.x += (lado * 70 + 20) * k; G.position.y -= 70 * k; G.position.z += 90 * k + (lado ? 2.5 : 0); G.rotation.set(k * .5, lado * 1.3 * k + k * 1.6, repouso + bal - k * .5);
    if (sair > 0) { G.position.y -= 190 * ent(sair) - 5 * Math.sin(Math.min(1, sair * 4) * Math.PI); G.position.z += 40 * sai(sair); G.rotation.z += sair * 1.3; G.rotation.y += sair * 1.2; }
    const a = Math.atan2(tan.y, tan.x) - G.rotation.z; u.alca.rotation.set(0, Math.PI / 2, a); u.alca.scale.set(rg / 4.6, rg / 4.6, 1.4); u.elo.position.y = -rg - 2.2; u.elo.rotation.y = Math.PI / 2.4; u.corpo.position.y = -rg - 3.4; u.corpo.scale.setScalar(ESC[id] || .92);
  };
  p.tp.forEach(([q, id, v], k) => pende(id, MEIO, q < -50 ? 1 : passa(t, q - (v || .36), v || .36), k + 1 < p.tp.length ? passa(t, p.tp[k + 1][0] - (p.tp[k + 1][2] ? .17 : .40), p.tp[k + 1][2] ? .20 : .42) : 0, 0, 0, q));
  pende('pin-exu-figura', BOLS[0], passa(t, p.td - .4, .4), 0, 1, .10, p.td); pende('pin-cadeado', BOLS[2], passa(t, p.tcad - .4, .4), 0, -1, -.10, p.tcad);
}
let LFIM = 1, WARP = f => f;
function fazWarp() { // posição de cada dourada e vermelha: no modelo e na foto
  let q = HF / 2; const m = { O: [], V: [] }; const D = LUG.filter(x => x.d); for (const x of D) { const w = larg(x.d); if (x.d === O) m.O.push(q + w / 2); if (x.d === T_) m.V.push(q + w / 2); q += w; } LFIM = q + HF / 2; q = LFIM;
  const mm = 0, ff = 0, pares = [[0, 0]]; const meio = FOTO5.meio / NP; const nor = f => f < meio ? f / meio / 2 : .5 + (f - meio) / (1 - meio) / 2; // mesmo parâmetro de em()
  const fv = MARCAS.V.map(nor).sort((a, b) => a - b), mv = m.V.map(v => v / q); if (fv.length === mv.length) mv.forEach((v, i) => pares.push([v, fv[i]])); else console.log('vermelhas', fv.length, mv.length);
  pares.push([1, 1]); const c = pares.length; const xs = pares.map(p => p[0]), ys = pares.map(p => p[1]); WARP = f => { f = ((f % 1) + 1) % 1; let i = 0; while (i < c - 2 && xs[i + 1] < f) i++; return lerp(ys[i], ys[i + 1], (f - xs[i]) / (xs[i + 1] - xs[i])); };
}

// ---------- câmera: enquadra um ponto (mm) com largura w (mm); dy = onde o ponto cai na tela, em px a partir do centro ----------
function camera(c) { const D = c.w * (H / W) / 2 / Math.tan(cam.fov * Math.PI / 360), o = V(c.x, c.y, c.z || 0); cam.position.set(o.x + Math.sin(c.yaw) * Math.cos(c.pit) * D, o.y + Math.sin(c.pit) * D, o.z + Math.cos(c.yaw) * Math.cos(c.pit) * D); cam.up.set(Math.sin(c.rol || 0), Math.cos(c.rol || 0), 0); cam.near = Math.max(3, D * .05); cam.far = D + 2500; cam.lookAt(o); cam.setViewOffset(W, H, 0, -(c.dy || 0), W, H); cam.updateProjectionMatrix(); luz.position.set(.5 + Math.sin(c.yaw) * .8, 1, 1.2); }
const mist = (a, b, u) => { const o = {}; for (const k of ['x', 'y', 'z', 'w', 'yaw', 'pit', 'rol', 'dy']) o[k] = k === 'w' ? Math.exp(lerp(Math.log(a.w), Math.log(b.w), u)) : lerp(a[k] || 0, b[k] || 0, u); return o; };
function trilho(t, ks) { if (t <= ks[0][0]) return ks[0][1]; for (let i = 0; i < ks.length - 1; i++) if (t < ks[i + 1][0]) return mist(ks[i][1], ks[i + 1][1], su((t - ks[i][0]) / (ks[i + 1][0] - ks[i][0]))); return ks[ks.length - 1][1]; }

// ---------- roteiro: tempos fixos no pulso (120 bpm, batida de .5 s) ----------
let E;
const TODAS_ = ['cri-vermelho', 'cri-laranja', 'cri-amarelo', 'cri-verde-claro', 'x-verde', 'cri-turquesa', 'cri-azul-royal', 'cri-roxo-tr', 'cri-lilas', 'cri-rosa', 'cri-branco', 'cri-azul-claro', 'cri-marrom', 'cri-preto', 'cri-vinho'], TODAS = (x, i) => TODAS_[grupo(i, 5) % TODAS_.length];
const COR = ['cri-amarelo', 'cri-branco', 'x-prata', 'x-verde', O], TIPOS = [['x-leite', 'Leitoso'], [T_, 'Transparente'], ['x-iris', 'Irisado'], [R_, 'Normal']];
const ENTS = [['con-caveira-vermelha', 'Caveira'], ['con-buzio', 'Búzio']], ENTX = ['con-filigrana-pequena', 'con-preta-cruz-aro', 'con-rosa-vermelha-gr', 'con-dado-preto', MED];
const FIRS = [['fir-vermelha-tridente', 'Com tridente'], ['fir-rendada-ouro', 'Dourada']], FIRX = ['fir-preta-buzio', 'fir-listrada-preta', 'fir-azul-craquelada', 'fir-amarela-torcida', 'fir-preta-vermelho'];
const PINS = [['pin-caveira-lava', 'Caveira'], ['pin-tridente-reto-prata', 'Tridente'], ['pin-cartola-vermelha', 'Cartola']], PINX = ['pin-chave', 'pin-rosa-dourada', 'pin-coroa-dourada', 'pin-lua-vazada'], RAP = .13;
const ESCURO = [[0, 2], [10, 18], [22, 28]], esc = t => ESCURO.some(([a, z]) => t >= a && t < z) ? 1 : 0;
function eventos() {
  const e = { dur: TT.dur, bra: 30.5, fioT: [[28.5, 1, 2], [29.0, 2, 3], [29.5, 3, 5]] };
  // abertura: as contas chegam ao fio cada vez mais depressa, até a firma
  const ta = i => { const d = Math.min(i, NL - 1 - i); if (i >= 30 && i <= 46) return -9; if (d < 30) return .12 + 1.33 * Math.pow((29 - d) / 29, .6); return 1.62 + .42 * (1 - Math.abs(i - MEIO) / MEIO); };
  e.cheg = (i, t) => passa(t, ta(i) - .16, .16);
  const bum = (t, a) => { const u = passa(t, a, .6); return u <= 0 || u >= 1 ? 0 : u < .3 ? sai(u / .3) : 1 - su((u - .3) / .7); }; e.boom = t => Math.max(bum(t, 8.5), bum(t, 33.0));
  e.P1 = { ondas: [...COR.map((id, k) => ({ t: 3.95 + k * .5, d: .42, f: verm(id) })), { t: 6.45, d: .95, f: TODAS }, { t: 8.70, d: .04, f: SEQF }, { t: 9.97, d: .03, f: verm('x-leite') }, ...TIPOS.slice(1).map(([id], k) => ({ t: 10.94 + k, d: .7, f: verm(id) })), { t: 13.97, d: .03, f: SEQF }],
    te: [...ENTS.map(([id], k) => [14.5 + k, id]), ...ENTX.map((id, k) => [16.5 + k * .25, id, RAP])], tf: [[1.5, 'fir-preta'], ...FIRS.map(([id], k) => [18.5 + k, id]), ...FIRX.map((id, k) => [20.5 + k * .25, id, RAP])],
    tp: [[-99, 'pin-medalhao-tridentes'], ...PINS.map(([id], k) => [22.5 + k, id]), ...PINX.map((id, k) => [25.5 + k * .25, id, RAP]), [26.5, 'pin-tridente-setas']], tcad: 27.0, td: 27.5 };
  e.P2 = { ondas: [{ t: 33.18, d: .04, f: SEQF }], te: [[33.24, MED, .1]], tf: [[-99, 'fir-preta'], [33.25, 'fir-preta-vermelho', .12]], tp: [[-99, 'pin-medalhao-tridentes'], [33.25, 'pin-tridente-setas', .12]], tcad: 33.52, td: 33.58 }; E = e;
}
function estado(t) {
  const e = E, p = { hero0: 0, hero: -1, heroBate: 0, fios: 0, foto: 0, boom: e.boom(t) };
  if (t < 32) return Object.assign(p, e.P1, { cheg: t < 2.3 ? i => e.cheg(i, t) : null, fios: [0, .6, 1, 1.6].reduce((a, v, k) => k ? lerp(a, v, su((t - e.fioT[k - 1][0] + .1) / .34)) : v, 0), nf: (() => { let o = null; for (const [q, n0, n1] of e.fioT) if (t >= q - .1) o = { n0, n1, u: su((t - q + .1) / .34) }; return o; })() });
  return Object.assign(p, e.P2, { foto: su((t - 33.55) / .35) });
}
const pt = i => { let s = HF / 2; for (let j = 0; j < i; j++) s += larg(LUG[j].c); LA = HF + LUG.reduce((a, x) => a + larg(x.c), 0); K = LFIM / FOTO5.L; const o = V(); em(s + larg(LUG[i].c) / 2, o); return o; };
let KS;
function cameras() {
  const e = E, c12 = pt(12), c16 = pt(16), c36 = pt(36), m = pt(MEDS[0]), m0 = pt(MEIO), b78 = pt(78), br = pt(Math.round(NL * .60)); K = LFIM / FOTO5.L; const f = V(); em(0, f);
  const tudo = (yaw, pit = .03, w = WT, dy = DT) => ({ x: 0, y: 0, w, yaw, pit, dy }), em_ = (p, w, yaw, pit = .06, dy = 130, ox = 0, oy = 0) => ({ x: p.x + ox, y: p.y + oy, w, yaw, pit, dy });
  KS = [[0, em_(c36, 58, -.40, .14, 150)], [1.5, em_(f, 66, .10, .10, 60, 0, -10)], [2.0, em_(f, 62, .16, .08, 60, 0, -10)], [2.27, tudo(.14)], [4, tudo(-.10)], [8, tudo(.12)], [9.45, tudo(0)], [9.72, em_(c12, 70, 0, .02, 60)], [9.999, em_(c12, 2.5, 0, 0, 0)],
    [10, em_(c16, 2.5, -.3, .1, 150)], [10.3, em_(c16, 66, -.30, .10, 150, -2)], [13.7, em_(c16, 58, .24, .04, 150, -2)], [14.2, em_(m, 90, .30, .10, 130)], [17.55, em_(m, 76, -.16, .04, 130)], [17.999, em_(m, 12, 0, 0, 0)],
    [18, em_(f, 3, 0, 0, 0)], [18.3, em_(f, 92, -.22, .12, 60, 0, -14)], [21.999, em_(f, 80, .18, .05, 60, 0, -14)],
    [22, em_(b78, 96, -.30, .10, 110)], [22.5, em_(m0, 118, -.18, .05, 110, 1, -20)], [27.999, em_(m0, 108, .16, .03, 110, 1, -19)], [28, em_(br, 106, .22, .04, 120)], [30.5, em_(br, 96, .02, .04, 120)]];
  e.rap = [[0, 2.35], [8.45, 9.15], [9.45, 10.35], [13.6, 14.3], [16.35, 18.4], [20.35, 21.7], [21.95, 22.55], [25.35, 27.9], [28.4, 29.9], [32.95, 34.0], ...[14.5, 15.5, 18.5, 19.5, 22.5, 23.5, 24.5].map(x => [x - .32, x + .12])];
}
// fundo: claro (creme) ou escuro (vinho quase preto, com duas faixas de luz atrás da peça)
function fundo(d) {
  x2.setTransform(1, 0, 0, 1, 0, 0); x2.globalAlpha = 1; x2.filter = 'none'; x2.globalCompositeOperation = 'source-over';
  if (!d) { x2.fillStyle = '#FFFDF6'; x2.fillRect(0, 0, W, H); const gr = x2.createRadialGradient(W / 2, 1000, 200, W / 2, 1000, 1150); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.55, 'rgba(255,253,246,1)'); gr.addColorStop(1, 'rgba(244,234,216,1)'); x2.fillStyle = gr; x2.fillRect(0, 0, W, H); return; }
  const gr = x2.createRadialGradient(W / 2, 1060, 80, W / 2, 1060, 1250); gr.addColorStop(0, '#4A0E1A'); gr.addColorStop(.5, '#2C0A12'); gr.addColorStop(1, '#14070A'); x2.fillStyle = gr; x2.fillRect(0, 0, W, H);
  for (const x of [150, W - 150]) { const q = x2.createRadialGradient(x, 1080, 10, x, 1080, 520); q.addColorStop(0, 'rgba(255,217,160,.13)'); q.addColorStop(1, 'rgba(255,217,160,0)'); x2.save(); x2.translate(x, 0); x2.scale(.42, 1.5); x2.translate(-x, -360); x2.fillStyle = q; x2.fillRect(x - 1400, 0, 2800, H); x2.restore(); }
}
function sombra(fonte, w, d, f = .50) { const k = cl(150 / w, .45, 2.2); x2.save(); x2.imageSmoothingQuality = 'high'; x2.filter = d ? `drop-shadow(0px 0px ${4 * k}px rgba(255,217,160,${f}))` : `drop-shadow(${5 * k}px ${13 * k}px ${13 * k}px rgba(74,44,16,.30))`; x2.drawImage(fonte, 0, 0, W, H); x2.restore(); }
function braja(t) { const u = t - E.bra, c = bra, w = lerp(116, 104, su(u / 1.5)); c.passo(16, true); const B = c.B, i = Math.round(B.length * .60), b = B[Math.min(B.length - 1, i)]; camera({ x: b.x + 4, y: b.y, z: 0, w, yaw: lerp(-.2, .1, su(u / 1.5)), pit: .04, dy: 120 }); c.r.render(c.s, cam); return w; }
function fotoInteira(zo, oy = 0, alfa = 1) { const k = K * W / WT * zo, im = IMG.inteira; x2.save(); x2.globalAlpha = alfa; x2.globalCompositeOperation = 'multiply'; x2.imageSmoothingQuality = 'high'; x2.drawImage(im, W / 2 - cx0 * k, H / 2 + DT - cy0 * k + oy, im.width * k, im.height * k); x2.restore(); }
const CLAROES = [[2.0, '#fffaf0', .133, 1, 1], [10.0, '#a50f1c', .14, 1], [18.0, '#120806', .14, 1], [34.0, '#fffaf0', .133, 1, 1]]; // os de 2 e 34 s começam na batida
function desenha(t) {
  const e = E, d = esc(t), noBra = t >= e.bra && t < 32; fundo(d); ESC_U.value = d; s.environmentIntensity = d ? .5 : 1; rimA.intensity = rimB.intensity = d ? 2.4 : 0;
  if (noBra) sombra(bra.canvas, braja(t), 0);
  else if (t < 34) { const p = estado(t); guia(t, p); let c; if (t < 32) c = trilho(t, KS); else { const u = su((t - 33.3) / .6); c = { x: 0, y: 0, w: WT, yaw: lerp(-.16, 0, u), pit: lerp(.03, 0, u), dy: DT }; } camera(c); r.render(s, cam); sombra(gl, c.w, d, t >= 22 && t < 28 ? .75 : .50); }
  else if (t < 37) fotoInteira(1 + .05 * (t - 34) / 3);
  else if (t < 40) { const u = (t - 37) / 3, im = IMG.perto, z = lerp(1, 1.05, u), w = W * z, h = w * im.height / im.width; x2.drawImage(im, (W - w) / 2, lerp(-120, -172, u), w, h); const b = x2.createLinearGradient(0, 1130, 0, 1225); b.addColorStop(0, 'rgba(255,253,246,0)'); b.addColorStop(1, '#FFFDF6'); x2.fillStyle = b; x2.fillRect(0, 1130, W, H); }
  else fotoInteira(.94, -203);
  // véu atrás do título nas cenas de perto
  if (t < 2 || (t >= 10.25 && t < 32)) { const a = t < 2 ? 1 : su((t - 10.25) / .2), q = x2.createLinearGradient(0, 500, 0, 800), c = d ? '26,8,12' : '255,253,246'; q.addColorStop(0, `rgba(${c},${.96 * a})`); q.addColorStop(1, `rgba(${c},0)`); x2.fillStyle = `rgba(${c},${.96 * a})`; x2.fillRect(0, 0, W, 500); x2.fillStyle = q; x2.fillRect(0, 500, W, 300); }
  for (const [x, cor, dur, mx, so] of CLAROES) { const u = Math.abs(t - x) / dur; if (u < 1 && !(so && t < x)) { x2.save(); x2.globalAlpha = mx * (1 - u) ** 1.5; x2.fillStyle = cor; x2.fillRect(0, 0, W, H); x2.restore(); } }
  textos(t, d);
}
// ---------- texto: entra em 4 quadros (1,12 → 1), sai em corte ----------
const F = (n, t) => `${t}px ${n === 's' ? 'Titulo' : 'Texto'}`, TX = d => d ? '#FFF6E6' : '#2A1810', TI = d => d ? '#F2C14E' : '#8E0B22';
const cabe = (txt, max = 220, n = 's', larg = 900) => { x2.font = F(n, 100); return Math.min(max, larg / Math.max(...txt.split('\n').map(l => x2.measureText(l).width)) * 100); };
function bate(t, a, z, txt, y, tam, cor, o = {}) { if (t < a || t >= z) return; const u = cl((t - a) / .133), e = lerp(1.12, 1, sai(u)); x2.save(); x2.globalAlpha = cl(u * 2.5); x2.translate(o.x ?? W / 2, y); x2.scale(e, e); x2.font = F(o.f || 's', tam); x2.fillStyle = cor; x2.textAlign = 'center'; x2.textBaseline = 'alphabetic'; txt.split('\n').forEach((l, i) => x2.fillText(l, 0, i * tam * 1.02)); x2.restore(); }
// título grande no topo; devolve a linha de base do nome que vem embaixo
function tit(t, a, z, txt, d, max = 220) { const tam = cabe(txt, max), n = txt.split('\n').length, y = 232 + tam * .76; bate(t, a, z, txt, y, tam, TI(d)); return y + (n - 1) * tam * 1.02 + 122; }
const nomes = (t, L, z, y, d) => L.forEach(([a, txt], k) => bate(t, a, k + 1 < L.length ? L[k + 1][0] : z, txt, y, Math.min(90, cabe(txt, 90)), TX(d)));
function pilula(t, a, z, txt, y, d) { if (t < a || t >= z) return; x2.save(); x2.font = F('n', 46); x2.globalAlpha = cl((t - a) / .2); x2.fillStyle = d ? '#F2C14E' : '#8a6534'; x2.textAlign = 'center'; x2.fillText(txt.toUpperCase().split('').join('\u200a'), W / 2, y); x2.restore(); }
function textos(t, d) {
  const c = TT.c, A = id => c[id].a; let y;
  tit(t, -1, 2.0, 'Dá pra\npersonalizar?', d, 150); bate(t, 2.0, 2.75, 'Dá!', 420, 220, TI(d)); bate(t, 2.75, 4.0, 'Olha alguns\nexemplos', 300, 120, TX(d));
  y = tit(t, 4, 8, 'Cores', d); nomes(t, [[6.5, 'Todas as cores']], 8, y, d);
  tit(t, 8, 9.5, 'Sequência', d);
  y = tit(t, 10.3, 14, 'Tipo do\ncristal', d, 170); nomes(t, TIPOS.map((x, k) => [10.3 + (k ? k - .3 : 0), x[1]]), 14, y, d);
  y = tit(t, 14, 18, 'Entremeios', d); nomes(t, [...ENTS.map((x, k) => [14.5 + k, x[1]]), [16.5, 'E muitos outros']], 17.95, y, d);
  y = tit(t, 18.05, 22, 'Firmas', d); nomes(t, [...FIRS.map((x, k) => [18.5 + k, x[1]]), [20.5, 'E muitas outras']], 22, y, d);
  y = tit(t, 22, 28, 'Pingentes', d); nomes(t, [...PINS.map((x, k) => [22.5 + k, x[1]]), [25.5, 'E muitos outros'], [26.5, 'E cabe mais de um']], 28, y, d);
  y = tit(t, 28, 32, 'Fios', d); nomes(t, [[28, 'Quantos você quiser']], 32, y, d); bate(t, 30.9, 32, 'Exemplo: Brajá de Exu 7 Fios', y + 74, 44, TX(d), { f: 'n' });
  pilula(t, 4, 9.45, 'alguns exemplos', 196, d); pilula(t, 10.3, 32, 'alguns exemplos', 196, d);
  tit(t, 32, 33.05, 'Começou assim', 0, 130); bate(t, 33.05, 34, 'Ficou assim', 232 + 130 * .76, 130, TI(0));
  y = tit(t, 34, 37, 'Essa guia existe', 0, 150); bate(t, 34.4, 37, 'Guia Premium Exu Tranca Ruas, feita à mão', y - 44, 44, TX(0), { f: 'n' });
  bate(t, 37, 40, 'Personalize\na sua guia', 1330, 118, TI(0)); bate(t, 37.9, 40, 'com a orientação da sua casa', 1512, 50, TX(0), { f: 'n' }); bate(t, 38.4, 40, 'A medida também pode mudar.', 1580, 44, TX(0), { f: 'n' }); bate(t, 38.4, 40, 'Mudanças podem alterar valor e prazo.', 1634, 44, TX(0), { f: 'n' });
  bate(t, 40, 99, 'O que você\nmudaria primeiro?', 236, 92, TX(0));
  const a = A('11b') - .1; bate(t, 41.3, a, 'Comenta aqui', 1575, 96, TI(0), { x: 500 });
  if (t >= a) { const k = quica((t - a) / .4), txt = VER === 'loja' ? 'Toca no link aqui embaixo' : 'WhatsApp (46) 92000-2084'; x2.save(); x2.translate(500, 1545); x2.scale(k, k); x2.fillStyle = '#8E0B22'; x2.beginPath(); x2.roundRect(-410, -58, 820, 116, 58); x2.fill(); x2.fillStyle = '#fff'; x2.font = F('n', 56); x2.textAlign = 'center'; x2.fillText(txt, 0, 20); x2.restore(); }
  bate(t, a + .3, 99, VER === 'loja' ? 'Laroyê, Exu!' : 'contasdeijexa.com.br', 1644, VER === 'loja' ? 56 : 48, TX(0), { x: 500, f: VER === 'loja' ? 's' : 'n' });
}

async function monta() {
  const q = new URLSearchParams(location.search); VER = q.get('v') || 'loja'; TT = await fetch(`/tempo-${VER}.json`).then(r => r.json());
  carrega(await fetch(BASE + 'catalogo.json').then(r => r.json())); for (const [id, acab, cor] of [['x-leite', 'leite', [205, 16, 22]], ['x-iris', 'iris', [176, 8, 20]], ['x-prata', 'metal', [150, 153, 162]], ['x-verde', 'brilho', [18, 122, 48]]]) porId.set(id, { id, acab, cor, tipo: 'cristal', forma: 'facetada' }); usaFormas(FORMAS);
  for (const [n, f] of [['Titulo', 'DMSerifDisplay-Regular.ttf'], ['Texto', 'NunitoSans-800.ttf']]) { const w = new FontFace(n, `url(/fontes/${f})`); await w.load(); document.fonts.add(w); }
  IMG.inteira = await createImageBitmap(await fetch('/fotos/inteira.webp').then(r => r.blob())); IMG.perto = await createImageBitmap(await fetch('/fotos/perto.webp').then(r => r.blob()));
  cv = document.createElement('canvas'); cv.width = W; cv.height = H; document.body.append(cv); x2 = cv.getContext('2d', { willReadFrequently: false });
  gl = document.createElement('canvas'); r = new THREE.WebGLRenderer({ canvas: gl, antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); r.setPixelRatio(1); r.setSize(W * SS, H * SS, false); r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.04; r.setClearColor(0xfffdf8, 0);
  s = new THREE.Scene(); s.environment = estudio(r); cam = new THREE.PerspectiveCamera(20, W / H, 5, 9000); luz = new THREE.DirectionalLight(0xfff4e0, 1.7); s.add(luz); rimA = new THREE.DirectionalLight(0xffd9a0, 0); rimA.position.set(-2, .2, .3); rimB = new THREE.DirectionalLight(0xffd9a0, 0); rimB.position.set(2, .2, .3); s.add(rimA, rimB); g = new THREE.Group(); s.add(g);
  for (const i of [...ENTS, ...FIRS].map(x => x[0]).concat(ENTX, FIRX)) await pecaFoto(i); for (const i of ['pin-medalhao-tridentes', 'pin-cadeado', 'pin-exu-figura', 'pin-tridente-setas', ...PINS.map(x => x[0]), ...PINX]) await pingente(i);
  fazWarp(); K = LFIM / FOTO5.L; LA = LFIM; linha = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(FOTO5.p.filter((_, i) => i % 3 === 0).map(a => V((a[0] - cx0) * K, -(a[1] - cy0) * K, 0)), true), 1200, .5, 8, true), new THREE.MeshStandardMaterial({ color: 0xb98f45, roughness: .5, metalness: .4 })); g.add(linha);
  // o brajá de 7 fios, montado pelo próprio montador
  const cb = document.createElement('canvas'), cx = document.createElement('div'); cx.style.cssText = `width:${W}px;height:${H}px;position:absolute;left:0;top:0;visibility:hidden`; cx.append(cb); document.body.append(cx); bra = new Cena(cb, true, a => console.log('braja', a)); bra.leve = false; bra.acorda = () => {}; bra.quadro = () => {}; bra.r.setPixelRatio(1); bra.r.setSize(W * SS, H * SS, false); bra.W = W; bra.H = H;
  const mo = CATALOGO.entidades.find(x => x.slug === 'exu').modelos.find(m => m.fonte === 'braja-de-exu-7-fios-guardiao-dos-caminhos'), d = vazio(); d.L = mo.L || 120; d.seq = seqDe(mo); d.rep = !mo.esp && !mo.volta; d.esp = !!mo.esp; d.firma = mo.firma; d.fios = mo.fios || 1; d.jeito = mo.jeito || 't'; d.nf = mo.nf || 1; d.corda = mo.corda || null; Object.assign(d.ping, mo.ping); bra.monta(d, { seco: true });
  for (let k = 0; k < 60; k++) { bra.passo(16, true); await new Promise(r => setTimeout(r, 30)); }
  eventos(); cameras();
}
// trechos rápidos: a imagem é a média de 7 instantes, como numa câmera
const rapido = t => E.rap.some(([a, z]) => t >= a - .02 && t <= z);
const manda = (u, b) => fetch(u, { method: 'POST', body: b });
(async () => {
  try {
    await monta(); const q = new URLSearchParams(location.search), i = r.getContext(), dbg = i.getExtension('WEBGL_debug_renderer_info'); await manda('/log', 'placa: ' + (dbg ? i.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?') + ' eventos ' + JSON.stringify(E));
    if (q.get('q')) for (const t of q.get('q').split(',').map(Number)) { desenha(t); desenha(t); const b = await new Promise(r => cv.toBlob(r, 'image/png')); await manda(`/png?n=${VER}-${t.toFixed(2)}`, b); }
    else { const n = Math.round(E.dur * 30), a = +(q.get('a') || 0), z = Math.min(n, +(q.get('z') || n)); const ac = new OffscreenCanvas(W, H).getContext('2d', { willReadFrequently: true });
      let fila = Promise.resolve(); for (let f = a; f < z; f++) { const sub = rapido(f / 30) ? 7 : 1; for (let k = 0; k < sub; k++) { desenha(f / 30 + k / sub / 55); ac.globalAlpha = 1 / (k + 1); ac.drawImage(cv, 0, 0); } const dd = ac.getImageData(0, 0, W, H).data; await fila; fila = manda('/quadro', dd); if (f % 60 === 0) manda('/log', `quadro ${f}/${n}`); } await fila; }
  } catch (e) { await manda('/log', 'ERRO ' + (e.stack || e)); }
  await manda('/fim', 'x');
})();
addEventListener('error', e => manda('/log', 'ERRO ' + e.message));
