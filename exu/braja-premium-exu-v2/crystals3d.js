/* Camada 3D determinística de cristais lapidados (Three.js) para v2 mobile-first.
   Atua nas bordas externas e nas passagens de cena, sem invadir o produto real. */
(function () {
  const canvas = document.getElementById("cristais3d");
  if (!canvas || typeof THREE === "undefined") return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width;
  const H = canvas.height;
  const T = THREE;
  const V = T.Vector3;
  const cam = new T.PerspectiveCamera(48, W / H, 0.1, 200);
  cam.position.z = 12;
  cam.updateMatrixWorld();

  const PAL = [
    [224, 28, 48],
    [236, 188, 90],
    [52, 34, 42],
    [250, 224, 168],
  ];
  const CUTS = [
    "faceted_60",
    "bicone_swarovski",
    "diamond_brilliant",
    "emerald_octagon",
    "teardrop_briolette",
    "rondelle_crystal",
  ].map((name) => window.createCrystalGeometryByCut(name).attributes.position);

  const clamp = (x) => Math.max(0, Math.min(1, x));
  const lightDir = new V(-0.55, 0.68, 0.48).normalize();

  function buildGem(jewels, x, y, z, r, cutIdx, colorIdx, rx, ry, rz, alpha) {
    if (alpha <= 0.02) return;
    const geo = CUTS[cutIdx % CUTS.length];
    const rot = new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz));
    const pos = new V(x, y, z);
    const tint = PAL[colorIdx % PAL.length];
    const eye = cam.position.clone().sub(pos).normalize();
    const faces = [];

    for (let j = 0; j < geo.count; j += 3) {
      const p0 = new V().fromBufferAttribute(geo, j).applyQuaternion(rot);
      const p1 = new V().fromBufferAttribute(geo, j + 1).applyQuaternion(rot);
      const p2 = new V().fromBufferAttribute(geo, j + 2).applyQuaternion(rot);
      const normal = p1.clone().sub(p0).cross(p2.clone().sub(p0)).normalize();
      let f = normal.dot(eye);
      if (f < 0) normal.negate();
      const ref = eye.clone().negate().reflect(normal);
      const h = ref.y * 0.55 + ref.x * 0.32 + ref.z * 0.15;
      const streak = Math.exp(-((h - 0.37) ** 2) * 110) + 0.46 * Math.exp(-((h + 0.58) ** 2) * 200);
      const spec = 0.88 * streak + 0.28 * (1 - Math.abs(f)) ** 3 + 0.48 * Math.max(0, ref.dot(lightDir)) ** 9;
      const sparkle = 0.44 + 0.34 * Math.sin(ref.x * 7 + ref.z * 6) + 0.28 * ref.y + 0.18 * Math.abs(f);
      const rgb = tint.map((v, idx) => Math.round(255 * clamp(0.04 + (v / 255) * sparkle + spec * [1, 0.94, 0.84][idx])));

      const pts = [p0, p1, p2].map((pt) => {
        pt.multiplyScalar(r).add(pos).project(cam);
        return [(1 + pt.x) * (W / 2), (1 - pt.y) * (H / 2), pt.z];
      });
      const depth = -(pts[0][2] + pts[1][2] + pts[2][2]);
      faces.push([depth, rgb[0], rgb[1], rgb[2], pts[0][0], pts[0][1], pts[1][0], pts[1][1], pts[2][0], pts[2][1]]);
    }
    faces.sort((a, b) => a[0] - b[0]);
    const center = pos.clone().project(cam);
    jewels.push([z, (1 + center.x) * (W / 2), (1 - center.y) * (H / 2), (1180 * r) / (12 - z), alpha, faces, tint]);
  }

  window.__renderCrystals = function (t) {
    ctx.clearRect(0, 0, W, H);
    const cuts = window.__cortes || [];
    const dur = window.__duracao || 37.0;
    const endFade = clamp((dur - 0.5 - t) * 2.2);
    const isCTA = t >= 30.1;

    let nearest = 99;
    let nearestSign = 1;
    for (let i = 0; i < cuts.length; i++) {
      const [ct, dir] = cuts[i];
      const d = t - ct;
      if (Math.abs(d) < Math.abs(nearest)) {
        nearest = d;
        nearestSign = dir;
      }
    }
    const boom = Math.exp(-((nearest / 0.25) ** 2));
    const jewels = [];

    // Cristais discretos na faixa superior/inferior ou nas laterais da tela final (nunca em cima do produto)
    if (isCTA) {
      for (const side of [-1, 1]) {
        for (let i = 0; i < 4; i++) {
          const phase = (t * 0.14 + i * 0.25 + (side + 1) * 0.08) % 1;
          const ang = phase * Math.PI * 2 + t * 0.45 + side * 0.7;
          const z = 1.4 * Math.sin(ang);
          const y = (-3.6 + phase * 7.2) * ((12 - z) / 12);
          const x = side * (2.68 + 0.15 * Math.cos(ang)) * ((12 - z) / 12);
          const r = 0.18 + 0.15 * ((Math.sin(ang) + 1) / 2);
          const fade = clamp(Math.min(phase, 1 - phase) * 7) * 0.75 * endFade;
          buildGem(jewels, x, y, z, r, i + (side > 0 ? 2 : 0), [0, 1, 2, 3][i], ang + t * 0.45, t * 1.35 + i, side * ang * 0.5, fade);
        }
      }
    } else {
      // Pequenos acentos nos cantos das faixas escuras (topo/rodapé) e nas extremas laterais de peças inteiras
      const showSideGems = t < 7.0 || t >= 26.2;
      if (showSideGems) {
        for (const side of [-1, 1]) {
          for (let i = 0; i < 2; i++) {
            const phase = (t * 0.12 + i * 0.5 + (side + 1) * 0.12) % 1;
            const ang = phase * Math.PI * 2 + t * 0.4 + side;
            const z = 1.2 * Math.sin(ang);
            const y = (-2.2 + phase * 4.4) * ((12 - z) / 12);
            const x = side * 2.86 * ((12 - z) / 12);
            const r = (0.14 + 0.1 * ((Math.sin(ang) + 1) / 2)) * (1 + 0.28 * boom);
            const fade = clamp(Math.min(phase, 1 - phase) * 6) * 0.55 * endFade;
            buildGem(jewels, x, y, z, r, i + (side > 0 ? 1 : 0), i % 2 ? 1 : 0, ang + t * 0.4, t * 1.2 + i, side * 0.4, fade);
          }
        }
      }
    }

    // Passagem cinematográfica de cristais 3D nas trocas de cena
    if (Math.abs(nearest) < 0.42) {
      for (let i = 0; i < 5; i++) {
        const q = (nearest + (2 - i) * 0.045) / 0.28;
        const z = 6.8 - 2.8 * q * q;
        const alpha = clamp((0.42 - Math.abs(nearest)) * 7.5) * 0.94;
        buildGem(
          jewels,
          nearestSign * q * 2.8,
          0.35 + q * 0.65 + (i - 2) * 0.55,
          z,
          [0.22, 0.4, 0.82, 0.36, 0.2][i],
          i % 2 ? 1 : 0,
          i % 2 ? 1 : 0,
          2.0 * q + i,
          2.2 * q,
          0.4 * q,
          alpha
        );
      }
    }

    jewels.sort((a, b) => a[0] - b[0]);

    for (const [, cx, cy, rad, alpha, faces, tint] of jewels) {
      ctx.save();
      ctx.globalAlpha = alpha;
      const g = ctx.createRadialGradient(cx, cy, rad * 0.08, cx, cy, rad * 1.45);
      g.addColorStop(0, `rgba(${tint[0]},${tint[1]},${tint[2]},0.22)`);
      g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(cx, cy, rad * 1.45, 0, Math.PI * 2);
      ctx.fill();

      for (const f of faces) {
        ctx.fillStyle = `rgb(${f[1]},${f[2]},${f[3]})`;
        ctx.beginPath();
        ctx.moveTo(f[4], f[5]);
        ctx.lineTo(f[6], f[7]);
        ctx.lineTo(f[8], f[9]);
        ctx.closePath();
        ctx.fill();
      }
      ctx.restore();
    }
  };
})();
