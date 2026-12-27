// Braco inteiro (MakeHuman, CC0): malha base compacta, suavizada aqui (Catmull-Clark), com esqueleto proprio.
import * as THREE from 'three';
import { OSSOS, LO, HI, UL, UH } from './ossos.js';
const NB = OSSOS.length;
export function parse(b) {
  const [nv, nu, nf] = new Uint16Array(b, 0, 4); let o = 8; const u16 = n => { const a = new Uint16Array(b, o, n); o += n * 2; return a; }, u8 = n => { const a = new Uint8Array(b, o, n); o += n; return a; };
  const qp = u16(nv * 3), qu = u16(nu * 2), fv = u16(nf * 4), fu = u16(nf * 4), bi = u8(nv * 4), bw = u8(nv * 4), D = 3 + NB;
  const V = new Float32Array(nv * D), U = new Float32Array(nu * 2);
  for (let i = 0; i < nv; i++) { for (let k = 0; k < 3; k++) V[i * D + k] = LO[k] + qp[i * 3 + k] / 65535 * (HI[k] - LO[k]); for (let k = 0; k < 4; k++) V[i * D + 3 + bi[i * 4 + k]] += bw[i * 4 + k] / 255; }
  for (let i = 0; i < nu; i++) for (let k = 0; k < 2; k++) U[i * 2 + k] = UL[k] + qu[i * 2 + k] / 65535 * (UH[k] - UL[k]);
  return { V, U, fv: Uint32Array.from(fv), fu: Uint32Array.from(fu) };
}
export function subdivide({ V, U, fv, fu }) {
  const D = 3 + NB, nv = V.length / D, nu = U.length / 2, nf = fv.length / 4, edges = m => { const E = new Map(), L = []; const f = m === fv ? fv : fu; const ids = new Uint32Array(f.length);
    for (let i = 0; i < nf; i++) for (let k = 0; k < 4; k++) { const a = f[i * 4 + k], b = f[i * 4 + (k + 1) % 4], key = a < b ? a * 65536 + b : b * 65536 + a; let e = E.get(key); if (e === undefined) { e = L.length; E.set(key, e); L.push([a, b, []]); } L[e][2].push(i); ids[i * 4 + k] = e; } return [L, ids]; };
  const [ev, iv] = edges(fv), [eu, iu] = edges(fu), N = new Float32Array((nv + ev.length + nf) * D), oE = nv, oF = nv + ev.length;
  for (let i = 0; i < nf; i++) for (let k = 0; k < 4; k++) for (let d = 0; d < D; d++) N[(oF + i) * D + d] += V[fv[i * 4 + k] * D + d] / 4;
  const n = new Uint16Array(nv), bnd = new Uint8Array(nv), Q = new Float32Array(nv * D), R = new Float32Array(nv * D), S = new Float32Array(nv * D);
  for (let i = 0; i < nf; i++) for (let k = 0; k < 4; k++) { const a = fv[i * 4 + k]; n[a]++; for (let d = 0; d < D; d++) Q[a * D + d] += N[(oF + i) * D + d]; }
  ev.forEach(([a, b, f], e) => { const B = f.length < 2; if (B) bnd[a] = bnd[b] = 1;
    for (let d = 0; d < D; d++) { const m = (V[a * D + d] + V[b * D + d]) / 2; N[(oE + e) * D + d] = B ? m : m / 2 + (N[(oF + f[0]) * D + d] + N[(oF + f[1]) * D + d]) / 4; R[a * D + d] += m; R[b * D + d] += m; if (B) { S[a * D + d] += m / 2; S[b * D + d] += m / 2; } } });
  for (let i = 0; i < nv; i++) for (let d = 0; d < D; d++) { const v = V[i * D + d], c = n[i]; N[i * D + d] = bnd[i] ? (S[i * D + d] + v) / 2 : (Q[i * D + d] / c + 2 * R[i * D + d] / c + (c - 3) * v) / c; }
  const M = new Float32Array((nu + eu.length + nf) * 2); M.set(U); eu.forEach(([a, b], e) => { for (let d = 0; d < 2; d++) M[(nu + e) * 2 + d] = (U[a * 2 + d] + U[b * 2 + d]) / 2; });
  for (let i = 0; i < nf; i++) for (let k = 0; k < 4; k++) for (let d = 0; d < 2; d++) M[(nu + eu.length + i) * 2 + d] += U[fu[i * 4 + k] * 2 + d] / 4;
  const gv = new Uint32Array(nf * 16), gu = new Uint32Array(nf * 16);
  for (let i = 0; i < nf; i++) for (let k = 0; k < 4; k++) { const o = (i * 4 + k) * 4, p = (k + 3) % 4; gv.set([fv[i * 4 + k], oE + iv[i * 4 + k], oF + i, oE + iv[i * 4 + p]], o); gu.set([fu[i * 4 + k], nu + iu[i * 4 + k], nu + eu.length + i, nu + iu[i * 4 + p]], o); }
  return { V: N, U: M, fv: gv, fu: gu };
}
export function toGeometry({ V, U, fv, fu }) {
  const D = 3 + NB, nv = V.length / D, nr = new Float32Array(nv * 3), nf = fv.length / 4, P = i => [V[i * D], V[i * D + 1], V[i * D + 2]];
  for (let i = 0; i < nf; i++) { const [a, b, c, d] = [0, 1, 2, 3].map(k => P(fv[i * 4 + k])), x = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], y = [d[0] - b[0], d[1] - b[1], d[2] - b[2]], q = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]; for (let k = 0; k < 4; k++) for (let j = 0; j < 3; j++) nr[fv[i * 4 + k] * 3 + j] += q[j]; }
  const map = new Map(), pos = [], nor = [], uv = [], si = [], sw = [], id = new Uint32Array(fv.length);
  for (let i = 0; i < fv.length; i++) { const a = fv[i], b = fu[i], key = a * 1048576 + b; let e = map.get(key); if (e === undefined) { e = map.size; map.set(key, e); pos.push(...P(a)); const l = Math.hypot(nr[a * 3], nr[a * 3 + 1], nr[a * 3 + 2]); nor.push(nr[a * 3] / l, nr[a * 3 + 1] / l, nr[a * 3 + 2] / l); uv.push(U[b * 2], U[b * 2 + 1]);
    const w = []; for (let k = 0; k < NB; k++) { const x = V[a * D + 3 + k]; if (x > .002) w.push([x, k]); } w.sort((p, q) => q[0] - p[0]); w.length = Math.min(4, w.length); while (w.length < 4) w.push([0, 0]); const s = w.reduce((p, q) => p + q[0], 0); w.forEach(q => { si.push(q[1]); sw.push(q[0] / s); }); } id[i] = e; }
  const ix = new Uint32Array(nf * 6); for (let i = 0; i < nf; i++) { const [a, b, c, d] = id.subarray(i * 4, i * 4 + 4); ix.set([a, b, c, a, c, d], i * 6); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  // distancia ao longo do braco a partir do punho, em metros (o cotovelo do repouso e dobrado)
  const O = [2, 1, 0].map(i => OSSOS[i][2]), Y = [1, 0].map(i => OSSOS[i][3][1]), ab = new Float32Array(pos.length / 3), pr = (i, o, y) => (o[0] - pos[i * 3]) * y[0] + (o[1] - pos[i * 3 + 1]) * y[1] + (o[2] - pos[i * 3 + 2]) * y[2];
  for (let i = 0; i < ab.length; i++) { const d = pr(i, O[0], Y[0]), c = pr(i, O[1], Y[1]); ab[i] = d < OSSOS[1][4] - .04 ? d : Math.max(d < OSSOS[1][4] ? d : 0, OSSOS[1][4] + c); }
  g.setAttribute('aBraco', new THREE.BufferAttribute(ab, 1));
  g.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4)); g.setIndex(new THREE.BufferAttribute(ix, 1)); return g;
}
export async function loadBraco(url, niveis = 2) { let m = parse(await (await fetch(url)).arrayBuffer()); for (let i = 0; i < niveis; i++) m = subdivide(m); return toGeometry(m); }
const v3 = a => new THREE.Vector3(...a);
export function makeRig() {
  const world = OSSOS.map(([, , o, [x, y, z]]) => new THREE.Matrix4().makeBasis(v3(x), v3(y), v3(z)).setPosition(v3(o)));
  const bones = OSSOS.map(([n]) => { const b = new THREE.Bone(); b.name = n; return b; }), rest = [];
  bones.forEach((b, i) => { const p = OSSOS[i][1], m = world[i].clone(); if (p >= 0) { m.premultiply(world[p].clone().invert()); bones[p].add(b); } m.decompose(b.position, b.quaternion, b.scale); rest.push(b.quaternion.clone()); });
  return { bones, rest, skeleton: new THREE.Skeleton(bones, world.map(m => m.clone().invert())) };
}
const e = new THREE.Euler(0, 0, 0, 'ZXY'), qq = new THREE.Quaternion();
// pose: { osso: [dobra, giro, abre] } em radianos, somado ao repouso
export function setPose(rig, f) { for (let i = 1; i < NB; i++) { const a = f(i); e.set(a[0], a[1], a[2]); rig.bones[i].quaternion.copy(rig.rest[i]).multiply(qq.setFromEuler(e)); } }
// quadro da mao: metacarpo do medio com origem no no do dedo (x para longe do polegar, y dedos, z palma)
const mA = new THREE.Matrix4(), mB = new THREE.Matrix4(), mO = new THREE.Vector3();
const chain = (rig, i, out) => { const c = []; for (let k = i; k >= 0; k = OSSOS[k][1]) c.unshift(k); out.identity(); for (const k of c) { const b = rig.bones[k]; out.multiply(mB.compose(b.position, b.quaternion, b.scale)); } return out; };
export function handFrame(rig, out) { chain(rig, 13, mA); mO.setFromMatrixPosition(mA); return chain(rig, 4, out).setPosition(mO); }
