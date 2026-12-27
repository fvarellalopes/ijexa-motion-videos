import * as THREE from 'three';
import J, { LO, HI } from './joints.js';
const PARENT = [-1,0,1,2,3, 0,5,6,7,8, 0,10,11,12,13, 0,15,16,17,18, 0,20,21,22,23];
export async function loadHandData(url) {
  const b = await (await fetch(url)).arrayBuffer(); const h = new Uint32Array(b, 0, 2); const nv = h[0], nf = h[1];
  let o = 8; const q = new Uint16Array(b, o, nv * 3); o += nv * 6;
  const pos = new Float32Array(nv * 3); for (let i = 0; i < nv * 3; i++) { const k = i % 3; pos[i] = LO[k] + q[i] / 65535 * (HI[k] - LO[k]); }
  const si = new Uint8Array(b, o, nv * 4); o += nv * 4; const sw = new Uint8Array(b, o, nv * 4); o += nv * 4;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4));
  g.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4, true));
  g.setIndex(new THREE.BufferAttribute(new Uint16Array(b.slice(o, o + nf * 6)), 1)); g.computeVertexNormals();
  return g;
}
export function makeRig() {
  const world = J.map(([, t, r]) => new THREE.Matrix4().compose(new THREE.Vector3(...t), new THREE.Quaternion(...r), new THREE.Vector3(1, 1, 1)));
  const bones = J.map(([n]) => { const b = new THREE.Bone(); b.name = n; return b; });
  const rest = [];
  bones.forEach((b, i) => { const p = PARENT[i]; const m = world[i].clone(); if (p >= 0) { m.premultiply(world[p].clone().invert()); bones[p].add(b); } m.decompose(b.position, b.quaternion, b.scale); rest.push(b.quaternion.clone()); });
  const skeleton = new THREE.Skeleton(bones, world.map(m => m.clone().invert()));
  return { bones, rest, skeleton };
}
const e = new THREE.Euler(), qq = new THREE.Quaternion();
// pose: { indice: [x,y,z] } em radianos, somado ao repouso
export function setPose(rig, a, b, t) {
  for (let i = 1; i < 25; i++) { const A = a[i] || [0,0,0], B = b[i] || [0,0,0];
    e.set(A[0]+(B[0]-A[0])*t, A[1]+(B[1]-A[1])*t, A[2]+(B[2]-A[2])*t); rig.bones[i].quaternion.copy(rig.rest[i]).multiply(qq.setFromEuler(e)); }
}
