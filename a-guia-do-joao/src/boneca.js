// Ana: a mesma massa do boneco do João (src/boneco.js, do revisor de design), com outro cabelo, rosto sem barba, cílios, brincos e saia.
// O tronco é o mesmo, então a guia cai nela do mesmo jeito. Nada aqui muda o arquivo do João.
import * as THREE from 'three';
import { Joao, malha, cabeca } from './boneco.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; }, smax = (a, b, k) => -smin(-a, -b, k);
const elip = (x, y, z, a, b, c) => { const k0 = Math.hypot(x / a, y / b, z / c), k1 = Math.hypot(x / a / a, y / b / b, z / c / c); return k1 < 1e-9 ? -Math.min(a, b, c) : k0 * (k0 - 1) / k1; };
// saia comprida e rodada, até perto do chão; os pés aparecem na frente
const saia = (x, y, z) => { const t = cl((-470 - y) / 330), r = 138 + 92 * t ** .8, d0 = Math.hypot(x / r, (z + 36) / (r * .86)) - 1, d = smax(smax(d0 * r * .9, y + 470, 30), -806 - y, 8); return d + 3.2 * Math.sin(Math.atan2(z + 36, x) * 9) * t; };
const pes = (x, y, z) => { const a = Math.abs(x) - 70; return smax(elip(a, y + 812, z - 60, 46, 34, 74), -836 - y, 10); };

export class Ana extends Joao {
  constructor(op = {}) {
    super({ ...op, barba: false });
    const novo = (geo, m) => { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; return o; }, cor = c => { const k = new THREE.Color(c); return t => t.copy(k); };
    for (const m of [...this.pernas.children]) { this.pernas.remove(m); m.geometry.dispose(); }
    this.pernas.add(novo(malha(saia, [-260, -820, -270], [260, -430, 200], 5, cor(0xf4f5f7), 1), this.mPano), novo(malha(pes, [-150, -850, -30], [150, -770, 150], 5, cor(0x8a5a34), 1), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .55 })));
    // coque crespo alto, que deixa a nuca livre para a firma aparecer
    const D = this.dentro, pts = []; let s = 23; const al = () => (s = (s * 16807) % 2147483647) / 2147483647, c0 = V(0, 196, -74), R = 104;
    for (let i = 0; i < 520; i++) { const y = 1 - 2 * (i + .5) / 520, a = i * 2.399963, q = Math.sqrt(1 - y * y), d = V(Math.cos(a) * q, y, Math.sin(a) * q), p = c0.clone().addScaledVector(d, R * (.9 + al() * .12)); if (cabeca(p.x, p.y, p.z) < -22) continue; pts.push([p, 13 + 7 * al()]); }
    const M = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 2), new THREE.MeshStandardMaterial({ color: 0x241a15, roughness: .95, envMapIntensity: .5 }), pts.length), m4 = new THREE.Matrix4(), t = new THREE.Color(); pts.forEach(([p, r], i) => { m4.makeScale(r, r, r).setPosition(p); M.setMatrixAt(i, m4); const k = .8 + .5 * al(); M.setColorAt(i, t.setRGB(k, k, k)); }); M.castShadow = M.receiveShadow = true; M.frustumCulled = false; D.add(M);
    // faixa vermelha no cabelo e brincos de argola
    const faixa = novo(new THREE.TorusGeometry(150, 13, 12, 60), new THREE.MeshStandardMaterial({ color: 0xb3161d, roughness: .8 })); faixa.rotation.set(Math.PI / 2 - .42, 0, 0); faixa.scale.set(1.06, 1.0, 1); faixa.position.set(0, 112, -30); D.add(faixa);
    for (const k of [-1, 1]) { const b = novo(new THREE.TorusGeometry(24, 3.6, 10, 40), new THREE.MeshStandardMaterial({ color: 0xd8a93a, metalness: 1, roughness: .3 })); b.position.set(k * 186, -62, 2); b.rotation.y = Math.PI / 2 + k * .25; D.add(b); }
    this.rosto(this.ult || { olhar: [0, 0], abre: .9, sob: [0, 0], inc: [0, 0], boca: .4, oh: 0, torta: 0, alegre: 0 });
  }
  rosto(e) {
    super.rosto(e); this.ult = e; if (!this.x) return; const x = this.x; x.lineCap = 'round';
    for (const s of [-1, 1]) { const cx = s * 57, cy = -8, ry = 33, ab = e.abre; x.strokeStyle = '#1b0f0a'; x.lineWidth = 4.2; if (ab > .14) { const topo = cy - ry + (1 - Math.min(1, ab)) * ry * 1.7; for (const [dx, dy, lx, ly] of [[25, 9, 10, -9], [19, 2, 7, -12], [11, -3, 3, -12]]) { x.beginPath(); x.moveTo(cx + s * dx, topo + dy); x.lineTo(cx + s * (dx + lx), topo + dy + ly); x.stroke(); } } else { for (const [dx, lx] of [[22, 8], [14, 5], [6, 2]]) { x.beginPath(); x.moveTo(cx + s * dx, cy + 12); x.lineTo(cx + s * (dx + lx), cy + 23); x.stroke(); } }
      x.fillStyle = 'rgba(214,92,70,.22)'; x.beginPath(); x.ellipse(s * 92, 42, 26, 17, 0, 0, 7); x.fill(); }
    this.tex.needsUpdate = true;
  }
}
