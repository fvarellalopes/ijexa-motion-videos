// Vários fios juntos: em cada seção (entre uma firma ou entremeio e outro) eles correm soltos, torcidos ou em trança de três mechas.
export const FEIXE = { 2: [.52, 2, 0], 3: [.62, 3, 0], 5: [.9, 5, 0], 7: [1.06, 6, 1] }; // raio de cada fio em volta do centro, em diametros de conta, para as contas se encostarem
export const JEITOS = { s: 'soltos', t: 'torcidos', r: 'em trança' };
const MECHAS = { 3: [[0], [1], [2]], 5: [[0, 1], [2], [3, 4]], 7: [[0, 1], [2, 3, 4], [5, 6]] }, A = .9, B = .65, P = 8.4;
const grossa = f => f === 3 ? 1 : f === 5 ? 1.76 : 1.86; // diametro de cada mecha, em contas
export const meiaTranca = (f, mm) => mm * grossa(f) * (A + .5);
export const MAIS = 1.27; // a trança gasta mais conta que o fio reto
// seções na ordem do fio; de um lado e do outro da nuca o jeito é o mesmo
export function secoes(itens, firmas) {
  const l = []; let u = null, k = 0; for (const x of itens) { let corta = false; while (k < firmas.length && firmas[k] < x.s) { corta = true; k++; } if (x.f < 2) { u = null; continue; } if (!u || corta) l.push(u = { itens: [] }); u.itens.push(x); }
  l.forEach((q, i) => { q.lado = Math.min(i, l.length - 1 - i); }); return l;
}
export const jeitoDa = (jeito, k) => jeito[k % jeito.length] || 't';
// onde vai cada conta da trança: [fio, s, para o lado, para a frente, inclinacao, inclinacao]
export function tranca(itens) {
  const f = itens[0].f, M = MECHAS[f], a = itens[0], z = itens[itens.length - 1], s0 = a.s - a.h / 2, s1 = z.s + z.h / 2, L = s1 - s0, d = Math.max(...itens.map(x => x.mm)), D = d * grossa(f), voltas = Math.max(1, Math.round(L / (P * D) * 3) / 3), w = Math.PI * 2 * voltas / L, saida = itens.map(() => []);
  M.forEach((mecha, q) => mecha.forEach((k, j) => {
    const n = mecha.length, r = n > 1 ? d * (n > 2 ? .6 : .52) : 0, onde = s => { const t = w * (s - s0) + q * Math.PI * 2 / 3, g = s / (d * 15) * Math.PI * 2 + j * Math.PI * 2 / n; return [A * D * Math.sin(t) + r * Math.cos(g), B * D * Math.sin(2 * t) + r * Math.sin(g)]; };
    const N = Math.max(8, Math.ceil(L / 1.5)), arco = [0]; let p = onde(s0); for (let i = 1; i <= N; i++) { const b = onde(s0 + L * i / N); arco.push(arco[i - 1] + Math.hypot(b[0] - p[0], b[1] - p[1], L / N)); p = b; }
    const S = arco[N], m = Math.max(itens.length, Math.round(S / (L / itens.length))); let i = 0; for (let c = 0; c < m; c++) { const al = (c + .5) / m * S; while (arco[i + 1] < al) i++; const s = s0 + L * (i + (al - arco[i]) / (arco[i + 1] - arco[i])) / N, [u, v] = onde(s), [u2, v2] = onde(s + .5); saida[Math.min(itens.length - 1, Math.floor(c * itens.length / m))].push([k, s, u, v, (u2 - u) * 2, (v2 - v) * 2]); }
  })); return saida;
}
