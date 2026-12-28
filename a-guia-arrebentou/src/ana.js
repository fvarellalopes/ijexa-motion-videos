// Ana: boneca de massinha da mesma família do João, com corpo, rosto, cabelo e roupa próprios. Medidas em mm, na escala da guia.
// Mesma interface do João: new Ana({ h, roupa }), ana.pose({...}), ana.rosto(ROSTOS.feliz), ana.cab, ana.B. Só usa `malha` do boneco.js.
// roupa: 'dia' (vestido azul-noite, cabelo cacheado) ou 'terreiro' (bata comprida azul-noite, saia e torço brancos). Troca com ana.veste('terreiro').
import * as THREE from 'three';
import { malha } from './boneco.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t;
const ss = (a, b, v) => { const u = cl((v - a) / (b - a)); return u * u * (3 - 2 * u); };
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; }, smax = (a, b, k) => -smin(-a, -b, k);
const elip = (x, y, z, a, b, c) => { const k0 = Math.hypot(x / a, y / b, z / c), k1 = Math.hypot(x / a / a, y / b / b, z / c / c); return k1 < 1e-9 ? -Math.min(a, b, c) : k0 * (k0 - 1) / k1; };
const caps = (x, y, z, A, B, ra, rb) => { const bx = B.x - A.x, by = B.y - A.y, bz = B.z - A.z, px = x - A.x, py = y - A.y, pz = z - A.z, t = cl((px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz || 1)); return Math.hypot(px - bx * t, py - by * t, pz - bz * t) - (ra + (rb - ra) * t); };

export const FUNDO = { dia: 0x4f8f84, terreiro: 0x34467a }; // verde do João no dia a dia; azul-noite no terreiro
export const COR = { pele: 0x8a5233, peleQuente: 0xb0563c, vestido: 0x0e2644, bata: 0x14365a, saia: 0xf3f1ec, torco: 0xf6f3ec, sapato: 0xb98a4e, sapatoBranco: 0xe9e4da, cabelo: 0x2a1710, ouro: 0xd8a93a };
export const MED = { chao: -836, ombro: V(120, -88, -42), l1: 156, l2: 146, cabeca: V(0, 206, -16), pivo: V(0, 66, -36), umbigo: -370, emenda: -522, barraDia: -742, barraBata: -655, barraSaia: -782 };

// ---------- corpo ----------
// y, meia largura, meia fundura: ombro estreito, cintura marcada de leve, saia que abre
const PERF = [[40, 90, 74], [-60, 110, 89], [-140, 120, 102], [-240, 117, 106], [-330, 136, 120], [-410, 154, 130], [-520, 174, 140], [-640, 194, 156], [-800, 218, 176]];
const perfil = y => { if (y >= PERF[0][0]) return [PERF[0][1], PERF[0][2]]; for (let i = 1; i < PERF.length; i++) if (y >= PERF[i][0]) { const a = PERF[i - 1], b = PERF[i], t = (y - a[0]) / (b[0] - a[0]), u = t * t * (3 - 2 * t) * .4 + t * .6; return [lerp(a[1], b[1], u), lerp(a[2], b[2], u)]; } const u = PERF[PERF.length - 1]; return [u[1], u[2]]; };
const OB = V(92, -72, -42), V0 = V(0, -70, -42), TA = V(0, 4, -42);
const casca = (x, y, z) => { const [a, b] = perfil(y), zz = z + 36, k0 = Math.hypot(x / a, zz / b), k1 = Math.hypot(x / a / a, zz / b / b), prega = 3.4 * Math.sin(Math.atan2(zz, x) * 11) * ss(-430, -660, y); return (k1 < 1e-9 ? -b : k0 * (k0 - 1) / k1 * .97) + prega; };
function tronco(x, y, z) { let d = casca(x, y, z); x = Math.abs(x); d = smax(d, y + 54, 70); d = smin(d, elip(x, y + 142, z - 20, 94, 60, 62), 44); d = smin(d, caps(x, y, z, V0, OB, 48, 44), 46); return smin(d, caps(x, y, z, TA, OB, 46, 32), 40); }
const gola = (x, y, z) => smax(Math.hypot(x * .94, z + 30) - 80 - Math.max(0, y + 10) * .3, (-y - 36 - .46 * (z + 20)) * .9, 40); // redonda e fechada; negativo = pele à mostra
const pescoco = (x, y, z) => caps(x, y, z, V(0, 6, -34), V(0, 120, -30), 45, 44);
const sino = (x, y, z, o) => { // manga até o cotovelo, que abre de leve na ponta
  const px = x - o.om.x, py = y - o.om.y, pz = z - o.om.z, d = o.dir, t = px * d.x + py * d.y + pz * d.z, u = cl(t / o.lm), q = Math.hypot(px - d.x * Math.max(0, t), py - d.y * Math.max(0, t), pz - d.z * Math.max(0, t)); return q - (43 + 13 * u * u); };
function pano(B) { return (x, y, z) => { let d = tronco(x, y, z); const o = B[x > 0 ? 1 : 0], m = sino(x, y, z, o) * .97, q = (x - o.fim.x) * o.dir.x + (y - o.fim.y) * o.dir.y + (z - o.fim.z) * o.dir.z, manga = smax(m, q, 8), rm = Math.hypot(m + 2, q + 3) - 6.5, g = gola(x, y, z), t0 = d; d = smax(d, -g, 6); d = smin(d, Math.hypot(t0 + 2, g) - 7, 5); return smin(smin(d, manga, 32), rm, 5); }; }
const barrado = (barra) => (x, y, z) => { const t = casca(x, y, z), b = barra - y; return smin(smax(t, b, 10), Math.hypot(t + 2, b + 5) - 7.5, 5); };
const saiaDia = barrado(MED.barraDia), bataBaixa = barrado(MED.barraBata); // a bata é comprida: o pingente nunca cai sobre a saia branca
const saiaBranca = (x, y, z) => { const t = casca(x, y, z) + 7, b = MED.barraSaia - y; return smin(smax(smax(t, b, 10), y + 600, 6), Math.hypot(t + 2, b + 5) - 7.5, 5); };
const pernas = (x, y, z) => caps(Math.abs(x), y, z, V(66, -680, -34), V(72, -800, -30), 47, 37);
const sapato = (x, y, z) => { const a = Math.abs(x) - 76; let d = elip(a, y + 812, z - 14, 46, 38, 86); d = smin(d, elip(a, y + 804, z + 34, 40, 40, 42), 22); d = smax(d, -elip(a, y + 778, z - 2, 33, 34, 56), 7); return smax(d, MED.chao - y, 10); };
// pele do corpo: colo, pescoço, braços e mãos
function pele(B) { return (x, y, z) => { let d = 1e3; if (Math.abs(x) < 160 && y > -190) d = smin(smax(tronco(x, y, z) + 7, -y - (z < -38 ? 4 : 160), 10), pescoco(x, y, z), 22); const um = o => smin(smin(caps(x, y, z, o.om, o.cot, 32, 31), caps(x, y, z, o.cot, o.pul, 32, 24.5), 16), mao(o, x, y, z), 18), a = Math.abs(x) < 150 ? Math.min(um(B[0]), um(B[1])) : um(B[x > 0 ? 1 : 0]); return Math.min(d, a); }; }
function mao(o, x, y, z) { // a mão do João, mais fina
  const dx = x - o.pul.x, dy = y - o.pul.y, dz = z - o.pul.z; if (dx * dx + dy * dy + dz * dz > 22500) return Math.sqrt(dx * dx + dy * dy + dz * dz) - 125;
  const X = o.X, Y = o.Y, Z = o.Z, px = (dx * X.x + dy * X.y + dz * X.z) * o.s, py = dx * Y.x + dy * Y.y + dz * Y.z, pz = dx * Z.x + dy * Z.y + dz * Z.z;
  let d = elip(px, py - 34, pz, 34, 40, 20); for (const D of o.dedos) d = smin(d, Math.min(caps(px, py, pz, D[0], D[1], D[3], D[3]), caps(px, py, pz, D[1], D[2], D[3], D[3] * .88)), 6); return smin(d, Math.min(caps(px, py, pz, o.pol[0], o.pol[1], 12.8, 11), caps(px, py, pz, o.pol[1], o.pol[2], 11, 9.6)), 9);   // polegar inteiro, com duas falanges
}
// ---------- cabeça (coordenadas próprias): maçã do rosto alta, queixo menor, nariz curto ----------
export function cabeca(x, y, z) { const a = Math.abs(x); let d = elip(x, y - 18, z, 155, 160, 152); d = smin(d, elip(a - 52, y + 54, z - 36, 84, 80, 96), 70); d = smin(d, elip(x, y + 116, z - 62, 52, 48, 62), 56);
  d = smin(d, elip(a, y + 30, z - 150, 18, 17, 25), 18); d = smin(d, elip(a - 16, y + 36, z - 143, 13, 11, 15), 8); let o = elip(a - 160, y + 14, z + 4, 17, 32, 23); o = smax(o, -elip(a - 176, y + 14, z - 5, 9, 19, 13), 8); return smin(d, o, 12); }
const raio = d => { let r = 230; for (let i = 0; i < 40; i++) { const v = cabeca(d.x * r, d.y * r, d.z * r); if (v < .3) break; r -= v * .9; } return r; };
// cabelo do dia: capa com risca de lado e cachos em mola, até a altura do queixo. Não encosta na guia.
const RISCA = 46;
const testa = (x, z) => { const a = Math.atan2(Math.abs(x), z), u = (x - RISCA) / 150; return 104 - 62 * Math.min(1, u * u) * ss(1.3, .5, a) - 175 * ss(.95, 1.75, a) - 20 * ss(1.9, 2.8, a); };
const capa = (x, y, z) => { const d = elip(x, y - 22, z + 6, 170, 168, 166), risca = 9 * Math.exp(-(((x - RISCA) / 9) ** 2)) * ss(-20, 60, y) * ss(-90, 0, z); return smax(d + risca, testa(x, z) - y, 16); };
const nasce = (a, t, fol) => { const d = V(Math.sin(t) * Math.sin(a), Math.cos(t), Math.sin(t) * Math.cos(a)); return d.multiplyScalar(raio(d) + fol); };
// um cacho: acompanha a cabeça de (a0, t0) até (a1, t1) (giro em volta e descida a partir do topo) e depois cai solto
function mola(a0, t0, a1, t1, cai, r0, fol, gira, s) {
  const cam = []; for (let i = 0; i <= 5; i++) { const u = i / 5; cam.push(nasce(lerp(a0, a1, u), lerp(t0, t1, u), fol + 10 * Math.sin(u * Math.PI))); } const f = cam[5], fora = V(f.x, 0, f.z).normalize(); if (cai > 0) cam.push(f.clone().addScaledVector(fora, 7).add(V(0, -cai * .5, 0)), f.clone().addScaledVector(fora, 2).add(V(0, -cai, 0)));
  const eixo = new THREE.CatmullRomCurve3(cam), vol = eixo.getLength() / (r0 * 3.1), n = Math.round(vol * 9), pts = [];
  for (let i = 0; i <= n; i++) { const u = i / n, p = eixo.getPointAt(u), tg = eixo.getTangentAt(u), rad = p.clone().setY(p.y * .7).normalize(), lado = V().crossVectors(tg, rad).normalize(), cima = V().crossVectors(lado, tg), a = gira + u * vol * Math.PI * 2 * s, r = r0 * (.45 + .55 * Math.sin(Math.min(1, u * 3) * Math.PI / 2)) * (1 - .3 * u); p.addScaledVector(lado, Math.cos(a) * r).addScaledVector(cima, Math.sin(a) * r * .7); pts.push(p); }
  const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n * 3, 1, 8, false), pos = g.attributes.position, nn = g.attributes.normal, m = n * 3; // tubo que afina na ponta
  for (let i = 0; i <= m; i++) { const u = i / m, e = r0 * 1.02 * (.75 + .25 * Math.sin(u * Math.PI)) * Math.sqrt(Math.max(.02, 1 - ((u - .5) / .5) ** 8)); for (let j = 0; j <= 8; j++) { const k = i * 9 + j; pos.setXYZ(k, pos.getX(k) + nn.getX(k) * (e - 1), pos.getY(k) + nn.getY(k) * (e - 1), pos.getZ(k) + nn.getZ(k) * (e - 1)); } } return g; }
function junta(gs) { let nv = 0, ni = 0; for (const g of gs) { nv += g.attributes.position.count; ni += g.index.count; } const P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), I = new Uint32Array(ni); let a = 0, b = 0; for (const g of gs) { P.set(g.attributes.position.array, a * 3); N.set(g.attributes.normal.array, a * 3); const ix = g.index.array; for (let i = 0; i < ix.length; i++) I[b + i] = ix[i] + a; a += g.attributes.position.count; b += ix.length; g.dispose(); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setIndex(new THREE.BufferAttribute(I, 1)); return g; }
// torço branco do terreiro: pano franzido que sai de um nó baixo na frente e dá a volta na cabeça
const torco = (x, y, z) => { const az = Math.atan2(Math.abs(x), z), lim = 80 - 72 * ss(.55, 1.7, az) - 52 * ss(1.9, 2.8, az), px = az * 150, py = y - 104, rho = Math.hypot(px, py), fi = Math.atan2(py, px + 6), franze = Math.abs(Math.sin(4.4 * fi * (1 + rho / 52) + .6)) ** 1.15 * ss(6, 50, rho);
  let d = elip(x, y - 22, z + 6, 165, 166, 162) - 7 * franze - 2; d = smax(d, lim - y, 14); d = smin(d, Math.hypot(d + 6, lim - y + 10) - 12, 8); const no = elip(x, y - 106, z - 140, 27, 31, 23) - 2.4 * Math.abs(Math.sin((x + y * .35) * .13)); return smin(d, no, 5); };

// corpo em que a guia cai: a própria Ana (a roupa não muda o caimento)
export function corpoDaGuia() {
  const sd = (x, y, z) => Math.min(tronco(x, y, z), pescoco(x, y, z)) - 1, memo = new Map();
  const fr = (x, y) => { const k = Math.round(Math.abs(x)) + '/' + Math.round(y); if (memo.has(k)) return memo.get(k); let z = 260; for (let i = 0; i < 80 && z > -60; i++) { const d = sd(Math.abs(x), y, z); if (d < .3) break; z -= Math.max(.5, d * .8); } memo.set(k, z); return z; };
  return { g: 'ana', sd: (x, y, z) => sd(Math.abs(x), y, z), fr, guarda: new Map(), m: { y0: MED.chao }, pos: new Int16Array(9), tom: new Uint8Array(9), idx: new Uint16Array([0, 1, 2]) };
}

// dois fios crus, soltos ao lado da firma: preto sumiria no azul da roupa. Entra no lugar do fazFios() do filme
export function fazFios() { const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0xf2e6cc, roughness: .8 });
  [[-22, -168], [20, -148]].forEach(([x, y], i) => { const cu = new THREE.CatmullRomCurve3([V(0, 0, 0), V(x * .3, 9 - i * 2, 9), V(x * .8, y * .3, 11 - i), V(x + (i ? 8 : -8), y * .68, 8 + i), V(x + (i ? -5 : 7), y, 6)]); const t = new THREE.Mesh(new THREE.TubeGeometry(cu, 40, 1.7, 8, false), m); t.castShadow = true; g.add(t); }); return g; }

const C = Object.fromEntries(Object.entries(COR).map(([k, v]) => [k, new THREE.Color(v)]));
export class Ana {
  constructor(op = {}) {
    this.h = op.h || 6; this.roupa = op.roupa || 'dia'; this.tom = op.tom ? new THREE.Color(op.tom) : null; /* tom: troca a cor do vestido e da bata */ const g = this.g = new THREE.Group();
    const mat = (r, o = {}) => new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: r, metalness: 0, envMapIntensity: .55, ...o });
    this.mPele = mat(.52, { sheen: .35, sheenRoughness: .5, sheenColor: new THREE.Color(0xff9a66), clearcoat: .12, clearcoatRoughness: .55 }); this.mPano = mat(.92, { sheen: .35, sheenRoughness: .7, sheenColor: new THREE.Color(0x5f8fc4), envMapIntensity: .4 }); this.mBranco = mat(.9, { sheen: .3, sheenRoughness: .8, sheenColor: new THREE.Color(0xffffff) });
    const mCab = new THREE.MeshPhysicalMaterial({ color: COR.cabelo, roughness: .62, envMapIntensity: .5, sheen: .5, sheenRoughness: .5, sheenColor: new THREE.Color(0x8a5234) }), mOuro = new THREE.MeshStandardMaterial({ color: COR.ouro, metalness: 1, roughness: .28 });
    const novo = (geo, m) => { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; return o; }, cor = k => t => t.copy(C[k]);
    this.camisa = novo(new THREE.BufferGeometry(), this.mPano); this.pele = novo(new THREE.BufferGeometry(), this.mPele); g.add(this.camisa, this.pele);
    // da cintura para baixo não muda com a pose
    const E = MED.emenda, dia = this.gDia = new THREE.Group(), ter = this.gTer = new THREE.Group(), pes = corS => novo(malha(sapato, [-150, -850, -110], [150, -745, 125], 5, cor(corS), pernas), mat(.5));
    dia.add(novo(malha(saiaDia, [-260, MED.barraDia - 24, -240], [260, E + 8, 200], 5, t => t.copy(this.tom || C.vestido), 1), this.mPano), novo(malha(pernas, [-150, -830, -110], [150, -690, 60], 5, cor('pele'), saiaDia), this.mPele), pes('sapato'));
    ter.add(novo(malha(bataBaixa, [-260, MED.barraBata - 24, -240], [260, E + 8, 200], 5, t => t.copy(this.tom || C.bata), 1), this.mPano), novo(malha(saiaBranca, [-275, MED.barraSaia - 24, -260], [275, -590, 215], 5, cor('saia'), 1), this.mBranco), pes('sapatoBranco')); g.add(dia, ter);
    // cabeça
    const K = this.cab = new THREE.Group(), D = this.dentro = new THREE.Group(); K.position.copy(MED.pivo); D.position.copy(MED.cabeca).sub(MED.pivo); D.scale.setScalar(.95); K.add(D); g.add(K);
    const geo = malha(cabeca, [-205, -190, -170], [205, 195, 200], 5, (t, x, y, z) => { t.copy(C.pele); t.lerp(C.peleQuente, .55 * Math.exp(-(((Math.abs(x) - 88) / 36) ** 2 + ((y + 44) / 27) ** 2)) * (z > 40 ? 1 : 0) + .3 * Math.exp(-((x / 26) ** 2 + ((y + 33) / 20) ** 2)) * (z > 120 ? 1 : 0)); });
    D.add(novo(geo, this.mPele));
    const cb = this.gCabelo = new THREE.Group(); cb.add(novo(malha(capa, [-190, -190, -190], [190, 205, 185], 5, t => t.setRGB(1, 1, 1), 1), new THREE.MeshPhysicalMaterial({ ...{ vertexColors: true }, color: 0x1c0f0a, roughness: .9, envMapIntensity: .2 })), novo(this.cachos(), mCab)); D.add(cb);
    const tc = this.gTorco = new THREE.Group(); tc.add(novo(this.cachos(true), mCab), novo(malha(torco, [-200, -110, -195], [200, 215, 190], 5, cor('torco'), 1), this.mBranco)); D.add(tc);
    for (const k of [-1, 1]) { const b = novo(new THREE.TorusGeometry(19, 3.4, 10, 40), mOuro); b.position.set(k * 166, -66, 12); b.rotation.y = Math.PI / 2 - k * .75; D.add(b); }
    // rosto desenhado por cima da massa, projetado de frente (mesma técnica do João)
    const q = this.tela = document.createElement('canvas'); q.width = q.height = 1024; this.x = q.getContext('2d'); this.tex = new THREE.CanvasTexture(q); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 8;
    { const p = geo.attributes.position, n = geo.attributes.normal, ix = geo.index.array, fica = [], uv = new Float32Array(p.count * 2), pp = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { uv[i * 2] = p.getX(i) / 300 + .5; uv[i * 2 + 1] = (p.getY(i) + 20) / 300 + .5; for (let c = 0; c < 3; c++) pp[i * 3 + c] = p.array[i * 3 + c] + n.array[i * 3 + c] * .9; } for (let i = 0; i < ix.length; i += 3) if ([0, 1, 2].every(c => n.getZ(ix[i + c]) > .12 && p.getZ(ix[i + c]) > 20)) fica.push(ix[i], ix[i + 1], ix[i + 2]);
      const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); gg.setAttribute('normal', n); gg.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); gg.setIndex(fica); this.cara = new THREE.Mesh(gg, new THREE.MeshPhysicalMaterial({ map: this.tex, transparent: true, roughness: .75, metalness: 0, envMapIntensity: .3, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); this.cara.receiveShadow = true; D.add(this.cara); }
    this.rosto(ROSTOS.neutro); this.veste(this.roupa); }
  // troca de roupa: refaz só o tronco
  veste(r) { this.roupa = r; const d = r !== 'terreiro'; this.gDia.visible = this.gCabelo.visible = d; this.gTer.visible = this.gTorco.visible = !d; this.pose(this.ultima || {}); }
  cachos(nuca) { let s = 17; const al = () => (s = (s * 16807) % 2147483647) / 2147483647, gs = [], R0 = .30, poe = (a0, t0, a1, t1, cai, r, fol) => gs.push(mola(a0, t0, a1, t1, cai, r * (.84 + al() * .34), fol + al() * 7 - 3, al() * 6.3, al() > .5 ? 1 : -1));
    if (nuca) { for (let i = 0; i < 11; i++) { const a = 1.85 + i / 10 * (Math.PI * 2 - 3.7); poe(a, 1.74, a, 2.02, 30 + al() * 14, 13, 0); } return junta(gs); } // o que aparece por baixo do torço
    for (let i = 0; i < 19; i++) { const a = 1.12 + i / 18 * (Math.PI * 2 - 2.24) + (al() - .5) * .08; poe(a, 1.25, a, 1.62, 92 + al() * 22, 15, 14); } // camada de baixo, até o queixo
    for (let i = 0; i < 17; i++) { const a = 1.0 + (i + .5) / 17 * (Math.PI * 2 - 2.0) + (al() - .5) * .1; poe(a, .72, a, 1.38, 52 + al() * 26, 16, 24); } // do meio
    for (let i = 0; i < 15; i++) { const a = .8 + (i + .5) / 15 * (Math.PI * 2 - 1.6); poe(R0 + (a - R0) * .8, .10, a, .98, 0, 16, 15); } poe(.4, .30, 3.5, .22, 0, 15, 20); // de cima
    for (const [a1, t0, t1, cai, fol] of [[-1.16, .60, 1.46, 74, 13], [-1.32, .46, 1.34, 66, 22], [-1.3, .30, 1.12, 40, 15], [-1.5, .12, .95, 0, 18]]) poe(R0, t0, a1, t1, cai, 14.5, fol); // franja que atravessa a testa, da risca para o lado
    for (const [a1, t0, t1, cai, fol] of [[1.2, .62, 1.46, 74, 13], [1.36, .44, 1.32, 64, 21], [1.2, .28, 1.05, 36, 14]]) poe(R0 + .08, t0, a1, t1, cai, 14.5, fol);
    return junta(gs); }
  pose(p = {}) {
    this.ultima = p; const B = [-1, 1].map(s => { const q = (s < 0 ? p.e : p.d) || {}, om = MED.ombro.clone(); om.x *= s; if (q.sobe) om.y += q.sobe; const { l1, l2 } = MED, alvo = q.mao || V(s * 226, -372, 12), d = alvo.clone().sub(om), n = Math.min(d.length(), l1 + l2 - 1), dir = d.normalize(), a = (l1 * l1 - l2 * l2 + n * n) / (2 * n), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)), dica = q.cot || V(s * .8, -.5, -.45), per = dica.clone().addScaledVector(dir, -dica.dot(dir)).normalize(), cot = om.clone().addScaledVector(dir, a).addScaledVector(per, h), pul = om.clone().addScaledVector(dir, n);
      const Y = q.dedos ? q.dedos.clone().normalize() : pul.clone().sub(cot).normalize(), pal = (q.palma || V(-s * .8, 0, -.35)).clone(); pal.addScaledVector(Y, -pal.dot(Y)).normalize(); const Z = pal, X = V().crossVectors(Y, Z), f = q.fecha ?? .08, dedos = [-24.5, -8.6, 7.8, 23.5].map((x, i) => { const L = [26, 31, 32, 27][i] * (q.longo ?? 1), lq = q.leque ?? 0, b = V(x, 58, 1), a1 = .15 + f * 1.1, a2 = a1 + .2 + f * 1.35, m = b.clone().add(V(x * (.08 + lq), Math.cos(a1) * L * .8, Math.sin(a1) * L * .8)); return [b, m, m.clone().add(V(x * lq, Math.cos(a2) * L * .75, Math.sin(a2) * L * .75)), 9.8 - lq * 3]; });
      const lado = q.lado ?? -s, pol = [V(27 * lado, 20, 5), V((52 - 20 * f) * lado, 45 + 3 * f, 9 + 23 * f), V((63 - 47 * f) * lado, 69 - 6 * f, 11 + 34 * f)], dirS = cot.clone().sub(om).normalize(), lm = l1 * .9; return { s: 1, om, cot, pul, dir: dirS, lm, fim: om.clone().addScaledVector(dirS, lm), X, Y, Z, dedos, pol }; });
    this.B = B; const xs = [], ys = [], zs = []; for (const o of B) for (const v of [o.om, o.cot, o.pul]) { xs.push(v.x); ys.push(v.y); zs.push(v.z); } const mx = Math.max(...xs.map(Math.abs)) + 125, h = p.h || this.h, ter = this.roupa === 'terreiro', fc = pano(B), fp = pele(B);
    for (const m of [this.camisa, this.pele]) m.geometry.dispose();
    this.camisa.geometry = malha(fc, [-mx, MED.emenda, -235], [mx, Math.max(60, ...B.map(o => Math.max(o.om.y, o.fim.y) + 90)), Math.max(135, ...B.map(o => o.fim.z + 90))], h, t => t.copy(this.tom || (ter ? C.bata : C.vestido)), fp);
    this.pele.geometry = malha(fp, [-mx - 20, Math.min(...ys, -190) - 130, Math.min(...zs, -110) - 90], [mx + 20, Math.max(...ys, 40) + 130, Math.max(...zs, 60) + 130], h * .85, t => t.copy(C.pele), fc);
    const r = p.cab || [0, 0, 0]; this.cab.rotation.set(r[0], r[1], r[2]); }
  // rosto próprio: olho amendoado com cílios, sobrancelha fina, lábios cheios e uma pinta
  rosto(e) {
    const x = this.x, S = 1024 / 300; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, 1024, 1024); x.setTransform(S, 0, 0, S, 512, 512 - 20 * S); x.lineCap = x.lineJoin = 'round'; const TR = '#1f0f0a', LB = '#9d463f', LE = '#7c2c2c';
    for (const s of [-1, 1]) { const k = s < 0 ? 0 : 1, cx = s * 54, cy = -8, ab = Math.min(1, e.abre); x.save(); x.translate(cx, cy); x.scale(s * .95, .95); // daqui em diante, x cresce para fora do rosto
      const rx = 28, up = 31, dn = 25, topo = -up + (1 - ab) * (up + dn) * .86, cai = 3 - 5 * e.inc[k], y0 = topo + 9 - cai, y1 = topo + 9 + cai, arco = topo - 7, olho = () => { x.beginPath(); x.moveTo(-rx, 5); x.bezierCurveTo(-rx + 3, -up * 1.05, rx * .62, -up * 1.32, rx + 3, -6); x.bezierCurveTo(rx - 2, dn * 1.02, -rx * .5, dn * 1.22, -rx, 5); x.closePath(); };
      if (ab > .14) { x.save(); olho(); x.clip(); x.fillStyle = '#fff8ee'; x.fillRect(-40, -45, 80, 90); const ix = e.olhar[0] * 9 * s - 1, iy = e.olhar[1] * 11 - 1, g = x.createRadialGradient(ix, iy + 7, 2, ix, iy, 23); g.addColorStop(0, '#8a4a22'); g.addColorStop(.75, '#4a2612'); g.addColorStop(1, '#1f0f08'); x.fillStyle = g; x.beginPath(); x.ellipse(ix, iy, 20, 23, 0, 0, 7); x.fill(); x.fillStyle = '#0d0604'; x.beginPath(); x.ellipse(ix, iy, 9.8, 11.6, 0, 0, 7); x.fill();
        x.fillStyle = 'rgba(60,25,10,.26)'; x.beginPath(); x.ellipse(0, topo + 4, 32, 8, 0, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.ellipse(ix + 6 * s, iy - 8, 5.6, 6.6, 0, 0, 7); x.fill(); x.globalAlpha = .75; x.beginPath(); x.arc(ix - 6 * s, iy + 9, 2.6, 0, 7); x.fill(); x.globalAlpha = 1;
        if (ab < 1) { x.fillStyle = '#86482f'; x.beginPath(); x.moveTo(-42, -60); x.lineTo(42, -60); x.lineTo(42, y1); x.quadraticCurveTo(0, arco, -42, y0); x.fill(); } x.restore();
        // linha dos cílios e três cílios no canto de fora
        x.strokeStyle = TR; x.lineWidth = 5; x.beginPath(); const des = topo + up; if (ab > .9) { x.moveTo(-rx, 4); x.bezierCurveTo(-rx + 3, -up * 1.05, rx * .62, -up * 1.32, rx + 3, -6); } else { x.save(); x.scale(1.09, 1.09); olho(); x.scale(1 / 1.09, 1 / 1.09); x.clip(); x.beginPath(); x.moveTo(-42, y0); x.quadraticCurveTo(0, arco, 42, y1); x.stroke(); x.restore(); x.beginPath(); } x.stroke(); x.lineWidth = 3.4; for (const [a, b, c, d] of [[28, -10, 37, -16], [23, -19, 31, -27]]) { const q = ab > .9 ? 0 : Math.max(0, y1 - 1 - b) - (28 - a) * .3; x.beginPath(); x.moveTo(a, b + q); x.lineTo(c, d + q * 1.1); x.stroke(); } }
      else { const v = e.alegre ? -1 : 1; x.strokeStyle = TR; x.lineWidth = 5.6; x.beginPath(); x.moveTo(-25, 3 - 4 * v); x.quadraticCurveTo(2, 4 + 17 * v, 28, 1 - 4 * v); x.stroke(); x.lineWidth = 3.4; for (const [a, b, c, d] of [[25, 4, 34, 9], [17, 9, 24, 17]]) { x.beginPath(); x.moveTo(a, v > 0 ? b : b - 14); x.lineTo(c, v > 0 ? d : d - 14); x.stroke(); } }
      const by = -58 - e.sob[k] * 13, inc = e.inc[k] * 13; x.fillStyle = '#2a1710'; x.beginPath(); x.moveTo(-27, by + inc + 3); x.quadraticCurveTo(6, by - 17, 33, by - inc + 3); x.quadraticCurveTo(6, by - 7, -26, by + inc + 9); x.quadraticCurveTo(-31, by + inc + 6, -27, by + inc + 3); x.fill(); x.restore(); }
    x.fillStyle = 'rgba(40,18,10,.85)'; x.beginPath(); x.arc(47, 66, 3.1, 0, 7); x.fill(); // pinta, só da Ana
    const my = 78, b = e.boca; // boca
    if (e.oh > .05) { const w = 9 + 6 * e.oh, h = 4 + 12 * e.oh; x.fillStyle = LB; x.beginPath(); x.ellipse(0, my + 2, w + 6, h + 6, 0, 0, 7); x.fill(); x.fillStyle = '#4a1714'; x.beginPath(); x.ellipse(0, my + 2, w, h, 0, 0, 7); x.fill(); x.save(); x.clip(); x.fillStyle = '#c2584e'; x.beginPath(); x.ellipse(0, my + 14 * e.oh + 5, 10, 7, 0, 0, 7); x.fill(); x.restore(); }
    else if (b > .7) { const l = 43 * b, f = 39 * b, forma = (g, q) => { x.beginPath(); x.moveTo(-l - g, my - 9); x.quadraticCurveTo(-l * .35, my + 1 - q * 1.5, -5, my - 2 - q); x.quadraticCurveTo(0, my - q * .4, 5, my - 2 - q); x.quadraticCurveTo(l * .35, my + 1 - q * 1.5, l + g, my - 9); x.bezierCurveTo(l * .8, my + f + q * 1.6, -l * .8, my + f + q * 1.6, -l - g, my - 9); x.closePath(); }; x.fillStyle = LB; forma(4, 6); x.fill(); x.fillStyle = '#4a1714'; forma(-1, 0); x.fill(); x.save(); x.clip(); x.fillStyle = '#fffaf2'; x.beginPath(); x.moveTo(-l, my - 16); x.lineTo(l, my - 16); x.lineTo(l * .9, my); x.quadraticCurveTo(0, my + 10, -l * .9, my); x.fill(); x.fillStyle = '#c2584e'; x.beginPath(); x.ellipse(0, my + 26, 19, 9, 0, 0, 7); x.fill(); x.restore(); }
    else { const l = 23 + 8 * Math.max(0, b), c0 = my - b * 7, t = (e.torta || 0) * 5, m = my + b * 9; x.fillStyle = LB; x.beginPath(); x.moveTo(-l, c0 + t); x.quadraticCurveTo(-l * .45, m - 9, -5, m - 8.5); x.quadraticCurveTo(0, m - 6, 5, m - 8.5); x.quadraticCurveTo(l * .45, m - 9, l, c0 - t); x.quadraticCurveTo(l * .5, m + 15, 0, m + 15.5); x.quadraticCurveTo(-l * .5, m + 15, -l, c0 + t); x.fill(); x.strokeStyle = LE; x.lineWidth = 3.4; x.beginPath(); x.moveTo(-l - 2, c0 + t - (b > .1 ? 1 : -1)); x.quadraticCurveTo(0, my + b * 20, l + 2, c0 - t - (b > .1 ? 1 : -1)); x.stroke(); }
    this.tex.needsUpdate = true; }
}
const R = o => ({ olhar: [0, 0], abre: .92, sob: [0, 0], inc: [0, 0], boca: .4, oh: 0, torta: 0, alegre: 0, ...o });
export const ROSTOS = { neutro: R({}), curioso: R({ olhar: [0, .55], abre: 1, sob: [.8, .8], oh: .45 }), duvida: R({ olhar: [.5, -.35], abre: .88, sob: [1, .1], inc: [-.45, .15], boca: -.04, torta: .9 }), pensando: R({ olhar: [0, .95], abre: .8, sob: [.25, .25], inc: [-.3, -.3], boca: .24 }), feliz: R({ abre: .96, sob: [.7, .7], boca: 1 }), sereno: R({ abre: 0, boca: .55, sob: [.15, .15] }) };
