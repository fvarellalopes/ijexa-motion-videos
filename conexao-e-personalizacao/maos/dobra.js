// A guia das maos muda de forma ate a posicao da foto, como um fio de verdade: cada trecho gira no lugar e o comprimento
// nunca encolhe no caminho. Pontos: 0 e a firma, os outros sao as contas, em volta fechada.
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// PA e PC: [x,y,z] de cada ponto no comeco e no fim; TA: direcao do fio no comeco; M: meia largura de cada peca no comeco
export function dobra(PA, TA, PC, M, alto = .9, atraso = .3) {
  const n = PA.length, S = [], P = new Float64Array(n * 3), T = new Float64Array(n * 3), D = new Float64Array(n * 3), ca = [0, 0, 0], cc = [0, 0, 0];
  for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) { ca[k] += PA[i][k] / n; cc[k] += PC[i][k] / n; }
  for (let i = 0; i < n; i++) { const j = (i + 1) % n, a = [0, 1, 2].map(k => PA[j][k] - PA[i][k]), b = [0, 1, 2].map(k => PC[j][k] - PC[i][k]), la = Math.hypot(...a), lb = Math.hypot(...b);
    // quem precisa dar meia-volta gira saindo do plano: um lado da guia vem para a frente, o outro vai para tras
    S.push({ la, lb, ua: la > 1e-6 ? a.map(v => v / la) : TA[i], ub: b.map(v => v / lb), o: Math.min(i, n - i) / (n / 2), z: Math.max(-1, Math.min(1, Math.sin(2 * Math.PI * (i + .5) / n) * 3)) }); }
  return { P, T,
    passo(p, B) { // B: o quanto cada ponto ja existe, de 0 a 1
      const g = ss(0, 1, p), e = [0, 0, 0], m = [0, 0, 0], q = [0, 0, 0]; let tot = 0, peso = 0;
      for (let i = 0; i < n; i++) { const s = S[i], j = (i + 1) % n, f = ss(s.o * atraso, s.o * atraso + 1 - atraso, p), h = 4 * f * (1 - f) * alto * s.z, x = s.ua[0] * (1 - f) + s.ub[0] * f, y = s.ua[1] * (1 - f) + s.ub[1] * f, z = s.ua[2] * (1 - f) + s.ub[2] * f + h, l = Math.hypot(x, y, z) || 1;
        const w = M[i] * B[i] + M[j] * B[j], a = w === M[i] + M[j] ? s.la : w; s.L = a * (1 - g) + s.lb * w / (M[i] + M[j]) * g; D[3 * i] = x / l * s.L; D[3 * i + 1] = y / l * s.L; D[3 * i + 2] = z / l * s.L; tot += s.L; for (let k = 0; k < 3; k++) e[k] += D[3 * i + k]; }
      for (let i = 0; i < n; i++) { const w = lerp(1, B[i], 1 - g); peso += w; for (let k = 0; k < 3; k++) { P[3 * i + k] = q[k]; m[k] += q[k] * w; } for (let k = 0; k < 3; k++) q[k] += D[3 * i + k] -= e[k] * S[i].L / tot; }
      for (let i = 0; i < n; i++) { const a = (i + n - 1) % n; for (let k = 0; k < 3; k++) { P[3 * i + k] += this.ca[k] * (1 - g) + cc[k] * g - m[k] / peso; T[3 * i + k] = D[3 * a + k] + D[3 * i + k]; } }
      return P; },
    centro(B) { let t = 0; const c = [0, 0, 0]; for (let i = 0; i < n; i++) { t += B[i]; for (let k = 0; k < 3; k++) c[k] += PA[i][k] * B[i]; } this.ca = c.map(v => v / t); return this; } };
}
const lerp = (a, b, t) => a + (b - a) * t;
