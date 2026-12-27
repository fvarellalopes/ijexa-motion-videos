import * as THREE from 'three'; import { studioEnv } from './env.js'; import { beadGeometry, opaqueMaterial } from './beads.js';
const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); r.setPixelRatio(1); r.setSize(384, 384); r.setClearColor(0, 0); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05; document.body.append(r.domElement);
const sc = new THREE.Scene(); sc.environment = studioEnv(r); const k = new THREE.DirectionalLight(0xfff4e0, 2.4); k.position.set(-.6, 1.2, 1.2); sc.add(k);
const c = new THREE.OrthographicCamera(-.52, .52, .52, -.52, .1, 10); c.position.z = 3;
const g = beadGeometry(), m = new THREE.InstancedMesh(g, opaqueMaterial(), 1); sc.add(m);
for (const [n, col] of [['r', [.60, .010, .028]], ['k', [.012, .010, .012]]]) for (let v = 0; v < 3; v++) {
  g.setAttribute('aColor', new THREE.InstancedBufferAttribute(new Float32Array(col), 3));
  m.setMatrixAt(0, new THREE.Matrix4().makeRotationZ(-Math.PI / 2).multiply(new THREE.Matrix4().makeRotationY(v * .83 + .2))); m.instanceMatrix.needsUpdate = true;
  r.render(sc, c); r.render(sc, c); const b = await new Promise(f => r.domElement.toBlob(f, 'image/png')); await fetch('/x/conta-' + n + v + '.png', { method: 'POST', body: b }); }
window.ok = 1;
