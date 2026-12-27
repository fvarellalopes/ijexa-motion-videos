import * as THREE from 'three';
import { loadHandData, makeRig, setPose } from './hand.js'; import { studioEnv } from './env.js';
const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(1400, 760); document.body.append(r.domElement); r.toneMapping = THREE.ACESFilmicToneMapping; r.setScissorTest(true);
const sc = new THREE.Scene(); sc.background = new THREE.Color(0xf7f1e5); sc.environment = studioEnv(r);
const l = new THREE.DirectionalLight(0xfff0d8, 2); l.position.set(1, 2, 2); sc.add(l);
const g = await loadHandData('/assets/prototipo/mao.bin'); const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const hs = [0, 1].map(k => { const rig = makeRig(); const m = new THREE.SkinnedMesh(g, new THREE.MeshStandardMaterial({ color: k ? 0xd9a441 : 0x87502f, metalness: k ? .6 : 0, roughness: k ? .35 : .5 })); m.frustumCulled = false; m.add(rig.bones[0]); m.bind(rig.skeleton, new THREE.Matrix4()); const inn = new THREE.Group(); inn.add(m); if (!k) inn.scale.z = -1; inn.position.set(-.03, .055, k ? -.02 : .02); const G = new THREE.Group(); G.add(inn); sc.add(G); return { rig, G, inn }; });
// o: {deg, tilt, x, y, zo, pose, views:[[ax,ay,dist]]}
window.show = o => { hs.forEach((h, k) => { const s = k ? -1 : 1, a = o.deg * Math.PI / 180, F = V(s * Math.cos(a), Math.sin(a), 0), P = V(s * Math.sin(a), -Math.cos(a), 0).applyAxisAngle(F, s * (o.tilt || 0)); const X = P.clone().negate(), Y = F.clone().negate(), Z = V().crossVectors(X, Y);
    h.G.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z)); h.G.position.set(-s * o.x, o.y || 0, s * o.zo / 2); setPose(h.rig, o.pose, o.pose, 0); });
  const n = o.views.length; o.views.forEach(([ax, ay, d], i) => { const w = 1400 / n, c = new THREE.PerspectiveCamera(30, w / 760, .01, 10); c.position.set(Math.sin(ay) * Math.cos(ax) * d, Math.sin(ax) * d, Math.cos(ay) * Math.cos(ax) * d).add(V(0, o.cy || 0, 0)); c.lookAt(0, o.cy || 0, 0); r.setViewport(i * w, 0, w, 760); r.setScissor(i * w, 0, w, 760); r.render(sc, c); }); };
window.ok = 1;
