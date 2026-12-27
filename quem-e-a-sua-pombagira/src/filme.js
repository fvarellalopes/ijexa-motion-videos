// Filme "Quem é a sua Pombagira?" (guias de Pombagira): cada quadro é função só do tempo. As peças vêm do montador 3D do site; o fio segue a foto da loja.
import * as THREE from 'three';
import { FORMAS, material, estudio, giro, ESC_U } from './formas.js';
import { Cena, relevo, matPing, rgb } from './cena.js';
import { carrega, porId, espessura, usaFormas, vazio, seqDe, CATALOGO, hFirma, fixo } from './estado.js';
import { FEIXE } from './feixe.js';
import FOTO5 from './foto5.json';
import MARCAS from './marcas5.json';
import EXUS from './pombagiras.json';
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
const SUB = 4, SS = 1.5, WT = 230, DT = 150, ESC = { 'pin-tridente-setas': .87, 'pin-chave-flor': .84, 'pin-rosa-dourada': .95, 'pin-medalhao-tridentes': .92 };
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
  pende('pin-rosa-dourada', BOLS[0], passa(t, p.td - .4, .4), 0, 1, .10, p.td); pende('pin-chave-flor', BOLS[2], passa(t, p.tcad - .4, .4), 0, -1, -.10, p.tcad);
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

// ---------- roteiro: conexão + personalização. Tempos fixos no pulso (120 bpm). tempos em linha.py ----------
let E;
const NOMES = [], NX = EXUS.length, DM = 2, NA = 10, TA = 5, TI1 = TA + NA * DM, TB = TI1 + 15, TZ = TB + (NX - NA) * DM, TF = TZ + 8, TX5 = 3.5, EXTRA = EXUS.map((x, i) => x.extra ? [x.extra, i] : null).filter(Boolean).sort((a, b) => a[0] - b[0]).map(x => x[1]), HEROI = EXUS.findIndex(x => x.heroi), TG = TF + 5, DUR = TG + 5;
// 0 a TA: a pergunta. TA a TI1: os 12 primeiros Exus, um a cada DM segundos. TI1 a TB: a personalização de perto. TB a TZ: os outros Exus. TZ a TF: a guia inteira e "Personalize a sua". TF a TG: fotos reais. TG ao fim: a pergunta e o botão.
// a personalização, as fotos e o final usam os tempos da versão anterior: novo -> antigo
const velho = t => t < TB ? 19 + (t - TI1) : t < TF ? 34 + Math.max(0, t - TZ - TX5) / (TF - TZ - TX5) * .999 : t < TG ? 35 + (t - TF) : 44.5 + (t - TG);
const noExu = t => t < TI1 || (t >= TB && t < TZ);
const extra = t => t >= TZ && t < TZ + TX5 ? Math.min(4, Math.floor((t - TZ) / (TX5 / 5))) : -1; // qual das 5 guias de "E muitos outros"
const onde = t => { const b = t >= TB, k = b ? cl(NA + Math.floor((t - TB) / DM), NA, NX - 1) : cl(Math.floor((t - TA) / DM), 0, NA - 1), a = b ? TB + (k - NA) * DM : TA + k * DM; return { k, a, u: t - a, prim: k === 0 || k === NA, ult: k === NA - 1 }; };
const COR = ['cri-amarelo', 'cri-branco', 'x-verde', O], RAP = .10;
const ESCURO = [[19, 31]], esc = t => ESCURO.some(([a, z]) => t >= a && t < z) ? 1 : 0;
function eventos() {
  const e = { dur: DUR, bra: 33.0, fioT: [[31.5, 1, 2], [32.0, 2, 3], [32.5, 3, 3]] };
  e.P1 = { ondas: [...COR.map((id, k) => ({ t: 18.95 + k * .5, d: .4, f: verm(id) })), { t: 20.95, d: .5, f: verm('x-leite') }, { t: 21.6, d: .5, f: verm(T_) }, { t: 22.25, d: .5, f: verm('x-iris') }, { t: 22.97, d: .03, f: SEQF }],
    te: [[23.4, 'con-rosa-vermelha'], [24.0, 'con-bola-strass'], [24.5, 'con-coroa-dourada', RAP], [24.65, 'con-pedra-vermelha-aro', RAP], [24.8, 'con-rosa-preta', RAP], [24.95, 'con-rosa-vermelha-peq', RAP]],
    tf: [[-99, 'fir-preta'], [25.4, 'fir-vermelha-tridente'], [26.0, 'fir-rendada-ouro'], [26.5, 'fir-murano-vermelha', RAP], [26.65, 'fir-roxa-leitosa', RAP], [26.8, 'fir-vermelha-strass', RAP], [26.95, 'fir-vermelha-rajada-pr', RAP]],
    tp: [[27.5, 'pin-rosa-garfo'], [28.2, 'pin-tridente-curvo-prata'], [28.9, 'pin-leque-padilha'], [29.6, 'pin-tacas-rosa', RAP], [29.8, 'pin-lua-rosa', RAP], [30.0, 'pin-coroa-dourada', RAP], [30.2, 'pin-tridente-rosa-dour']], tcad: 30.5, td: 30.8 };
  e.P3 = { ondas: [{ t: -99, d: .1, f: SEQF }], te: [[-99, 'con-rosa-vermelha']], tf: [[-99, 'fir-vermelha-rajada-pr']], tp: [[-99, 'pin-tridente-rosa-dour']], tcad: -99, td: -99 }; E = e;
}
function estado(t) {
  const e = E, p = { hero0: 0, hero: -1, heroBate: 0, fios: 0, foto: 0, boom: 0 };
  if (t < 34) return Object.assign(p, e.P1, { fios: [0, .6, 1, 1.6].reduce((a, v, k) => k ? lerp(a, v, su((t - e.fioT[k - 1][0] + .1) / .34)) : v, 0), nf: (() => { let o = null; for (const [q, n0, n1] of e.fioT) if (t >= q - .1) o = { n0, n1, u: su((t - q + .1) / .34) }; return o; })() });
  return Object.assign(p, e.P3, { foto: 1 });
}
const pt = i => { let s = HF / 2; for (let j = 0; j < i; j++) s += larg(LUG[j].c); LA = HF + LUG.reduce((a, x) => a + larg(x.c), 0); K = LFIM / FOTO5.L; const o = V(); em(s + larg(LUG[i].c) / 2, o); return o; };
let KS;
function cameras() {
  const e = E, c16 = pt(16), m = pt(MEDS[0]), m0 = pt(MEIO), br = pt(Math.round(NL * .60)); K = LFIM / FOTO5.L; const f = V(); em(0, f);
  const tudo = (yaw, pit = .03, w = WT, dy = DT) => ({ x: 0, y: 0, w, yaw, pit, dy }), em_ = (p, w, yaw, pit = .06, dy = 130, ox = 0, oy = 0) => ({ x: p.x + ox, y: p.y + oy, w, yaw, pit, dy });
  KS = [[8, tudo(.14)], [10, tudo(-.08)], [19, em_(c16, 2.5, -.3, .1, 150)], [19.3, em_(c16, 66, -.30, .10, 150, -2)], [22.8, em_(c16, 58, .24, .04, 150, -2)], [23.2, em_(m, 90, .30, .10, 130)], [24.9, em_(m, 78, -.10, .04, 130)],
    [25.25, em_(f, 92, -.22, .12, 60, 0, -14)], [26.9, em_(f, 82, .16, .05, 60, 0, -14)], [27.35, em_(m0, 118, -.18, .05, 110, 1, -20)], [30.999, em_(m0, 108, .16, .03, 110, 1, -19)], [31, em_(br, 106, .22, .04, 120)], [33, em_(br, 96, .02, .04, 120)]];
  e.rap = [[8, 8.3], [22.7, 23.3], [24.4, 25.4], [26.4, 27.6], [29.5, 30.95], [31.4, 32.9], [18.9, 19.35], ...[23.4, 24.0, 25.4, 26.0, 27.5, 28.2, 28.9].map(x => [x - .32, x + .12])];
}
function fundo(d, mel = 0) {
  x2.setTransform(1, 0, 0, 1, 0, 0); x2.globalAlpha = 1; x2.filter = 'none'; x2.globalCompositeOperation = 'source-over';
  if (!d) { x2.fillStyle = '#FFFDF6'; x2.fillRect(0, 0, W, H); const gr = x2.createRadialGradient(W / 2, 1000, 200, W / 2, 1000, 1150); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.55, 'rgba(255,253,246,1)'); gr.addColorStop(1, 'rgba(244,234,216,1)'); x2.fillStyle = gr; x2.fillRect(0, 0, W, H);
    if (mel) { const q = x2.createRadialGradient(W / 2, 1000, 200, W / 2, 1000, 1150); q.addColorStop(0, mel[0]); q.addColorStop(1, mel[0]); x2.globalAlpha = mel[1]; x2.fillStyle = q; x2.fillRect(0, 0, W, H); x2.globalAlpha = .18 * mel[1]; const v = x2.createRadialGradient(W / 2, 1000, 300, W / 2, 1000, 1200); v.addColorStop(0, 'rgba(255,240,210,1)'); v.addColorStop(1, 'rgba(255,240,210,0)'); x2.fillStyle = v; x2.fillRect(0, 0, W, H); x2.globalAlpha = 1; } return; }
  const gr = x2.createRadialGradient(W / 2, 1060, 80, W / 2, 1060, 1250); gr.addColorStop(0, '#4A0E1A'); gr.addColorStop(.5, '#2C0A12'); gr.addColorStop(1, '#14070A'); x2.fillStyle = gr; x2.fillRect(0, 0, W, H);
  for (const x of [150, W - 150]) { const q = x2.createRadialGradient(x, 1080, 10, x, 1080, 520); q.addColorStop(0, 'rgba(255,217,160,.13)'); q.addColorStop(1, 'rgba(255,217,160,0)'); x2.save(); x2.translate(x, 0); x2.scale(.42, 1.5); x2.translate(-x, -360); x2.fillStyle = q; x2.fillRect(x - 1400, 0, 2800, H); x2.restore(); }
}
function sombra(fonte, w, d, f = .50) { const k = cl(150 / w, .45, 2.2); x2.save(); x2.imageSmoothingQuality = 'high'; x2.filter = d ? `drop-shadow(0px 0px ${4 * k}px rgba(255,217,160,${f}))` : `drop-shadow(${5 * k}px ${13 * k}px ${13 * k}px rgba(74,44,16,.30))`; x2.drawImage(fonte, 0, 0, W, H); x2.restore(); }
function braja(t) { const u = t - E.bra, c = bra, w = lerp(116, 104, su(u / 1.2)); c.passo(16, true); const B = c.B, i = Math.round(B.length * .60), b = B[Math.min(B.length - 1, i)]; camera({ x: b.x + 4, y: b.y, z: 0, w, yaw: lerp(-.2, .1, su(u / 1.2)), pit: .04, dy: 120 }); c.r.render(c.s, cam); return w; }
function fotoInteira(zo, oy = 0, alfa = 1) { const k = K * W / WT * zo, im = IMG.inteira; x2.save(); x2.globalAlpha = alfa; x2.globalCompositeOperation = 'multiply'; x2.imageSmoothingQuality = 'high'; x2.drawImage(im, W / 2 - cx0 * k, H / 2 + DT - cy0 * k + oy, im.width * k, im.height * k); x2.restore(); }
function fotoBusto(im, u) { const w = 930 * (1 + .035 * u), h = w * im.height / im.width; x2.save(); x2.globalCompositeOperation = 'multiply'; x2.imageSmoothingQuality = 'high'; x2.drawImage(im, (W - w) / 2, 398 - (h - 1162) / 2, w, h); x2.restore(); }
// ---------- as oito guias de orixás e entidades: modelos do montador, montados em duas cenas que se revezam ----------
const MC = [];
function novaCena() { const cb = document.createElement('canvas'), cx = document.createElement('div'); cx.style.cssText = `width:${W}px;height:${H}px;position:absolute;left:0;top:0;visibility:hidden`; cx.append(cb); document.body.append(cx); const c = new Cena(cb, true, () => {}); c.leve = false; c.acorda = () => {}; c.quadro = () => {}; c.r.setPixelRatio(1); c.r.setSize(W * SS, H * SS, false); c.W = W; c.H = H; c.atual = -1; cb.addEventListener('webglcontextlost', () => manda('/log', 'erro: a placa de vídeo largou uma das cenas 3D (contexto perdido)')); return c; }
// cada exemplo de guia de Exu sai de src/exus.json: pad = contas que se repetem [id, mm, quantas]; ents = entremeios [posição de 0 (nuca) a 1 (centro), id, mm, conta de cada lado];
// centro = peça do meio; firma + nf = quantas firmas iguais; ping = pingentes por lugar (c centro, e/d ao lado, a/b mais acima, x/y no alto). A metade é espelhada.
function fazExu(x) {
  const d = vazio(); d.L = x.L || 120; d.esp = true; d.firma = x.firma || null; d.nf = x.nf || 1; d.fios = x.fios || 1; d.jeito = x.jeito || 't'; Object.assign(d.ping, x.ping || {});
  const hf = d.firma ? hFirma(d.firma) * d.nf : 0, cm = x.centro ? x.centro[1] || porId.get(x.centro[0]).mm || 10 : 0, meio = x.centro ? espessura(x.centro[0], cm) : 0, alvo = (d.L * 10 - hf - meio) / 2 - 6, es = (x.ents || []).map(e => ({ at: e[0] * alvo, id: e[1], mm: e[2] || porId.get(e[1]).mm || 10, lado: e[3] })).sort((a, b) => a.at - b.at);
  const l = []; let q = 0, pi = 0, pc = 0, ei = 0; const poe = (id, mm) => { l.push({ id, mm, n: 1 }); q += espessura(id, mm); };
  while (q < alvo) { if (ei < es.length && q >= es[ei].at) { const e = es[ei++]; if (e.lado) poe(e.lado, 6); poe(e.id, e.mm); if (e.lado) poe(e.lado, 6); continue; } const [id, mm, n] = x.pad[pi]; poe(id, mm); if (++pc >= n) { pc = 0; pi = (pi + 1) % x.pad.length; } }
  if (x.centro) l.push({ id: x.centro[0], mm: cm, n: 1 }); d.seq = l; return d;
}
function doCatalogo(fonte) { const mo = CATALOGO.entidades.flatMap(x => x.modelos).find(m => m.fonte === fonte), d = vazio(); d.L = mo.L || 120; d.seq = seqDe(mo); d.rep = !mo.esp && !mo.volta; d.esp = !!mo.esp; d.firma = mo.firma; d.fios = mo.fios || 1; d.jeito = mo.jeito || 't'; d.nf = mo.nf || 1; d.corda = mo.corda || null; Object.assign(d.ping, mo.ping); return d; }
async function poeModelo(c, k) {
  if (c.atual === k || EXUS[k].foto) return; c.monta(EXUS[k].real ? doCatalogo(EXUS[k].real) : fazExu(EXUS[k]), { seco: true });
  for (let i = 0; i < 600 && !c.B.length; i++) await new Promise(r => setTimeout(r, 25)); // espera a peça carregar, mesmo com o PC ocupado
  for (let i = 0; i < 70; i++) { c.passo(16, true); await new Promise(r => setTimeout(r, 25)); }
  // enquadra a peça inteira, com os pingentes: tudo entre y=570 e y=1550 da tela (o rodapé fica em 1584) e entre x=70 e x=1010
  let a = 1e9, b = -1e9, e = 1e9, f = -1e9; for (const p of c.B) { const q = (p.rr || 4) + 1; a = Math.min(a, p.x - q); b = Math.max(b, p.x + q); e = Math.min(e, p.y - q); f = Math.max(f, p.y + q); }
  c.g.updateMatrixWorld(true); const cx = new THREE.Box3(); for (const q of Object.values(c.pings)) if (q?.g) { cx.setFromObject(q.g); if (isFinite(cx.min.x)) { a = Math.min(a, cx.min.x); b = Math.max(b, cx.max.x); e = Math.min(e, cx.min.y); f = Math.max(f, cx.max.y); } }
  const es = Math.min(980 / (f - e), (W - 140) / (b - a)); c.alvo = { x: (a + b) / 2, y: (e + f) / 2 - (H / 2 + 105 - 1060) / es, w: W / es }; if (!isFinite(c.alvo.w) || !c.B.length) manda('/log', `erro: modelo ${k} sem enquadramento`); manda('/log', `modelo ${k} ${EXUS[k].nome} caixa x ${a.toFixed(0)}..${b.toFixed(0)} y ${e.toFixed(0)}..${f.toFixed(0)} largura ${c.alvo.w.toFixed(0)} pecas ${c.B.length}`); c.atual = k;
}
async function prepara(t) { if (!MC.length) MC.push(novaCena(), novaCena()); if (herois(t)) { if (t < TG) await poeModelo(MC[0], HEROI); return; } const j = extra(t); if (j >= 0) { await poeModelo(MC[j % 2], EXTRA[j]); return; } if (!noExu(t) && !(t >= TB - .1 && t < TB)) return; if (!MC.length) MC.push(novaCena(), novaCena()); const { k, u, prim } = onde(t); await poeModelo(MC[k % 2], k); if (!prim && u < .34) await poeModelo(MC[(k - 1) % 2], k - 1); }
function tira(k, u, mergulho = 0) { const c = MC[k % 2], a = c.alvo, w = a.w * Math.exp(-mergulho * 3.2) * (1.03 - .03 * su(u / DM)); for (let i = 0; i < 2; i++) c.passo(16, true); camera({ x: a.x, y: a.y, z: 0, w, yaw: lerp(-.12, .10, cl(u / (DM + .3))), pit: .04, dy: 105 * (1 - mergulho) }); c.r.render(c.s, cam); return w; }
// uma guia da lista: o modelo 3D ou, quando a peça tem foto nossa, a foto inteira
function peca(k, u, m = 0) { const x = EXUS[k]; if (!x.foto) { sombra(MC[k % 2].canvas, tira(k, u, m), 0); return; } const im = IMG[x.foto], e = Math.min(940 / im.width, 980 / im.height) / (Math.exp(-m * 3.2) * (1.03 - .03 * su(u / DM))), w = im.width * e, h = im.height * e; x2.save(); x2.globalCompositeOperation = 'multiply'; x2.imageSmoothingQuality = 'high'; x2.drawImage(im, W / 2 - w / 2, 1060 - h / 2, w, h); x2.restore(); }
function modelos(t) {
  const { k, u, prim, ult } = onde(t), cf = (q, v) => EXUS[q].fundo ? [EXUS[q].fundo, v] : 0, mel = cf(k, 1), tr = !prim && u < .30 ? su(u / .30) : 1;
  if (tr < 1) { fundo(0, cf(k - 1, 1)); peca(k - 1, DM + u); const x = lerp(-420, W + 420, tr); x2.save(); x2.beginPath(); x2.moveTo(-10, -10); x2.lineTo(x + 260, -10); x2.lineTo(x - 260, H + 10); x2.lineTo(-10, H + 10); x2.closePath(); x2.clip(); fundo(0, mel); peca(k, u); x2.restore();
    x2.save(); x2.strokeStyle = 'rgba(242,193,78,.85)'; x2.lineWidth = 7; x2.shadowColor = 'rgba(255,217,160,.9)'; x2.shadowBlur = 30; x2.beginPath(); x2.moveTo(x + 260, -10); x2.lineTo(x - 260, H + 10); x2.stroke(); x2.restore(); }
  else { fundo(0, mel); peca(k, u, ult ? su((t - TI1 + .5) / .5) : t < TA ? .018 * (1 - su(t / 3.2)) : 0); }
}
const CLAROES = [[19.0, '#a50f1c', .14, 1], [35.0, '#fffaf0', .133, 1, 1], [44.5, '#fffaf0', .133, .9, 1]]; // 19 s esconde a troca do mergulho; 35 e 44,5 s começam na batida
const clarao = T => { for (const x of [TB, TZ]) { const u = (T - x) / .14; if (u >= 0 && u < 1) { x2.save(); x2.globalAlpha = (1 - u) ** 1.5; x2.fillStyle = '#fffaf0'; x2.fillRect(0, 0, W, H); x2.restore(); } } };
const herois = T => (T >= TZ + TX5 && T < TF) || T >= TG; // a guia real em destaque: em "Personalize a sua" e no final
function zonaTxt(T) { bate(T, TZ + TX5 + .1, 99, 'Personalize a sua', 232 + 124 * .76, 124, TI(0)); bate(T, TZ + TX5 + .6, 99, 'com a orientação da sua casa', 430, 56, TX(0), { f: 'n' }); bate(T, TZ + TX5 + 1.1, 99, 'Enviada sem cruzamento ou consagração.', 492, 44, '#6b4a1f', { f: 'n' }); const q = (T - TZ - TX5) / .14; if (q >= 0 && q < 1) { x2.save(); x2.globalAlpha = (1 - q) ** 1.5; x2.fillStyle = '#fffaf0'; x2.fillRect(0, 0, W, H); x2.restore(); } }
function desenhaHeroi(T) {
  ESC_U.value = 0; s.environmentIntensity = 1; rimA.intensity = rimB.intensity = 0; const c = MC[0], a = c.alvo, fim = T >= TG, u = fim ? (T - TG) / (DUR - TG) : (T - TZ - TX5) / (TF - TZ - TX5), w = a.w / (fim ? .95 : 1) * (1.035 - .035 * su(u));
  if (fim) { fundo(0, 0); const im = IMG['padilha-limpa'], h = 1080 * (1 + .03 * su(u)), wf = h * im.width / im.height; x2.save(); x2.globalCompositeOperation = 'multiply'; x2.imageSmoothingQuality = 'high'; x2.drawImage(im, W / 2 - wf / 2, 960 - h / 2, wf, h); x2.restore(); } // no final, a foto real da peça, grande
  else { for (let i = 0; i < 2; i++) c.passo(16, true); fundo(0, 0); camera({ x: a.x, y: a.y, z: 0, w, yaw: lerp(-.10, .08, u), pit: .04, dy: 105 }); c.r.render(c.s, cam); sombra(c.canvas, w, 0); }
  if (fim) { textos(velho(T), 0); const q = (T - TG) / .14; if (q >= 0 && q < 1) { x2.save(); x2.globalAlpha = .9 * (1 - q) ** 1.5; x2.fillStyle = '#fffaf0'; x2.fillRect(0, 0, W, H); x2.restore(); } } else zonaTxt(T);
}
function desenha(T) {
  if (herois(T)) { desenhaHeroi(T); return; }
  { const j = extra(T); if (j >= 0) { ESC_U.value = 0; s.environmentIntensity = 1; rimA.intensity = rimB.intensity = 0; const c = MC[j % 2], a = c.alvo, u = (T - TZ) / (TX5 / 5) - j, w = a.w * (1.04 - .04 * su(u)); for (let i = 0; i < 2; i++) c.passo(16, true); fundo(0, 0); camera({ x: a.x, y: a.y, z: 0, w, yaw: lerp(-.10, .08, u), pit: .04, dy: 105 }); c.r.render(c.s, cam); sombra(c.canvas, w, 0); bate(T, TZ + .1, 99, 'E muitas outras', 232 + 190, Math.min(150, cabe('E muitas outras', 150, 's', 900)), TI(0)); rodape('as cores variam de casa para casa'); { const q = (T - TZ - j * TX5 / 5) / .1; if (q < 1) { x2.save(); x2.globalAlpha = .55 * (1 - q); x2.fillStyle = '#fffaf0'; x2.fillRect(0, 0, W, H); x2.restore(); } } return; } }
  if (noExu(T)) { ESC_U.value = 0; s.environmentIntensity = 1; rimA.intensity = rimB.intensity = 0; modelos(T); textosExu(T); clarao(T); return; }
  const t = velho(T), e = E, d = esc(t), noBra = t >= e.bra && t < 34, noMod = false; ESC_U.value = d; s.environmentIntensity = d ? .5 : 1; rimA.intensity = rimB.intensity = d ? 2.4 : 0;
  if (noMod) modelos(t); else fundo(d);
  if (noMod) { /* já desenhado */ }
  else if (noBra) sombra(bra.canvas, braja(t), 0);
  else if (t < 35) { const p = estado(t); guia(t, p); const c = t < 34 ? trilho(t, KS) : { x: 0, y: 0, w: WT * (1 - .03 * (t - 34)), yaw: 0, pit: 0, dy: DT }; camera(c); r.render(s, cam); sombra(gl, c.w, d, t >= 27 && t < 31 ? .75 : .50); }
  else if (t < 40) { const k = t < 36.6 ? 0 : t < 38.2 ? 1 : 2, a = [35, 36.6, 38.2][k], z = [36.6, 38.2, 40][k]; fotoBusto([IMG['d-mulambo'], IMG['d-dama'], IMG['d-setesaias']][k], (t - a) / (z - a)); }
  else fotoInteira(.94, -203);
  if (t >= 19.25 && t < 34) { const a = su((t - 19.25) / .2), q = x2.createLinearGradient(0, 500, 0, 800), c = d ? '26,8,12' : '255,253,246'; q.addColorStop(0, `rgba(${c},${.96 * a})`); q.addColorStop(1, `rgba(${c},0)`); x2.fillStyle = `rgba(${c},${.96 * a})`; x2.fillRect(0, 0, W, 500); x2.fillStyle = q; x2.fillRect(0, 500, W, 300); }
  for (const [x, cor, dur, mx, so] of CLAROES) { const u = Math.abs(t - x) / dur; if (u < 1 && !(so && t < x)) { x2.save(); x2.globalAlpha = mx * (1 - u) ** 1.5; x2.fillStyle = cor; x2.fillRect(0, 0, W, H); x2.restore(); } }
  textos(t, d);
  clarao(T);
  clarao(T);
}
// ---------- texto: entra em 4 quadros (1,12 → 1), sai em corte ----------
const F = (n, t) => `${t}px ${n === 's' ? 'Titulo' : 'Texto'}`, TX = d => d ? '#FFF6E6' : '#2A1810', TI = d => d ? '#F2C14E' : '#8E0B22';
const cabe = (txt, max = 220, n = 's', larg = 900) => { x2.font = F(n, 100); return Math.min(max, larg / Math.max(...txt.split('\n').map(l => x2.measureText(l).width)) * 100); };
function bate(t, a, z, txt, y, tam, cor, o = {}) { if (t < a || t >= z) return; const u = cl((t - a) / .133), e = lerp(1.12, 1, sai(u)); x2.save(); x2.globalAlpha = cl(u * 2.5); x2.translate(o.x ?? W / 2, y); x2.scale(e, e); x2.font = F(o.f || 's', tam); x2.fillStyle = cor; x2.textAlign = 'center'; x2.textBaseline = 'alphabetic'; txt.split('\n').forEach((l, i) => x2.fillText(l, 0, i * tam * 1.02)); x2.restore(); }
function tit(t, a, z, txt, d, max = 220) { const tam = cabe(txt, max), n = txt.split('\n').length, y = 232 + tam * .76; bate(t, a, z, txt, y, tam, TI(d)); return y + (n - 1) * tam * 1.02 + 122; }
const nomes = (t, L, z, y, d) => L.forEach(([a, txt], k) => bate(t, a, k + 1 < L.length ? L[k + 1][0] : z, txt, y, Math.min(90, cabe(txt, 90)), TX(d)));
function pilula(t, a, z, txt, y, d, tam = 46, cor = null) { if (t < a || t >= z) return; x2.save(); x2.font = F('n', tam); x2.globalAlpha = cl((t - a) / .2); x2.fillStyle = cor || (d ? '#F2C14E' : '#8a6534'); x2.textAlign = 'center'; x2.fillText(txt.toUpperCase().split('').join('\u200a'), W / 2, y); x2.restore(); }
function rodape(txt) { x2.save(); x2.font = F('n', 44); x2.textAlign = 'center'; const w = x2.measureText(txt).width + 56; x2.fillStyle = 'rgba(255,253,246,.90)'; x2.beginPath(); x2.roundRect(500 - w / 2, 1584, w, 68, 34); x2.fill(); x2.fillStyle = '#6b4a1f'; x2.fillText(txt, 500, 1632); x2.restore(); }
function textosExu(t) {
  if (!(t < TI1 && t >= TI1 - .45)) rodape('as cores variam de casa para casa');
  if (t < TA) { bate(t, -1, TA, 'Quem é a sua\nPombagira?', 326, 132, TI(0)); bate(t, 3, TA, 'Vê se ela está aqui', 540, 58, TX(0)); pilula(t, -1, TA, 'guias de Pombagira: alguns exemplos', 196, 0, 37); return; }
  const { k, a, ult } = onde(t), z = ult ? TI1 - .45 : a + DM, x = EXUS[k], cor = x.fundo ? '#FFF6E6' : null; if (ult && t >= z) return;
  pilula(t, -1, 999, 'guias de Pombagira: alguns exemplos', 196, 0, 37, x.fundo ? '#2A1208' : null);
  bate(t, a, z, x.nome, 232 + 190, Math.min(170, cabe(x.nome, 170, 's', 900)), cor || TI(0)); bate(t, a + .12, z, x.leg, 506, Math.min(48, cabe(x.leg, 48, 'n', 900)), x.fundo ? '#2A1208' : '#6b4a1f', { f: 'n' });
}
function textos(t, d) {
  const c = TT.c, A = id => c[id].a; let y;
  y = tit(t, 19.25, 21, 'Todas\nas cores', d, 170); y = tit(t, 21, 23, 'Tipo do\ncristal', d, 170);
  y = tit(t, 23, 25, 'Entremeios', d); nomes(t, [[23.35, '2, 4, 6, 8 ou mais'], [24.45, 'e muitos outros']], 25, y, d);
  y = tit(t, 25, 27, 'Firmas', d); nomes(t, [[25.35, '1, 3, 5, 7 ou mais'], [26.45, 'e muitas outras']], 27, y, d);
  y = tit(t, 27, 31, 'Pingentes', d); nomes(t, [[29.55, 'e muitos outros'], [30.2, 'e cabe mais de um']], 31, y, d);
  y = tit(t, 31, 34, 'Fios', d); nomes(t, [[31, 'Quantos você quiser']], 34, y, d); bate(t, 33.3, 34, 'Exemplo: Brajá de Pombagira com 3 Fios', y + 74, 44, TX(d), { f: 'n' });
  pilula(t, 19.25, 34, 'alguns exemplos', 196, d);
  if (t >= 35 && t < 40) { tit(t, 35, 40, 'Essas guias existem', 0, 118); const k = t < 36.6 ? 0 : t < 38.2 ? 1 : 2; bate(t, [35.15, 36.6, 38.2][k], [36.6, 38.2, 40][k], ['Maria Mulambo', 'Dama da Noite', 'Pombagira Sete Saias'][k] + ', feita à mão', 384, 42, TX(0), { f: 'n' });
    bate(t, 35.3, 40, 'A medida também pode mudar.', 1600, 42, TX(0), { f: 'n', x: 500 }); bate(t, 35.3, 40, 'Mudanças podem alterar valor e prazo.', 1646, 42, TX(0), { f: 'n', x: 500 }); }
  bate(t, 44.5, 99, 'Quem é a sua\nPombagira?', 236, 104, TX(0));
  const a = 48.0; bate(t, 46.8, a, 'Comenta aqui', 1575, 96, TI(0), { x: 500 });
  if (t >= a) { const k = quica((t - a) / .4), txt = VER === 'loja' ? 'Toca no link aqui embaixo' : 'WhatsApp (46) 92000-2084'; x2.save(); x2.translate(500, 1545); x2.scale(k, k); x2.fillStyle = '#8E0B22'; x2.beginPath(); x2.roundRect(-410, -58, 820, 116, 58); x2.fill(); x2.fillStyle = '#fff'; x2.font = F('n', 56); x2.textAlign = 'center'; x2.fillText(txt, 0, 20); x2.restore(); }
  if (VER !== 'loja') bate(t, a + .08, 99, 'contasdeijexa.com.br', 1644, 48, TX(0), { x: 500, f: 'n' });
}

async function monta() {
  const q = new URLSearchParams(location.search); VER = q.get('v') || 'loja'; TT = await fetch(`/tempo-${VER}.json`).then(r => r.json());
  carrega(await fetch(BASE + 'catalogo.json').then(r => r.json())); for (const [id, acab, cor] of [['x-leite', 'leite', [205, 16, 22]], ['x-iris', 'iris', [176, 8, 20]], ['x-prata', 'metal', [150, 153, 162]], ['x-verde', 'brilho', [18, 122, 48]]]) porId.set(id, { id, acab, cor, tipo: 'cristal', forma: 'facetada' }); for (const [id, alt, metal, w, h, nome] of [['pin-punhal-prata', 44, 'prateado', 246, 404, 'Punhal prateado'], ['pin-dente', 34, 'dourado', 110, 262, 'Dente'], ['pin-morcego', 24, 'prateado', 300, 170, 'Morcego prateado']]) porId.set(id, { id, tipo: 'pingente', nome, curto: nome, plural: nome, alt, metal, ax: .5, lg: alt * w / h }); usaFormas(FORMAS);
  for (const [n, f] of [['Titulo', 'DMSerifDisplay-Regular.ttf'], ['Texto', 'NunitoSans-800.ttf']]) { const w = new FontFace(n, `url(/fontes/${f})`); await w.load(); document.fonts.add(w); }
  IMG.inteira = await createImageBitmap(await fetch('/fotos/inteira.webp').then(r => r.blob())); for (const n of ['padilha', 'padilha-limpa', 'mulambo', 'navalha', 'd-figueira', 'd-cigana', 'd-mulambo', 'd-dama', 'd-setesaias']) IMG[n] = await createImageBitmap(await fetch(`/fotos/${n}.webp`).then(r => r.blob()));
  cv = document.createElement('canvas'); cv.width = W; cv.height = H; document.body.append(cv); x2 = cv.getContext('2d', { willReadFrequently: false });
  gl = document.createElement('canvas'); r = new THREE.WebGLRenderer({ canvas: gl, antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); r.setPixelRatio(1); r.setSize(W * SS, H * SS, false); r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.04; r.setClearColor(0xfffdf8, 0);
  s = new THREE.Scene(); s.environment = estudio(r); cam = new THREE.PerspectiveCamera(20, W / H, 5, 9000); luz = new THREE.DirectionalLight(0xfff4e0, 1.7); s.add(luz); rimA = new THREE.DirectionalLight(0xffd9a0, 0); rimA.position.set(-2, .2, .3); rimB = new THREE.DirectionalLight(0xffd9a0, 0); rimB.position.set(2, .2, .3); s.add(rimA, rimB); g = new THREE.Group(); s.add(g);
  eventos(); { const ft = id => ['foto', 'giro'].includes(porId.get(id).forma), ids = new Set([...E.P1.te, ...E.P1.tf].map(x => x[1]).filter(ft)); for (const i of ids) await pecaFoto(i); for (const i of new Set(['pin-chave-flor', 'pin-rosa-dourada', ...E.P1.tp.map(x => x[1])])) await pingente(i); }
  fazWarp(); K = LFIM / FOTO5.L; LA = LFIM; linha = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(FOTO5.p.filter((_, i) => i % 3 === 0).map(a => V((a[0] - cx0) * K, -(a[1] - cy0) * K, 0)), true), 1200, .5, 8, true), new THREE.MeshStandardMaterial({ color: 0xb98f45, roughness: .5, metalness: .4 })); g.add(linha);
  // o brajá de 7 fios, montado pelo próprio montador
  const cb = document.createElement('canvas'), cx = document.createElement('div'); cx.style.cssText = `width:${W}px;height:${H}px;position:absolute;left:0;top:0;visibility:hidden`; cx.append(cb); document.body.append(cx); bra = new Cena(cb, true, a => console.log('braja', a)); bra.leve = false; bra.acorda = () => {}; bra.quadro = () => {}; bra.r.setPixelRatio(1); bra.r.setSize(W * SS, H * SS, false); bra.W = W; bra.H = H;
  const mo = CATALOGO.entidades.find(x => x.slug === 'pombagira').modelos.find(m => m.fonte === 'braja-de-pombagira-com-3-fios'), d = vazio(); d.L = mo.L || 120; d.seq = seqDe(mo); d.rep = !mo.esp && !mo.volta; d.esp = !!mo.esp; d.firma = mo.firma; d.fios = mo.fios || 1; d.jeito = mo.jeito || 't'; d.nf = mo.nf || 1; d.corda = mo.corda || null; Object.assign(d.ping, mo.ping); bra.monta(d, { seco: true });
  for (let k = 0; k < 60; k++) { bra.passo(16, true); await new Promise(r => setTimeout(r, 30)); }
  eventos(); cameras();
}
// trechos rápidos: a imagem é a média de 7 instantes, como numa câmera
const rapido = T => { if (noExu(T)) { const { u, prim, ult } = onde(T); return ult && T >= TI1 - .5 ? 2 : !prim && u < .32; } if (T >= TZ && T < TF) return false; const t = velho(T); return E.rap.some(([a, z]) => t >= a - .02 && t <= z); };
const manda = (u, b) => fetch(u, { method: 'POST', body: b });
(async () => {
  try {
    await monta(); const q = new URLSearchParams(location.search), i = r.getContext(), dbg = i.getExtension('WEBGL_debug_renderer_info'); await manda('/log', 'placa: ' + (dbg ? i.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?') + ' eventos ' + JSON.stringify(E));
    if (q.get('q')) for (const t of q.get('q').split(',').map(Number)) { await prepara(t); desenha(t); desenha(t); const b = await new Promise(r => cv.toBlob(r, 'image/png')); await manda(`/png?n=${VER}-${t.toFixed(2)}`, b); }
    else { const n = Math.round(E.dur * 30), a = +(q.get('a') || 0), z = Math.min(n, +(q.get('z') || n)); const ac = new OffscreenCanvas(W, H).getContext('2d', { willReadFrequently: true });
      let fila = Promise.resolve(); for (let f = a; f < z; f++) { await prepara(f / 30); const rp = rapido(f / 30), sub = rp === 2 ? SUB * 2 : rp ? SUB : 1; for (let k = 0; k < sub; k++) { desenha(f / 30 + k / sub / 55); ac.globalAlpha = 1 / (k + 1); ac.drawImage(cv, 0, 0); } const dd = ac.getImageData(0, 0, W, H).data; await fila; fila = manda('/quadro', dd); if (f % 60 === 0) manda('/log', `quadro ${f}/${n}`); } await fila; }
  } catch (e) { await manda('/log', 'ERRO ' + (e.stack || e)); }
  await manda('/fim', 'x');
})();
addEventListener('error', e => manda('/log', 'ERRO ' + e.message));
