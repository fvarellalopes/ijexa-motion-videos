import * as THREE from 'three';
// Estudio de luz quente: caixas de luz como as de foto de produto
export function studioEnv(renderer) {
  const s = new THREE.Scene(); s.background = new THREE.Color(0x6a5a48);
  const box = (c, i, x, y, z, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  box(0xfff4e0, 9, 0, 8, 3, 7, 5); box(0xffe9c8, 7, -8, 3, 4, 3, 8); box(0xffffff, 5, 8, 2, 5, 2, 8); box(0xffd9a0, 3, 3, -1, -9, 10, 4); box(0x3a2412, 1, 0, -8, 0, 16, 16);
  const p = new THREE.PMREMGenerator(renderer); const t = p.fromScene(s, .03).texture; p.dispose(); return t;
}
