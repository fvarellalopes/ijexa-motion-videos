// Filme "Personalize a sua guia": cada quadro é função só do tempo. As peças vêm do montador 3D do site; o fio segue a foto da loja.
import * as THREE from 'three';
import { FORMAS, material, estudio, giro } from './formas.js';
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
let r, s, cam, luz, g, malhas = new Map(), fotos = {}, linha, ping = {}, gl, cv, x2, IMG = {}, C, TT, VER, bra;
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
  const L = [], fios = p.fios || 0, HFt = medida(p.tf, t, hFirma), abre = p.te.length ? passa(t, p.te[0][0] - EN - .35, .45) : 0, lm = p.te.length ? medida(p.te, t, larg) : 0; let soma = HFt;
  LUG.forEach((x, i) => { const c = larg(x.c); let w = c; if (x.med) w = x.d ? lerp(c, lm, su(abre)) : lerp(c, 0, su(abre)); else if (x.bol) w = lerp(c, larg(BOL), su(abre)); L.push(w); soma += w; });
  LA = soma; K = LFIM / FOTO5.L; // o desenho do fio fica parado; a folga some no conjunto
  let q = HFt / 2; const s0 = L.map(w => { const c = q + w / 2; q += w; return c; });
  // encaixe na foto: puxa cada conta para o lugar que ela tem na peça da loja
  const kf = p.foto || 0; if (kf > 0) s0.forEach((s, i) => { s0[i] = lerp(s, WARP(s / soma) * soma, kf); });
  const pancada = (i0, k, amp = 1) => { if (k <= 0 || k >= 1) return () => 0; const o = Math.sin(k * 16) * Math.exp(-k * 5) * amp; return i => { const d = i - i0; return d ? Math.sign(d) * o * Math.exp(-Math.abs(d) / 4) : 0; }; };
  const ph = pancada(HERO, p.heroBate, 1.3), pm = pancada(MEDS[0], batida(p.te, t), 1.3), pf = pancada(-1, p.tf.length > 1 && vez(p.tf, t) > 0 ? batida(p.tf, t) : 0, 1.1);
  const tan = V();
  for (let i = 0; i < NL; i++) {
    const x = LUG[i], u = i / (NL - 1); let id = x.v ? R_ : P_, hop = 0, gira = i * .8, ds = 0, lado = 0, e = 1, mexeu = false; if (i === HERO && p.hero > 0) id = O;
    for (let k = 0; k < p.ondas.length; k++) { const W_ = p.ondas[k], dl = W_.mix ? .24 : .30, w = cl((passa(t, W_.t, W_.d) * (1 + dl) - u) / dl); if (w <= 0) continue; mexeu = true; const vai = W_.f(x, i); if (w >= 1) { id = vai; continue; } const h = Math.sin(Math.PI * w);
      if (W_.mix) { hop = h * (13 + 12 * acaso(i, 1 + k)); lado = h * (acaso(i, 2 + k) - .5) * 24; ds = h * (acaso(i, 3 + k) - .5) * 38; gira += su(w) * Math.PI * (2 + 2 * Math.floor(acaso(i, 4) * 2)); e = 1 - .12 * h; if (w > .5) id = vai; }
      else if (vai !== id) { hop = h * 10; gira += su(w) * Math.PI * 2; e = 1 - .24 * h; if (w > .5) id = vai; } }
    let s = s0[i] + ds + ph(i) + pm(i) + pf(i) - (i > NL / 2 ? pf(i - NL) * 0 : 0); em(s, p_, tan); a_.copy(tan);
    b_.set(-tan.y, tan.x, 0); p_.addScaledVector(b_, lado); p_.z += hop;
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

// ---------- texto ----------
const F = (n, t) => `${t}px ${n === 's' ? 'Titulo' : 'Texto'}`;
function escreve(t, a, z, txt, y, tam, o = {}) { if (t < a || t > z) return; const u = sai((t - a) / .42), v = o.fica ? 0 : ent((t - z + .22) / .22), n = o.f || 's'; x2.save(); x2.globalAlpha = u * (1 - v); x2.font = F(n, tam); x2.fillStyle = o.cor || TINTA; x2.textAlign = o.al || 'center'; x2.textBaseline = 'alphabetic'; const x = o.x ?? W / 2; txt.split('\n').forEach((l, i) => x2.fillText(l, x, y + i * tam * 1.1 + (1 - u) * 34)); x2.restore(); }
function selo(t, a, z, n) { if (t < a || t > z) return; const e = quica((t - a) / .4) * (1 - ent((t - z + .2) / .2)); if (e <= 0) return; x2.save(); x2.translate(W / 2, 262); x2.scale(e, e); x2.fillStyle = VERM; x2.beginPath(); x2.arc(0, 0, 74, 0, 7); x2.fill(); x2.fillStyle = '#fff'; x2.font = F('s', 104); x2.textAlign = 'center'; x2.fillText(n, 0, 36); x2.restore(); }
function balao(t, a, z, txt) { if (t < a || t > z) return; const e = quica((t - a) / .4), v = ent((t - z + .2) / .2); x2.save(); x2.globalAlpha = 1 - v; x2.translate(W / 2, 300); x2.scale(e, e); x2.font = F('n', 56); const w = x2.measureText(txt).width / 2 + 46; x2.shadowColor = 'rgba(70,40,15,.20)'; x2.shadowBlur = 34; x2.shadowOffsetY = 12; x2.fillStyle = '#fff'; x2.beginPath(); x2.roundRect(-w, -62, 2 * w, 124, 40); x2.moveTo(-w + 90, 60); x2.lineTo(-w + 96, 108); x2.lineTo(-w + 150, 60); x2.fill(); x2.shadowColor = 'transparent'; x2.fillStyle = TINTA; x2.textAlign = 'center'; x2.fillText(txt, 0, 20); x2.restore(); }

// ---------- roteiro ----------
let E;
const TODAS_ = ['cri-vermelho', 'cri-laranja', 'cri-amarelo', 'cri-verde-claro', 'x-verde', 'cri-turquesa', 'cri-azul-royal', 'cri-roxo-tr', 'cri-lilas', 'cri-rosa', 'cri-branco', 'cri-azul-claro', 'cri-marrom', 'cri-preto', 'cri-vinho'], TODAS = (x, i) => TODAS_[grupo(i, 5) % TODAS_.length];
const CORES = [['cri-vermelho', 'Vermelho'], ['cri-amarelo', 'Amarelo'], ['cri-branco', 'Branco'], ['x-prata', 'Prata'], ['x-verde', 'Verde'], [O, 'Dourado']], TIPOS = [['x-leite', 'Leitoso'], [T_, 'Transparente'], ['x-iris', 'Irisado'], [R_, 'Normal']];
// as listas x… passam depressa no 'e muitos outros'; a última é a da guia final
const ENTS = [['con-caveira-vermelha', 'Caveira'], ['con-buzio', 'Búzio'], ['con-filigrana-pequena', 'Bola dourada'], ['con-preta-cruz-aro', 'Conta com cruz']], ENTX = ['con-rosa-vermelha-gr', 'con-dado-preto', 'con-coroa-dourada', 'con-listrada-vermelha', MED];
const FIRS = [['fir-preta', 'Lisa'], ['fir-vermelha-tridente', 'Com tridente'], ['fir-rendada-ouro', 'Dourada'], ['fir-preta-buzio', 'Com búzio']], FIRX = ['fir-listrada-preta', 'fir-azul-craquelada', 'fir-amarela-torcida', 'fir-vermelha-rajada-pr', 'fir-preta-vermelho'];
const PINS = [['pin-caveira-lava', 'Caveira'], ['pin-cruz-de-ossos', 'Cruz'], ['pin-tridente-reto-prata', 'Tridente'], ['pin-cartola-vermelha', 'Cartola'], ['pin-chave', 'Chave']], PINX = ['pin-rosa-dourada', 'pin-coroa-dourada', 'pin-lua-vazada', 'pin-chapeu-branco'], PASSO = .28, RAP = .15;
function eventos() {
  const c = TT.c, e = { dur: TT.dur }, A = id => c[id].a, B = id => c[id].b, pal = id => TT.pal[id];
  e.heroSai = A('1a') + .5; e.hero = B('1a') - .28; e.cores = pal('2b'); e.tipos = pal('3b'); e.seq = [B('4a') - .25, A('4b') + .40, A('4b') + 1.18]; e.ents = pal('5b').map(x => x + .06); e.firs = pal('6b').map(x => x + .06); e.pins = pal('7b').map(x => x + .06); const fila = (id, L) => L.map((_, k) => A(id) + .10 + k * PASSO); e.entx = fila('5c', ENTX); e.firx = fila('6c', FIRX); e.pinx = fila('7c', PINX); e.pinf = A('7d') + .14; e.todas = A('2c') - .06;
  e.cad = A('7d') + .62; e.exu = A('7d') + 1.0; e.fioT = [[pal('8b')[1], 1, 2], [pal('8b')[2], 2, 3], [A('8c') - .02, 3, 5]]; e.fios = e.fioT[0][0]; e.bra = A('8c') + .66; e.volta = A('9a') - .22; e.ff = A('9a') + (B('9a') - A('9a')) * .50; e.ffD = 1.34; e.foto = A('9b') + .14; e.perto = A('10a') - .28; e.fim = A('11a') - .30;
  // a ordem das trocas do filme e a da repetição rápida
  e.P1 = { ondas: [...CORES.slice(1).map(([id], k) => ({ t: e.cores[k + 1] - .10, d: k === 3 ? .46 : .60, f: verm(id) })), { t: e.todas, d: .95, f: TODAS }, ...TIPOS.map(([id], k) => ({ t: e.tipos[k] - .06, d: .8, f: verm(id) })), ...[SEQ1, SEQ2, SEQF].map((f, k) => ({ t: e.seq[k], d: k === 2 ? 1.0 : .78, f, mix: 1 }))],
    te: [...ENTS.map(([id], k) => [e.ents[k], id]), ...ENTX.map((id, k) => [e.entx[k], id, RAP])], tf: [...FIRS.map(([id], k) => [k ? e.firs[k] : -99, id]), ...FIRX.map((id, k) => [e.firx[k], id, RAP])], tp: [[-99, 'pin-medalhao-tridentes'], ...PINS.map(([id], k) => [e.pins[k], id]), ...PINX.map((id, k) => [e.pinx[k], id, RAP]), [e.pinf, 'pin-tridente-setas']], tcad: e.cad, td: e.exu };
  const r = x => e.ff + x * e.ffD; e.P2 = { ondas: [{ t: r(0), d: .36, f: verm('cri-amarelo') }, { t: r(.16), d: .36, f: verm('x-verde') }, { t: r(.32), d: .36, f: verm(O) }, { t: r(.46), d: .62, f: SEQF, mix: 1 }], te: [[r(.55), 'con-caveira-vermelha'], [r(.88), MED]], tf: [[-99, 'fir-preta'], [r(.34), 'fir-vermelha-tridente'], [r(.60), 'fir-rendada-ouro'], [r(.88), 'fir-preta-vermelho']], tp: [[-99, 'pin-medalhao-tridentes'], [r(.36), 'pin-caveira-lava'], [r(.62), 'pin-cruz-de-ossos'], [r(.90), 'pin-tridente-setas']], tcad: r(.94), td: r(1) };
  e.P3 = { ondas: [{ t: -99, d: .1, f: SEQF }], te: [[-99, MED]], tf: [[-99, 'fir-preta-vermelho']], tp: [[-99, 'pin-tridente-setas']], tcad: -99, td: -99 }; E = e;
}
const chega = (t, x, d = .5) => passa(t, x - d, d); // termina de chegar em x
function estado(t) {
  const e = E, p = { hero0: 0, hero: 0, heroBate: 0, fios: 0, foto: 0 };
  if (t < e.volta) return Object.assign(p, e.P1, { hero0: passa(t, e.heroSai, .62), hero: t < e.hero - .42 ? (t > e.heroSai ? 1e-6 : 0) : Math.max(1e-6, chega(t, e.hero, .42)), heroBate: passa(t, e.hero, .9), fios: [0, .6, 1, 1.6].reduce((a, v, k) => k ? lerp(a, v, su((t - e.fioT[k - 1][0] + .1) / .34)) : v, 0), nf: (() => { let o = null; for (const [q, n0, n1] of e.fioT) if (t >= q - .1) o = { n0, n1, u: su((t - q + .1) / .34) }; return o; })() });
  if (t < e.fim) return Object.assign(p, e.P2, { foto: su((t - e.ff - e.ffD * .8) / .35) }); return Object.assign(p, e.P3);
}
const pt = i => { let s = HF / 2; for (let j = 0; j < i; j++) s += larg(LUG[j].c); LA = HF + LUG.reduce((a, x) => a + larg(x.c), 0); K = LFIM / FOTO5.L; const o = V(); em(s + larg(LUG[i].c) / 2, o); return o; };
let KS;
function cameras() {
  const e = E, c = TT.c, h = pt(HERO), tp = pt(16), m = pt(MEDS[0]), m0 = pt(MEIO), br = pt(Math.round(NL * .60)); K = LFIM / FOTO5.L; const f = V(); em(0, f);
  const tudo = (yaw, pit = .02, w = WT, dy = DT) => ({ x: 0, y: 0, w, yaw, pit, dy }), fimE = c['5c'].b + .50, fimF = c['6c'].b + .50, fimP = c['7d'].b + .30; // guia inteira
  KS = [[0, { x: h.x + 3, y: h.y - 2, w: 66, yaw: -.42, pit: .16, dy: 170 }], [e.hero + .25, { x: h.x + 2, y: h.y - 2, w: 58, yaw: -.12, pit: .10, dy: 170 }], [e.hero + 1.5, tudo(.16)], [c['2c'].b + .22, tudo(-.12)],
    [c['3b'].a - .15, { x: tp.x - 2, y: tp.y, w: 74, yaw: -.34, pit: .10, dy: 150 }], [c['3b'].b + .15, { x: tp.x - 2, y: tp.y, w: 62, yaw: .22, pit: .04, dy: 150 }], [e.seq[0] + .15, tudo(-.10, .04)], [e.seq[2] + 1.05, tudo(.14, .05)],
    [e.ents[0] - .30, { x: m.x, y: m.y, w: 90, yaw: .30, pit: .10, dy: 130 }], [fimE, { x: m.x, y: m.y, w: 74, yaw: -.16, pit: .04, dy: 130 }], [e.firs[0] - .12, { x: f.x, y: f.y - 14, w: 92, yaw: -.22, pit: .12, dy: 60 }], [fimF, { x: f.x, y: f.y - 14, w: 80, yaw: .18, pit: .05, dy: 60 }],
    [e.pins[0] - .42, { x: m0.x + 1, y: m0.y - 20, w: 118, yaw: -.18, pit: .05, dy: 110 }], [fimP, { x: m0.x + 1, y: m0.y - 19, w: 110, yaw: .14, pit: .03, dy: 110 }], [e.fios - .20, { x: br.x, y: br.y, w: 104, yaw: .20, pit: .04, dy: 120 }], [e.bra + .4, { x: br.x, y: br.y, w: 96, yaw: .02, pit: .04, dy: 120 }]];
  e.rap = [[0, .25], [e.heroSai, e.heroSai + .65], [e.hero - .42, e.hero + 1.55], [e.todas, e.todas + 1.0], [c['2c'].b + .22, c['3b'].a - .1], [c['3b'].b + .15, e.ents[0] + .1], [fimE, e.firs[0]], [fimF, e.pins[0] - .3], ...e.ents.slice(1).map(x => [x - .32, x + .1]), ...e.firs.slice(1).map(x => [x - .32, x + .1]), [e.entx[0] - .2, e.entx.at(-1) + .1], [e.firx[0] - .2, e.firx.at(-1) + .1], [e.pinx[0] - .2, e.pinf + .45], ...e.fioT.map(x => [x[0] - .1, x[0] + .26]), ...e.pins.map(x => [x - .42, x + .45]), [e.cad - .4, e.exu + .5], [fimP, e.fios + .35], [e.ff, e.ff + e.ffD + .4], [e.foto, e.foto + .9]];
}
const limpa = () => { x2.setTransform(1, 0, 0, 1, 0, 0); x2.globalAlpha = 1; x2.filter = 'none'; x2.globalCompositeOperation = 'source-over'; x2.fillStyle = CREME; x2.fillRect(0, 0, W, H); const gr = x2.createRadialGradient(W / 2, 1000, 200, W / 2, 1000, 1150); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.55, 'rgba(255,253,248,1)'); gr.addColorStop(1, 'rgba(244,234,216,1)'); x2.fillStyle = gr; x2.fillRect(0, 0, W, H); };
function sombra(fonte, w, alfa = 1) { const k = cl(150 / w, .45, 2.2); x2.save(); x2.globalAlpha = alfa; x2.imageSmoothingQuality = 'high'; x2.filter = `drop-shadow(${5 * k}px ${13 * k}px ${13 * k}px rgba(74,44,16,.30))`; x2.drawImage(fonte, 0, 0, W, H); x2.restore(); }
function braja(t) { const u = t - E.bra, c = bra, w = lerp(116, 104, su(u / 1.6)); c.passo(16, true); const B = c.B, i = Math.round(B.length * .60), b = B[Math.min(B.length - 1, i)]; camera({ x: b.x + 4, y: b.y, z: 0, w, yaw: lerp(-.2, .1, su(u / 1.7)), pit: .04, dy: 120 }); c.r.render(c.s, cam); return w; }
function desenha(t) {
  limpa(); const e = E, noBra = t >= e.bra && t < e.volta; let c, larga;
  if (noBra) { larga = braja(t); sombra(bra.canvas, larga); }
  else if (t < e.perto + .3 || t >= e.fim) {
    const p = estado(t); guia(t, p);
    if (t < e.volta) c = trilho(t, KS); else if (t < e.fim) { const u = su((t - e.ff - .2) / 1.1); c = { x: 0, y: 0, w: WT, yaw: lerp(-.16, 0, u), pit: lerp(.03, 0, u), dy: DT }; } else { const u = (t - e.fim) / (e.dur - e.fim); c = { x: 0, y: 0, w: 405, yaw: lerp(-.62, .42, su(u * .9 + .02)), pit: .05, dy: -135 }; }
    camera(c); larga = c.w; r.render(s, cam); sombra(gl, larga);
  }
  const veu = noBra ? 1 : t < e.volta ? Math.max(su((t - TT.c['2c'].b - .25) / .7) * (1 - su((t - e.seq[0] - .02) / .4)), su((t - e.seq[2] - 1.1) / .7)) : 0; if (veu > 0) { const vb = noBra ? 20 : -50, q = x2.createLinearGradient(0, 430 + vb, 0, 760 + vb); q.addColorStop(0, `rgba(255,253,248,${.97 * veu})`); q.addColorStop(.35, `rgba(255,253,248,${.9 * veu})`); q.addColorStop(1, 'rgba(255,253,248,0)'); x2.fillStyle = q; x2.fillRect(0, 0, W, 860); }
  // corte rápido com um risco de luz, para o brajá e na volta
  for (const x of [e.bra, e.volta]) { const u = (t - x) / .2; if (u > -1 && u < 1) { x2.save(); x2.globalAlpha = .9 * (1 - Math.abs(u)); x2.fillStyle = '#fffaf0'; x2.fillRect(0, 0, W, H); x2.restore(); } }
  if (t >= e.foto && t < e.perto + .3) { // a guia em 3D vira a foto, no mesmo lugar
    const zo = 1 + .075 * Math.pow(cl((t - e.foto - .85) / 2.2), 1.3), k = K * W / WT * zo, im = IMG.inteira, w = im.width * k, h = im.height * k, x = W / 2 - cx0 * k, y = H / 2 + DT - cy0 * k + 30 * (zo - 1), u = su((t - e.foto) / .85), f = lerp(-250, H + 250, u), a = x2.createLinearGradient(0, f - 190, 0, f + 10); a.addColorStop(0, 'rgba(0,0,0,1)'); a.addColorStop(1, 'rgba(0,0,0,0)');
    const q = IMG.cv ||= new OffscreenCanvas(W, H), z = q.getContext('2d'); z.globalCompositeOperation = 'source-over'; z.clearRect(0, 0, W, H); z.fillStyle = CREME; z.fillRect(0, 0, W, H); const gr = z.createRadialGradient(W / 2, 1000, 200, W / 2, 1000, 1150); gr.addColorStop(0, '#ffffff'); gr.addColorStop(.55, CREME); gr.addColorStop(1, '#f4ead8'); z.fillStyle = gr; z.fillRect(0, 0, W, H); z.globalCompositeOperation = 'multiply'; z.imageSmoothingQuality = 'high'; z.drawImage(im, x, y, w, h); z.globalCompositeOperation = 'destination-in'; z.fillStyle = a; z.fillRect(0, 0, W, H); x2.drawImage(q, 0, 0);
    if (u > 0 && u < 1) { const b = x2.createLinearGradient(0, f - 150, 0, f + 40); b.addColorStop(0, 'rgba(255,226,160,0)'); b.addColorStop(.7, 'rgba(255,232,178,.75)'); b.addColorStop(1, 'rgba(255,226,160,0)'); x2.fillStyle = b; x2.fillRect(0, f - 150, W, 190); }
  }
  if (t >= e.perto && t < e.fim + .3) { const u = (t - e.perto) / (e.fim - e.perto), a = su((t - e.perto) / .35) * (1 - (t > e.fim ? su((t - e.fim) / .3) : 0)); x2.save(); x2.globalAlpha = a; x2.fillStyle = CREME; x2.fillRect(0, 0, W, H); const im = IMG.perto, z = lerp(1, 1.05, u), w = W * z, h = w * im.height / im.width, y = lerp(-120, -172, u); x2.save(); x2.globalCompositeOperation = 'source-over'; x2.drawImage(im, (W - w) / 2, y, w, h); const b = x2.createLinearGradient(0, 1130, 0, 1225); b.addColorStop(0, 'rgba(255,253,248,0)'); b.addColorStop(1, CREME); x2.fillStyle = b; x2.fillRect(0, 1130, W, H); x2.restore(); x2.restore(); }
  if (t >= e.fim && t < e.fim + .3) { /* a guia volta por cima da foto que sai */ }
  textos(t);
}
const titulo = (t, a, z, txt) => escreve(t, a, z, txt, 330, 126, { cor: VERM });
function opcoes(t, L, z) { for (let k = 0; k < L.length; k++) { const a = L[k][0], b = k + 1 < L.length ? L[k + 1][0] : z; if (t < a || t >= b) continue; const u = sai((t - a) / .16), v = ent((t - b + .10) / .10); x2.save(); x2.globalAlpha = u * (1 - v); x2.translate(W / 2, 438); const e = .82 + .18 * quica((t - a) / .28); x2.scale(e, e); x2.font = F('s', 78); x2.fillStyle = TINTA; x2.textAlign = 'center'; x2.fillText(L[k][1], 0, 0); x2.restore(); } }
function textos(t) {
  const e = E, c = TT.c, A = id => c[id].a, B = id => c[id].b, P = .10;
  balao(t, -.4, e.hero - .12, 'Dá pra personalizar a minha guia?');
  escreve(t, e.hero - .1, A('1b') - .05, 'Dá!', 330, 170, { cor: VERM }); escreve(t, A('1b') - .02, A('2a') - .12, 'E são várias opções', 330, 104, { cor: VERM }); escreve(t, A('1c') - .04, A('2a') - .12, 'Olha alguns exemplos', 438, 70);
  escreve(t, A('2a') + .1, e.volta - .1, 'alguns exemplos', 206, 42, { f: 'n', cor: '#8a6534' });
  titulo(t, A('2a') - .06, A('3a') - P, 'Cores'); opcoes(t, [...CORES.map((x, k) => [e.cores[k] - .02, x[1]]), [A('2c') - .04, 'E todas as outras']], A('3a') - P);
  titulo(t, A('3a') - .06, A('4a') - P, 'Tipo do cristal'); opcoes(t, TIPOS.map((x, k) => [e.tipos[k] - .02, x[1]]), A('4a') - P);
  titulo(t, A('4a') - .06, A('5a') - P, 'Sequência'); opcoes(t, [[A('4b') - .02, 'Muda a ordem'], [A('4b') + .86, 'Muda o desenho']], A('5a') - P);
  titulo(t, A('5a') - .06, A('6a') - P, 'Entremeios'); opcoes(t, [...ENTS.map((x, k) => [e.ents[k] - .08, x[1]]), [A('5c') - .04, 'E muitos outros']], A('6a') - P);
  titulo(t, A('6a') - .06, A('7a') - P, 'Firmas'); opcoes(t, [...FIRS.map((x, k) => [e.firs[k] - .08, x[1]]), [A('6c') - .04, 'E muitas outras']], A('7a') - P);
  titulo(t, A('7a') - .06, A('8a') - P, 'Pingentes'); opcoes(t, [...PINS.map((x, k) => [e.pins[k] - .08, x[1]]), [A('7c') - .04, 'E muitos outros'], [A('7d') - .04, 'E cabe mais de um']], A('8a') - P);
  titulo(t, A('8a') - .06, e.volta, 'Número de fios'); opcoes(t, [[TT.pal['8b'][0] - .06, '1 fio'], [e.fioT[0][0] - .04, '2 fios'], [e.fioT[1][0] - .04, '3 fios'], [A('8c') - .04, 'Quantos você quiser']], e.volta); escreve(t, e.bra + .05, e.volta, 'Exemplo: Brajá de Exu 7 Fios', 510, 42, { f: 'n' });
  escreve(t, e.volta + .1, e.ff - .05, 'Começou assim', 330, 112); escreve(t, e.ff - .04, e.foto + .1, 'Ficou assim', 330, 112, { cor: VERM });
  escreve(t, e.foto + .12, e.perto, 'Essa guia existe', 330, 112, { cor: VERM }); escreve(t, e.foto + .45, e.perto, 'Guia Premium Exu Tranca Ruas, feita à mão', 404, 44, { f: 'n' });
  escreve(t, e.perto + .2, e.fim, 'Personalize\na sua guia', 1328, 118, { cor: VERM }); escreve(t, A('10a') + 1.3, e.fim, 'do seu jeito, com a orientação da sua casa', 1530, 46, { f: 'n' }); escreve(t, A('10a') + 1.6, e.fim, 'A medida também pode mudar.', 1592, 36, { f: 'n' }); escreve(t, A('10a') + 1.6, e.fim, 'Mudanças podem alterar valor e prazo.', 1636, 36, { f: 'n' });
  const f = e.fim, D = { fica: 1 }; escreve(t, f + .2, 99, 'O que você\nmudaria primeiro?', 262, 104, { ...D, cor: TINTA });
  [['Cores', 0, 0, 3], ['Cristais', 0, 1, 3], ['Sequência', 0, 2, 3], ['Entremeios', 1, 0, 2], ['Firmas', 1, 1, 2], ['Pingentes', 2, 0, 3], ['Fios', 2, 1, 3], ['Medida', 2, 2, 3]].forEach(([n, l, k, q], i, todos) => { const t0 = f + .5 + i * .12; if (t < t0) return; x2.save(); x2.font = F('n', 46); const larguras = todos.filter(z => z[1] === l).map(z => x2.measureText(z[0]).width + 64), tot = larguras.reduce((a, b) => a + b, 0) + 22 * (q - 1); let x = W / 2 - 14 - tot / 2; for (let j = 0; j < k; j++) x += larguras[j] + 22; const w = larguras[k], y = 1238 + l * 92, e_ = quica((t - t0) / .35); x2.translate(x + w / 2, y); x2.scale(e_, e_); x2.fillStyle = '#fff'; x2.strokeStyle = '#d9bd86'; x2.lineWidth = 3; x2.beginPath(); x2.roundRect(-w / 2, -38, w, 76, 38); x2.fill(); x2.stroke(); x2.fillStyle = TINTA; x2.textAlign = 'center'; x2.fillText(n, 0, 16); x2.restore(); });
  const y = 1536, a = A('11b') - .1; const cta = (l, tam, w) => { if (t < a) return; const k = quica((t - a) / .4); x2.save(); x2.translate(W / 2 - 14, y + 14); x2.scale(k, k); x2.fillStyle = VERM; x2.beginPath(); x2.roundRect(-w / 2, -54, w, 108, 54); x2.fill(); x2.fillStyle = '#fff'; x2.font = F('n', tam); x2.textAlign = 'center'; x2.fillText(l, 0, tam * .34); x2.restore(); };
  escreve(t, A('11a') + 1.2, a, 'Comenta aqui', y + 36, 92, { cor: VERM });
  if (VER === 'loja') { cta('Toca no link aqui embaixo', 54, 800); } else { cta('WhatsApp (46) 92000-2084', 54, 800); escreve(t, a + .25, 99, 'contasdeijexa.com.br', 1660, 44, { ...D, f: 'n' }); }
  if (VER === 'loja') escreve(t, B('11b') - .5, 99, 'Laroyê, Exu!', 1672, 56, D); else escreve(t, B('11b') - .5, 99, 'Laroyê, Exu!', 1732, 52, D);
}

async function monta() {
  const q = new URLSearchParams(location.search); VER = q.get('v') || 'loja'; TT = await fetch(`/tempo-${VER}.json`).then(r => r.json());
  carrega(await fetch(BASE + 'catalogo.json').then(r => r.json())); for (const [id, acab, cor] of [['x-leite', 'leite', [205, 16, 22]], ['x-iris', 'iris', [176, 8, 20]], ['x-prata', 'metal', [150, 153, 162]], ['x-verde', 'brilho', [18, 122, 48]]]) porId.set(id, { id, acab, cor, tipo: 'cristal', forma: 'facetada' }); usaFormas(FORMAS);
  for (const [n, f] of [['Titulo', 'DMSerifDisplay-Regular.ttf'], ['Texto', 'NunitoSans-800.ttf']]) { const w = new FontFace(n, `url(/fontes/${f})`); await w.load(); document.fonts.add(w); }
  IMG.inteira = await createImageBitmap(await fetch('/fotos/inteira.webp').then(r => r.blob())); IMG.perto = await createImageBitmap(await fetch('/fotos/perto.webp').then(r => r.blob()));
  cv = document.createElement('canvas'); cv.width = W; cv.height = H; document.body.append(cv); x2 = cv.getContext('2d', { willReadFrequently: false });
  gl = document.createElement('canvas'); r = new THREE.WebGLRenderer({ canvas: gl, antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); r.setPixelRatio(1); r.setSize(W * SS, H * SS, false); r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.04; r.setClearColor(0xfffdf8, 0);
  s = new THREE.Scene(); s.environment = estudio(r); cam = new THREE.PerspectiveCamera(20, W / H, 5, 9000); luz = new THREE.DirectionalLight(0xfff4e0, 1.7); s.add(luz); g = new THREE.Group(); s.add(g);
  for (const i of [...ENTS, ...FIRS.slice(1)].map(x => x[0]).concat(ENTX, FIRX)) await pecaFoto(i); for (const i of ['pin-medalhao-tridentes', 'pin-cadeado', 'pin-exu-figura', 'pin-tridente-setas', ...PINS.map(x => x[0]), ...PINX]) await pingente(i);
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
