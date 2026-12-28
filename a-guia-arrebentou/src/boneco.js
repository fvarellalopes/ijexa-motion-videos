// João: boneco de massinha. Cada peça é um volume (função de distância) e as partes se fundem com curva macia.
// O corpo é malhado de novo a cada pose: ombro, manga e braço nunca mostram junta. Medidas em mm, na escala da guia.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t;
const ss = (a, b, v) => { const u = cl((v - a) / (b - a)); return u * u * (3 - 2 * u); };
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; }, smax = (a, b, k) => -smin(-a, -b, k);
const elip = (x, y, z, a, b, c) => { const k0 = Math.hypot(x / a, y / b, z / c), k1 = Math.hypot(x / a / a, y / b / b, z / c / c); return k1 < 1e-9 ? -Math.min(a, b, c) : k0 * (k0 - 1) / k1; };
const caps = (x, y, z, A, B, ra, rb) => { const bx = B.x - A.x, by = B.y - A.y, bz = B.z - A.z, px = x - A.x, py = y - A.y, pz = z - A.z, t = cl((px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz || 1)); return Math.hypot(px - bx * t, py - by * t, pz - bz * t) - (ra + (rb - ra) * t); };

export const COR = { pele: 0x7d4c32, peleQuente: 0x9c5438, camisa: 0xf7faff, barra: 0xf0e8d8, calca: 0xf3f4f6, sapato: 0x8a5a34, cabelo: 0x1c1411, boca: 0x4a1714 };
export const MED = { chao: -836, ombro: V(136, -84, -42), l1: 160, l2: 146, cabeca: V(0, 220, -14), pivo: V(0, 66, -36), barra: -512, umbigo: -372 };

// ---------- volumes ----------
const PERF = [[40, 100, 74], [-60, 124, 86], [-150, 143, 101], [-260, 157, 116], [-380, 168, 126], [-520, 179, 131]]; // y, meia largura, meia fundura
const perfil = y => { if (y >= PERF[0][0]) return [PERF[0][1], PERF[0][2]]; for (let i = 1; i < PERF.length; i++) if (y >= PERF[i][0]) { const a = PERF[i - 1], b = PERF[i], u = ss(a[0], b[0], y) * .4 + (y - a[0]) / (b[0] - a[0]) * .6; return [lerp(a[1], b[1], u), lerp(a[2], b[2], u)]; } const u = PERF[PERF.length - 1]; return [u[1], u[2]]; };
const OA = V(-104, -70, -42), OB = V(104, -70, -42), TA = V(0, 4, -42);
function tronco(x, y, z) { x = Math.abs(x); const [a, b] = perfil(y), zz = z + 36, k0 = Math.hypot(x / a, zz / b), k1 = Math.hypot(x / a / a, zz / b / b); let d = k1 < 1e-9 ? -b : k0 * (k0 - 1) / k1 * .97; d = smax(d, y + 52, 70); d = smin(d, caps(x, y, z, V0, OB, 50, 49), 46); return smin(d, caps(x, y, z, TA, OB, 50, 36), 40); }
const V0 = V(0, -70, -42);
const gola = (x, y, z) => { const c = smax(Math.hypot(x, z + 38) - 69 - Math.max(0, y + 10) * .3, -y - 20, 14), v = z > -38 ? Math.max(Math.abs(x) * .86 - (y + 92) * .5, -(z + 8) * 1.2) : 1e3; return smin(c, v, 14); }; // negativo = pele à mostra
const barra = y => MED.barra - y; // positivo = abaixo da barra
const pescoco = (x, y, z) => caps(x, y, z, V(0, 6, -34), V(0, 120, -30), 53, 52);
// camisa: tronco + mangas, com um filete arredondado em toda borda
function camisa(B) { return (x, y, z) => { let d = tronco(x, y, z); const o = B[x > 0 ? 1 : 0], m = caps(x, y, z, o.om, o.cot, 50, 56), q = (x - o.fim.x) * o.dir.x + (y - o.fim.y) * o.dir.y + (z - o.fim.z) * o.dir.z, manga = smax(m, q, 8), rm = Math.hypot(m + 2, q + 3) - 7; const g = gola(x, y, z), b = barra(y), t0 = d; d = smax(d, -g, 6); d = smax(d, b, 10); d = smin(d, smin(Math.hypot(t0 + 2, g) - 7.5, Math.hypot(t0 + 2, b + 5) - 7, 1), 5); return smin(smin(d, manga, 34), rm, 5); }; }
// pele do corpo: peito sob a gola, pescoço, antebraços e mãos
function pele(B) { return (x, y, z) => { let d = 1e3; if (Math.abs(x) < 170 && y > -190) d = smin(smax(tronco(x, y, z) + 7, -y - (z < -38 ? 4 : 170), 10), pescoco(x, y, z), 20); const um = o => smin(smin(caps(x, y, z, o.om, o.cot, 38, 37), caps(x, y, z, o.cot, o.pul, 38, 29), 16), mao(o, x, y, z), 20), a = Math.abs(x) < 150 ? Math.min(um(B[0]), um(B[1])) : um(B[x > 0 ? 1 : 0]); return Math.min(d, a); }; }
// mão gordinha: palma, quatro dedos curtos e polegar; fecha = 0 solta, 1 segurando
function mao(o, x, y, z) {
  const dx = x - o.pul.x, dy = y - o.pul.y, dz = z - o.pul.z; if (dx * dx + dy * dy + dz * dz > 22500) return Math.sqrt(dx * dx + dy * dy + dz * dz) - 125;
  const X = o.X, Y = o.Y, Z = o.Z, px = (dx * X.x + dy * X.y + dz * X.z) * o.s, py = dx * Y.x + dy * Y.y + dz * Y.z, pz = dx * Z.x + dy * Z.y + dz * Z.z; // x para o polegar (dentro), y para a ponta dos dedos, z = palma
  let d = elip(px, py - 34, pz, 39, 42, 23); for (const D of o.dedos) d = smin(d, Math.min(caps(px, py, pz, D[0], D[1], D[3], D[3]), caps(px, py, pz, D[1], D[2], D[3], D[3] * .94)), 7); return smin(d, Math.min(caps(px, py, pz, o.pol[0], o.pol[1], 14.5, 12.5), caps(px, py, pz, o.pol[1], o.pol[2], 12.5, 10.8)), 10);   // polegar inteiro, com duas falanges (pedido da equipe em 28/12: antes era só um toco)
}
const calca = (x, y, z) => { const a = Math.abs(x); let d = caps(a, y, z, V(70, -470, -38), V(80, -760, -34), 80, 66); d = smin(d, elip(x, y + 480, z + 38, 150, 90, 112), 24); const b = -772 - y, t = d; d = smax(d, b, 8); return smin(d, Math.hypot(t + 2, b + 5) - 7, 5); };
const sapato = (x, y, z) => { const a = Math.abs(x) - 86; let d = elip(a, y + 806, z - 14, 58, 46, 96); d = smin(d, elip(a, y + 796, z + 34, 48, 44, 50), 24); return smax(d, MED.chao - y, 12); };
// cabeça (coordenadas próprias): larga embaixo, bochecha, nariz e orelha na mesma massa
export function cabeca(x, y, z) { const a = Math.abs(x); let d = elip(x, y - 16, z, 163, 166, 156); d = smin(d, elip(a - 54, y + 76, z - 34, 96, 84, 102), 70); d = smin(d, elip(x, y + 128, z - 66, 66, 48, 66), 46);
  d = smin(d, elip(a, y + 30, z - 156, 24, 21, 30), 20); d = smin(d, elip(a - 21, y + 37, z - 149, 16, 14, 18), 9); let o = elip(a - 170, y + 14, z + 4, 21, 38, 27); o = smax(o, -elip(a - 189, y + 14, z - 6, 11, 23, 15), 8); return smin(d, o, 12); }

// ---------- malha: redes de superfície, pulando blocos vazios ----------
export function malha(f, [x0, y0, z0], [x1, y1, z1], h, corDe, ao = 1) {
  const nx = Math.ceil((x1 - x0) / h) + 1, ny = Math.ceil((y1 - y0) / h) + 1, nz = Math.ceil((z1 - z0) / h) + 1, G = new Float32Array(nx * ny * nz).fill(99), K = 6, meio = K * h * .5, diag = meio * 1.7321 + h * 1.8, id = (i, j, k) => (i * ny + j) * nz + k;
  for (let i = 0; i < nx; i += K) for (let j = 0; j < ny; j += K) for (let k = 0; k < nz; k += K) { const d = f(x0 + i * h + meio, y0 + j * h + meio, z0 + k * h + meio), fora = Math.abs(d) > diag * 1.35; for (let a = i; a < Math.min(nx, i + K); a++) for (let b = j; b < Math.min(ny, j + K); b++) for (let c = k; c < Math.min(nz, k + K); c++) G[id(a, b, c)] = fora ? d : f(x0 + a * h, y0 + b * h, z0 + c * h); }
  const I = new Int32Array(nx * ny * nz).fill(-1), P = [], T = [], AR = []; for (let a = 0; a < 8; a++) for (const b of [1, 2, 4]) if (!(a & b)) AR.push([a, a | b]);
  for (let i = 0; i < nx - 1; i++) for (let j = 0; j < ny - 1; j++) for (let k = 0; k < nz - 1; k++) { const o = id(i, j, k); let m = 0; const q = [G[o], G[o + ny * nz], G[o + nz], G[o + nz + ny * nz], G[o + 1], G[o + 1 + ny * nz], G[o + nz + 1], G[o + nz + 1 + ny * nz]]; for (let c = 0; c < 8; c++) if (q[c] < 0) m |= 1 << c; if (!m || m === 255) continue; let sx = 0, sy = 0, sz = 0, n = 0; for (const [a, b] of AR) if ((q[a] < 0) !== (q[b] < 0)) { const u = q[a] / (q[a] - q[b]); sx += lerp(a & 1, b & 1, u); sy += lerp(a >> 1 & 1, b >> 1 & 1, u); sz += lerp(a >> 2, b >> 2, u); n++; } I[o] = P.length / 3; P.push(x0 + (i + sx / n) * h, y0 + (j + sy / n) * h, z0 + (k + sz / n) * h); }
  const quad = (a, b, c, d, v) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; v ? T.push(a, b, c, a, c, d) : T.push(a, c, b, a, d, c); };
  for (let i = 1; i < nx - 1; i++) for (let j = 1; j < ny - 1; j++) for (let k = 1; k < nz - 1; k++) { const o = id(i, j, k), s = G[o] < 0, A = ny * nz, B = nz; if (s !== G[o + A] < 0) quad(I[o - B - 1], I[o - 1], I[o], I[o - B], s); if (s !== G[o + B] < 0) quad(I[o - A - 1], I[o - A], I[o], I[o - 1], s); if (s !== G[o + 1] < 0) quad(I[o - A - B], I[o - B], I[o], I[o - A], s); }
  const n = P.length / 3, pos = new Float32Array(P), nor = new Float32Array(n * 3), cor = new Float32Array(n * 3), e = 1.5, t = new THREE.Color();
  for (let i = 0; i < n; i++) { let x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2], gx, gy, gz; for (let r = 0; r < 2; r++) { gx = f(x + e, y, z) - f(x - e, y, z); gy = f(x, y + e, z) - f(x, y - e, z); gz = f(x, y, z + e) - f(x, y, z - e); const l = Math.hypot(gx, gy, gz) || 1; gx /= l; gy /= l; gz /= l; if (!r) { const d = cl(f(x, y, z), -h, h) * .8; x -= gx * d; y -= gy * d; z -= gz * d; } } pos.set([x, y, z], i * 3); nor.set([gx, gy, gz], i * 3);
    let oc = 0; if (ao) for (const [r, w] of [[9, .36], [24, .3], [52, .22]]) oc += w * cl(1 - ao0(ao, f, x + gx * r, y + gy * r, z + gz * r) / r); corDe(t, x, y, z, gx, gy, gz); const s = 1 - oc * .62; cor.set([t.r * s, t.g * s * (1 - oc * .06), t.b * s * (1 - oc * .1)], i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(cor, 3)); g.setIndex(T); return g;
}
const ao0 = (ao, f, x, y, z) => typeof ao === 'function' ? Math.min(ao(x, y, z), f(x, y, z)) : f(x, y, z);

// ---------- corpo em que a guia cai: o próprio João ----------
export function corpoDaGuia() {
  const sd = (x, y, z) => Math.min(tronco(x, y, z), pescoco(x, y, z)) - 1, memo = new Map();
  const fr = (x, y) => { const k = Math.round(Math.abs(x)) + '/' + Math.round(y); if (memo.has(k)) return memo.get(k); let z = 260; for (let i = 0; i < 80 && z > -60; i++) { const d = sd(x, y, z); if (d < .3) break; z -= Math.max(.5, d * .8); } memo.set(k, z); return z; };
  return { g: 'joao', sd, fr, guarda: new Map(), m: { y0: MED.chao }, pos: new Int16Array(9), tom: new Uint8Array(9), idx: new Uint16Array([0, 1, 2]) };
}

// ---------- o boneco ----------
const C = Object.fromEntries(Object.entries(COR).map(([k, v]) => [k, new THREE.Color(v)]));
export class Joao {
  constructor(op = {}) {
    this.h = op.h || 6; this.barba = op.barba !== false; const g = this.g = new THREE.Group();
    const mat = (r, o = {}) => new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: r, metalness: 0, envMapIntensity: .55, ...o });
    this.mPele = mat(.52, { sheen: .35, sheenRoughness: .5, sheenColor: new THREE.Color(0xff9a66), clearcoat: .12, clearcoatRoughness: .55 }); this.mPano = mat(.9, { sheen: .3, sheenRoughness: .8, sheenColor: new THREE.Color(0xffffff) });
    const novo = (geo, m) => { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; return o; };
    this.camisa = novo(new THREE.BufferGeometry(), this.mPano); this.pele = novo(new THREE.BufferGeometry(), this.mPele); g.add(this.camisa, this.pele);
    this.pernas = new THREE.Group(); this.pernas.add(novo(malha(calca, [-190, -800, -190], [190, -400, 130], 5, t => t.copy(C.calca), tronco), this.mPano), novo(malha(sapato, [-170, -850, -120], [170, -735, 135], 5, (t, x, y) => t.copy(C.sapato), calca), mat(.55))); g.add(this.pernas);
    // cabeça
    const K = this.cab = new THREE.Group(), D = this.dentro = new THREE.Group(); K.position.copy(MED.pivo); D.position.copy(MED.cabeca).sub(MED.pivo); K.add(D); g.add(K);
    const linha = (x, y, z) => { const a = Math.atan2(Math.abs(x), z), f = ss(.0, 1.05, a); return lerp(100, 76, f) - 128 * ss(1.0, 1.75, a) - 30 * ss(1.9, 2.8, a); }; // altura em que o cabelo começa, da testa à nuca
    this.linha = linha; const temBarba = (x, y, z) => { const a = Math.atan2(Math.abs(x), z); if (z < -10) return 0; const sup = lerp(-116, -38, ss(.3, 1.2, a)) + 22 * Math.exp(-(((Math.abs(x) - 62) / 18) ** 2)); return ss(-7, 7, sup - y) * ss(1.5, 1.32, a) * ss(-176, -150, y - 20 * ss(.8, 1.5, a)); }; this.temBarba = temBarba;
    const geo = malha(cabeca, [-215, -195, -175], [215, 195, 205], 5, (t, x, y, z) => { t.copy(C.pele); t.lerp(C.peleQuente, .6 * Math.exp(-(((Math.abs(x) - 92) / 40) ** 2 + ((y + 46) / 30) ** 2)) * (z > 40 ? 1 : 0) + .35 * Math.exp(-((x / 30) ** 2 + ((y + 34) / 24) ** 2)) * (z > 120 ? 1 : 0)); t.lerp(C.cabelo, ss(-7, 9, y - linha(x, y, z)) * (Math.abs(x) > 172 ? 0 : 1)); if (op.barba !== false) t.lerp(C.cabelo, temBarba(x, y, z) * .8); });
    D.add(novo(geo, this.mPele)); this.cachos(D, op.barba !== false);
    // rosto desenhado por cima da massa, projetado de frente
    const q = this.tela = document.createElement('canvas'); q.width = q.height = 1024; this.x = q.getContext('2d'); this.tex = new THREE.CanvasTexture(q); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 8;
    { const p = geo.attributes.position, n = geo.attributes.normal, ix = geo.index.array, fica = [], uv = new Float32Array(p.count * 2), pp = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { uv[i * 2] = p.getX(i) / 300 + .5; uv[i * 2 + 1] = (p.getY(i) + 20) / 300 + .5; for (let c = 0; c < 3; c++) pp[i * 3 + c] = p.array[i * 3 + c] + n.array[i * 3 + c] * .9; } for (let i = 0; i < ix.length; i += 3) if ([0, 1, 2].every(c => n.getZ(ix[i + c]) > .12 && p.getZ(ix[i + c]) > 20)) fica.push(ix[i], ix[i + 1], ix[i + 2]);
      const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); gg.setAttribute('normal', n); gg.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); gg.setIndex(fica); this.cara = new THREE.Mesh(gg, new THREE.MeshPhysicalMaterial({ map: this.tex, transparent: true, roughness: .75, metalness: 0, envMapIntensity: .3, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); this.cara.receiveShadow = true; D.add(this.cara); }
    this.rosto(ROSTOS.neutro); this.pose(); }
  // cabelo crespo e barba curta: bolinhas foscas presas à massa da cabeça
  cachos(D, barba) {
    const pts = [], raio = (d) => { let r = 230; for (let i = 0; i < 40; i++) { const v = cabeca(d.x * r, d.y * r, d.z * r); if (v < .3) break; r -= v * .9; } return r; }; let s = 7; const al = () => (s = (s * 16807) % 2147483647) / 2147483647;
    const n = 1700; for (let i = 0; i < n; i++) { const y = 1 - 2 * (i + .5) / n, a = i * 2.399963, q = Math.sqrt(1 - y * y), d = V(Math.cos(a) * q + (al() - .5) * .085, y + (al() - .5) * .085, Math.sin(a) * q + (al() - .5) * .085).normalize(), r = raio(d), p = d.clone().multiplyScalar(r); if (Math.abs(p.x) > 164 && p.y < 60) continue; const h = p.y - this.linha(p.x, p.y, p.z); if (h > 2) { const g = 10 + 7 * al() - 3.5 * (1 - ss(0, 40, h)); pts.push([p.addScaledVector(d, 1 + 7 * ss(0, 60, h) * (.6 + al() * .8)), g]); } }
    const M = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 2), new THREE.MeshStandardMaterial({ color: 0x241a15, roughness: .95, envMapIntensity: .5 }), pts.length), m = new THREE.Matrix4(), t = new THREE.Color(); pts.forEach(([p, r], i) => { m.makeScale(r, r, r).setPosition(p); M.setMatrixAt(i, m); const k = .8 + .5 * al(); M.setColorAt(i, t.setRGB(k, k, k)); }); M.castShadow = M.receiveShadow = true; M.frustumCulled = false; D.add(M);
  }
  // p = { e, d: { mao: V (ponto que a mão segura), giro, fecha, cot: V (para onde o cotovelo aponta), palma: V }, cab: [x, y, z], mal }
  pose(p = {}) {
    const B = [-1, 1].map(s => { const q = (s < 0 ? p.e : p.d) || {}, om = MED.ombro.clone(); om.x *= s; if (q.sobe) om.y += q.sobe; const { l1, l2 } = MED, alvo = q.mao || V(s * 226, -372, 12), d = alvo.clone().sub(om), n = Math.min(d.length(), l1 + l2 - 1), dir = d.normalize(), a = (l1 * l1 - l2 * l2 + n * n) / (2 * n), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)), dica = q.cot || V(s * .8, -.5, -.45), per = dica.clone().addScaledVector(dir, -dica.dot(dir)).normalize(), cot = om.clone().addScaledVector(dir, a).addScaledVector(per, h), pul = om.clone().addScaledVector(dir, n);
      const Y = q.dedos ? q.dedos.clone().normalize() : pul.clone().sub(cot).normalize(), pal = (q.palma || V(-s * .8, 0, -.35)).clone(); pal.addScaledVector(Y, -pal.dot(Y)).normalize(); const Z = pal, X = V().crossVectors(Y, Z).multiplyScalar(1); const f = q.fecha ?? .08, dedos = [-27, -9.5, 8.5, 26].map((x, i) => { const L = [25, 30, 31, 26][i] * (q.longo ?? 1), lq = q.leque ?? 0, b = V(x, 60, 1), a1 = .15 + f * 1.1, a2 = a1 + .2 + f * 1.35, m = b.clone().add(V(x * (.08 + lq), Math.cos(a1) * L * .8, Math.sin(a1) * L * .8)); return [b, m, m.clone().add(V(x * lq, Math.cos(a2) * L * .75, Math.sin(a2) * L * .75)), 11.5 - lq * 3]; });
      // o polegar sai do lado de dentro
      const lado = q.lado ?? -s, pol = [V(30 * lado, 20, 5), V((57 - 22 * f) * lado, 46 + 3 * f, 9 + 24 * f), V((70 - 52 * f) * lado, 72 - 6 * f, 11 + 36 * f)]; const dirS = cot.clone().sub(om).normalize(); return { s: 1, om, cot, pul, dir: dirS, fim: om.clone().addScaledVector(dirS, l1 * .74), X, Y, Z, dedos, pol }; });
    this.B = B; const xs = [], ys = [], zs = []; for (const o of B) for (const v of [o.om, o.cot, o.pul]) { xs.push(v.x); ys.push(v.y); zs.push(v.z); } const mx = Math.max(...xs.map(Math.abs)) + 130, h = p.h || this.h, fc = camisa(B), fp = pele(B);
    for (const m of [this.camisa, this.pele]) m.geometry.dispose();
    this.camisa.geometry = malha(fc, [-mx, -540, -230], [mx, Math.max(60, ...B.map(o => Math.max(o.om.y, o.fim.y) + 90)), Math.max(130, ...B.map(o => o.fim.z + 90))], h, (t, x, y, z) => t.copy(C.camisa), fp);
    this.pele.geometry = malha(fp, [-mx - 20, Math.min(...ys, -190) - 130, Math.min(...zs, -110) - 90], [mx + 20, Math.max(...ys, 40) + 130, Math.max(...zs, 60) + 130], h * .85, t => t.copy(C.pele), fc);
    const r = p.cab || [0, 0, 0]; this.cab.rotation.set(r[0], r[1], r[2]); }
  // rosto: e = { olhar:[x,y], abre, sob:[e,d], inc:[e,d], boca, oh, fecha (sorriso de olhos) }
  rosto(e) {
    const x = this.x, S = 1024 / 300, mm = v => v * S; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, 1024, 1024); x.setTransform(S, 0, 0, S, 512, 512 - 20 * S); x.lineCap = x.lineJoin = 'round';
    for (const s of [-1, 1]) { const k = s < 0 ? 0 : 1, cx = s * 57, cy = -8, rx = 27, ry = 33, ab = e.abre;
      if (ab > .14) { x.save(); x.beginPath(); x.ellipse(cx, cy, rx, ry, 0, 0, 7); x.clip(); const topo = cy - ry + (1 - ab) * ry * 1.7; x.fillStyle = '#fff8ee'; x.fillRect(cx - 40, cy - 45, 80, 90); const ix = cx + e.olhar[0] * 9 - s * 2, iy = cy + e.olhar[1] * 12 + 1; const g = x.createRadialGradient(ix, iy + 7, 2, ix, iy, 24); g.addColorStop(0, '#6b3a1c'); g.addColorStop(.75, '#3a1d0e'); g.addColorStop(1, '#1b0d07'); x.fillStyle = g; x.beginPath(); x.ellipse(ix, iy, 21.5, 25, 0, 0, 7); x.fill(); x.fillStyle = '#0d0604'; x.beginPath(); x.ellipse(ix, iy, 10.5, 12.5, 0, 0, 7); x.fill();
        x.fillStyle = 'rgba(60,25,10,.28)'; x.beginPath(); x.ellipse(cx, topo + 3, 32, 9, 0, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.ellipse(ix + 7, iy - 9, 6, 7, 0, 0, 7); x.fill(); x.globalAlpha = .75; x.beginPath(); x.arc(ix - 7, iy + 10, 2.8, 0, 7); x.fill(); x.globalAlpha = 1;
        if (ab < 1) { x.fillStyle = '#7d4a2f'; x.beginPath(); x.moveTo(cx - 40, cy - 60); x.lineTo(cx + 40, cy - 60); x.lineTo(cx + 40, topo + 6); x.quadraticCurveTo(cx, topo - 6, cx - 40, topo + 6); x.fill(); } x.restore();
        x.strokeStyle = '#1b0f0a'; x.lineWidth = 5; x.beginPath(); if (ab > .93) x.ellipse(cx, cy, rx, ry, 0, Math.PI * 1.1, Math.PI * 1.9); else { const w = rx * Math.sqrt(Math.max(.1, 1 - ((topo - cy) / ry) ** 2)); x.moveTo(cx - w, topo + 5); x.quadraticCurveTo(cx, topo - 6, cx + w, topo + 5); } x.stroke(); }
      else { x.strokeStyle = '#1b0f0a'; x.lineWidth = 6; x.beginPath(); const v = e.alegre ? -1 : 1; x.moveTo(cx - 25, cy + 4 - 4 * v); x.quadraticCurveTo(cx, cy + 4 + 16 * v, cx + 25, cy + 4 - 4 * v); x.stroke(); }
      const by = -62 - e.sob[k] * 13, inc = e.inc[k] * s * 9; x.fillStyle = '#1c1411'; x.beginPath(); x.moveTo(cx - 30, by + inc + 5); x.quadraticCurveTo(cx - 4, by - 14, cx + 30, by - inc + 4); x.quadraticCurveTo(cx + 33, by - inc + 9, cx + 27, by - inc + 10); x.quadraticCurveTo(cx, by, cx - 27, by + inc + 11); x.quadraticCurveTo(cx - 33, by + inc + 10, cx - 30, by + inc + 5); x.fill(); }
    if (this.barba) { x.strokeStyle = 'rgba(28,20,17,.78)'; x.lineWidth = 12; x.filter = 'blur(4px)'; const l = 43 + 9 * Math.max(0, e.boca - .4), c = e.boca > .7 ? 66 : 74; x.beginPath(); x.moveTo(-l, c); x.quadraticCurveTo(-l * .55, 62, -4, 63); x.lineTo(4, 63); x.quadraticCurveTo(l * .55, 62, l, c); x.stroke(); x.filter = 'none'; }
    // boca
    const my = 82, b = e.boca; if (e.oh > .05) { x.fillStyle = '#4a1714'; x.beginPath(); x.ellipse(0, my + 2, 9 + 6 * e.oh, 4 + 13 * e.oh, 0, 0, 7); x.fill(); x.fillStyle = '#c2584e'; x.save(); x.clip(); x.beginPath(); x.ellipse(0, my + 14 * e.oh + 5, 10, 7, 0, 0, 7); x.fill(); x.restore(); x.strokeStyle = '#5b2a1c'; x.lineWidth = 3.5; x.beginPath(); x.ellipse(0, my + 2, 9 + 6 * e.oh, 4 + 13 * e.oh, 0, 0, 7); x.stroke(); }
    else if (b > .7) { const l = 46 * b, f = 42 * b; x.beginPath(); x.moveTo(-l, my - 10); x.quadraticCurveTo(0, my + 2, l, my - 10); x.bezierCurveTo(l * .8, my + f, -l * .8, my + f, -l, my - 10); x.closePath(); x.fillStyle = '#4a1714'; x.fill(); x.save(); x.clip(); x.fillStyle = '#fffaf2'; x.beginPath(); x.moveTo(-l, my - 14); x.lineTo(l, my - 14); x.lineTo(l * .9, my - 1); x.quadraticCurveTo(0, my + 9, -l * .9, my - 1); x.fill(); x.fillStyle = '#c2584e'; x.beginPath(); x.ellipse(0, my + 25, 20, 9, 0, 0, 7); x.fill(); x.restore(); x.strokeStyle = '#5b2a1c'; x.lineWidth = 3; x.stroke(); }
    else { x.strokeStyle = '#4a1f15'; x.lineWidth = 5.5; const l = 22 + 9 * Math.max(0, b); x.beginPath(); x.moveTo(-l, my - b * 6 + (e.torta || 0) * 5); x.quadraticCurveTo(0, my + b * 20, l, my - b * 6 - (e.torta || 0) * 5); x.stroke(); }
    this.tex.needsUpdate = true; }
}
const R = (o) => ({ olhar: [0, 0], abre: .9, sob: [0, 0], inc: [0, 0], boca: .4, oh: 0, torta: 0, alegre: 0, ...o });
export const ROSTOS = { neutro: R({}), curioso: R({ olhar: [0, .55], abre: 1, sob: [.8, .8], oh: .45 }), duvida: R({ olhar: [.5, -.35], abre: .82, sob: [1, -.35], inc: [-.3, .6], boca: -.18, torta: .8 }), pensando: R({ olhar: [0, .95], abre: .72, sob: [.1, .1], inc: [-.15, -.15], boca: .15 }), feliz: R({ abre: .94, sob: [.7, .7], boca: 1 }), sereno: R({ abre: 0, boca: .55, sob: [.15, .15] }) };
