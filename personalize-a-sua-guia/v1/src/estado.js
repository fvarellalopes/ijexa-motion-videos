import { secoes, jeitoDa, JEITOS, MAIS } from './feixe.js';
export { jeitoDa, JEITOS };
// Montagem: o que esta no fio, em dados. Nao depende de tela.
export const CATALOGO = { pecas: [], cores: {}, entidades: [], tamanhos: {} };
export const porId = new Map(), porCod = new Map();
let falta = new Set(), extras = {};
export let estoqueLido = false;
export function carrega(cat) {
  Object.assign(CATALOGO, cat); porId.clear(); porCod.clear();
  for (const p of cat.pecas) { porId.set(p.id, p); porCod.set(p.cod, p); }
}
export function estoque(d) { falta = new Set(d && d.falta || []); extras = d && d.tamanhos || {}; estoqueLido = !!d; }
// tamanhos possiveis de uma peca, em mm; o dono pode acrescentar outros no painel
export const FIRMA_MM = { d: 10.8, h: 20.8 };
export const hFirma = id => porId.get(id)?.h || FIRMA_MM.h; // comprimento da firma no fio
export const fixo = p => p.mms ? 0 : p.mm || (p.tipo === 'firma' ? (p.prop ? Math.round(hFirma(p.id) / p.prop * 10) / 10 : FIRMA_MM.d) : 0); // peca de medida unica
export const tamanhos = p => p.mms || (fixo(p) ? [fixo(p)] : [...new Set([...(CATALOGO.tamanhos[p.tipo] || [8]), ...(extras[p.tipo] || [])])].sort((a, b) => a - b));
// rosas: quatro tamanhos com nome. tams fica na peca que aparece na lista; dentro aponta para ela quando o tamanho tem foto propria
export const TAMS = [['pequena', 'pequenas'], ['média', 'médias'], ['grande', 'grandes'], ['bem grande', 'bem grandes']];
export const mae = p => p.dentro ? porId.get(p.dentro) : p;
export const qualTam = (id, mm) => { const p = porId.get(id), t = p && mae(p).tams; return t ? t.findIndex(([i, m]) => i === id && m === mm) : -1; };
const comNome = (id, mm, n) => { const k = qualTam(id, mm); return k < 0 ? '' : ' ' + TAMS[k][n > 1 ? 1 : 0]; };
const medida = (p, mm) => { const n = parseFloat(String(mm).replace('p', '.')); return p.mms ? (p.mms.includes(n) ? n : p.mm) : fixo(p) || (n >= 2 && n <= 40 ? n : 8); }; // medida vinda do link
export const chave = (id, mm) => { const p = porId.get(id); if (p && qualTam(id, mm) >= 0) return mm === p.mm ? id : `${id}@${mm}`; return p && !p.mm && p.tipo !== 'pingente' && p.tipo !== 'firma' ? `${id}@${mm}` : id; };
export const temEstoque = (id, mm) => porId.has(id) && !falta.has(chave(id, mm));
export const algumTamanho = p => p.tipo === 'pingente' || p.tipo === 'firma' || tamanhos(p).some(mm => temEstoque(p.id, mm));

export const LIMITE = 900;
export const doFio = (x, k) => x.c && x.f > 1 ? x.c[k % x.c.length] : x.id; // peca de cada fio
export const daCorda = p => p.forma === 'micanga' || p.forma === 'facetada' || p.forma === 'bola'; // contas lisas que podem tecer a corda
export const repete = m => !m.esp && !m.volta; // modelo de sequencia curta: repete ate fechar
export const FIOS = [1, 2, 3, 5, 7], MAXF = 21;
// lugares de pingente, da esquerda para a direita de quem olha; mm = distancia do meio, seguindo o fio
export const LUGARES = [['x', 'Alto, à esquerda', 'no alto, à esquerda', 330], ['a', 'Meio, à esquerda', 'no meio, à esquerda', 165], ['e', 'Esquerda', 'à esquerda', 62], ['c', 'Centro', 'no centro', 0], ['d', 'Direita', 'à direita', -62], ['b', 'Meio, à direita', 'no meio, à direita', -165], ['y', 'Alto, à direita', 'no alto, à direita', -330]];
export const PK = ['c', 'e', 'd', 'a', 'b', 'x', 'y'], ondeMm = Object.fromEntries(LUGARES.map(l => [l[0], l[3]]));
const semPing = () => Object.fromEntries(PK.map(k => [k, null]));
export const vazio = () => ({ L: 120, seq: [], rep: false, firma: null, ping: semPing(), troca: {}, ent: null, sem: '', fios: 1, jeito: 't', nf: 1, corda: null, esp: false, mod: null }); // fios: quantos correm juntos; jeito: uma letra por secao, da nuca para o centro, repetindo (t torcidos, s soltos, r tranca); nf: firmas iguais espalhadas; corda: {a, b, cm, t} de micangas na nuca (t: l lisa, e espiral, r rede); esp: a sequencia desce da nuca ao centro e o outro lado e o espelho
// // sem: 'p' e 'f' = decidiu ficar sem pingente ou sem firma
let ALT = () => .7; export const usaFormas = f => { ALT = id => { const p = porId.get(id); return p.prop || f[p.forma].alt; }; };
export const espessura = (id, mm) => porId.get(id)?.tipo === 'firma' ? hFirma(id) : ALT(id) * mm;
// em quantos fios a peca corre. f guarda a escolha da pessoa; sem ela, firma, peca de forma propria e conta grande juntam os fios num so
export const seqDe = m => m.seq.map(([id, mm, n, f, c]) => { const o = { id, mm, n }; if (f !== undefined) o.f = f; if (c) o.c = [...c]; return o; }); // modelo do catalogo -> sequencia
export const fiosDe = (x, st) => { if (x.f !== undefined) return x.f; const p = porId.get(x.id); return p.tipo === 'firma' || p.forma === 'foto' || p.forma === 'giro' || x.mm >= 10 ? 1 : st.fios || 1; };
export const preso = st => st.rep || st.esp; // a lista do fio nao e a propria sequencia: mexer numa conta vira troca avulsa
const doGrupo = (g, o) => { if (g.f !== undefined) o.f = g.f; if (g.c) o.c = [...g.c]; return o; };

export function agrupa(itens) { const g = []; for (const x of itens) { const u = g[g.length - 1]; if (u && u.id === x.id && u.mm === x.mm && u.f === x.f && String(u.c || '') === String(x.c || '')) u.n++; else g.push(doGrupo(x, { id: x.id, mm: x.mm, n: 1 })); } return g; }
export const abre = seq => { const l = []; seq.forEach((g, gi) => { for (let i = 0; i < g.n; i++) l.push(doGrupo(g, { id: g.id, mm: g.mm, g: gi })); }); return l; };
export function expande(st) {
  const hf = st.firma ? hFirma(st.firma) : 0, nf = st.firma ? Math.max(1, st.nf || 1) : 0, cd = st.corda ? st.corda.cm * 10 : 0;
  const base = abre(st.seq), comp = base.reduce((a, x) => a + espessura(x.id, x.mm), 0), vao = st.L * 10 - nf * hf - cd, partes = cd ? Math.max(1, nf - 1) : Math.max(1, nf);
  let itens = [], voltas = 1, resto = 0, curta = false;
  if (st.esp && base.length) { // metade da nuca ao centro e o espelho; a ultima peca, se for uma so, fica no meio
    let m = [...base]; const so = () => m.length > 1 && (m[m.length - 1].id !== m[m.length - 2].id || m[m.length - 1].mm !== m[m.length - 2].mm), larg = l => l.reduce((a, x) => a + espessura(x.id, x.mm), 0);
    if (st.rep) { voltas = Math.max(1, Math.round(vao / 2 / comp)); m = []; for (let i = 0; i < voltas && m.length + base.length <= LIMITE / 2; i++) m.push(...base); while (m.length > 1 && larg(m) * 2 > vao + 40) m.pop(); while (larg(m) * 2 < vao - 24 && m.length < LIMITE / 2) m.push(base[m.length % base.length]); }
    itens = [...m, ...m.slice(0, so() ? -1 : undefined).reverse()].map(x => ({ ...x }));
  } else if (st.rep && base.length) {
    if (comp <= 110) { curta = true; const q = vao / comp, teto = Math.floor(LIMITE / base.length) || 1; voltas = Math.max(1, Math.min(Math.round(q), teto)); if (partes > 1) { const v = Math.round(q / partes) * partes; if (v > 0 && v <= teto && Math.abs(v - q) * comp <= 45) voltas = v; } /* mesma quantidade entre uma firma e outra */ for (let i = 0; i < voltas; i++) for (const x of base) itens.push({ ...x }); }
    else { let s = 0; voltas = Math.max(1, Math.floor(vao / comp)); for (let i = 0; itens.length < LIMITE; i++) { const x = base[i % base.length], e = espessura(x.id, x.mm); if (s + e / 2 > vao && i >= base.length) break; s += e; itens.push({ ...x }); } resto = itens.length - voltas * base.length; }
  } else itens = base.map(x => ({ ...x }));
  itens.forEach((x, i) => { x.i = i; }); const cheios = itens.length;
  const final = []; for (const x of itens) { if (x.i in st.troca) { const t = st.troca[x.i]; if (!t) continue; const y = { ...x, id: t.id, mm: t.mm, avulsa: true }; delete y.f; delete y.c; final.push(y); } else final.push(x); }
  const usado = final.reduce((a, x) => a + espessura(x.id, x.mm), 0) + nf * hf + cd, cheio = st.rep && cheios > 0 || usado >= st.L * 10 - (st.esp ? 26 : 4), fio = cheio ? usado : Math.max(st.L * 10, usado);
  // onde cada peca fica: s em mm a partir da nuca. As firmas iguais dividem o fio por igual; com corda, vao de uma ponta dela ate a outra
  const firmas = []; let s = cd ? cd / 2 : 0, k = 0, u = 0; const alvo = k => cd ? cd / 2 + hf / 2 + (nf > 1 ? k * (fio - cd - hf) / (nf - 1) : 0) : k * fio / nf, corte = k => curta ? Math.round(k * voltas / partes) * base.length : Math.round(k * cheios / partes);
  const poeF = () => { if (!cd && !k) { firmas.push(0); s = hf / 2; } else { firmas.push(s + hf / 2); s += hf; } k++; };
  if (st.esp && !cheio) { if (cd && nf) poeF(); else if (nf) { poeF(); } s += (fio - usado) / 2; } // a folga que sobra fica dividida, para o centro continuar no centro
  for (const x of final) { while (k < nf && (st.rep && !st.esp ? x.i >= corte(k) : s + hf / 2 >= alvo(k) - 1)) poeF(); const e = espessura(x.id, x.mm); x.s = s + e / 2; x.h = e; s += e; u++; }
  while (k < nf) { if (!cheio) s = Math.max(s, alvo(k) - (k || cd ? hf / 2 : 0)); poeF(); }
  for (const x of final) x.f = fiosDe(x, st); const sec = secoes(final, firmas); for (const q of sec) { q.j = jeitoDa(st.jeito, q.lado); if (q.j === 'r' && q.itens[0].f < 3) q.j = 't'; for (const x of q.itens) x.j = q.j; } /* c: cor de cada fio, quando correm cores diferentes juntas */
  return { itens: final, voltas, resto, usado, cheio, fio, base: base.length, firmas, corda: cd, secoes: sec };
}
// guia de medida cheia que nao repete: muda a quantidade dos trechos longos, sempre na mesma proporcao, ate fechar no comprimento
export function estica(st) {
  const tol = st.esp ? 14 : 5, falta = () => st.L * 10 - expande({ ...st, troca: {} }).usado, ini = st.seq.map(g => g.n);
  for (let k = 0; k < 1200; k++) { const d = falta(), x = Math.sign(d); if (Math.abs(d) <= tol) return true; let b = -1, nota = 0; st.seq.forEach((g, i) => { if (ini[i] < 3 || g.n + x < 2) return; const v = d > 0 ? ini[i] / g.n : g.n / ini[i]; if (v > nota) { nota = v; b = i; } }); if (b < 0) break; st.seq[b].n += x; if (Math.abs(falta()) >= Math.abs(d)) { st.seq[b].n -= x; if (Math.abs(d) <= 26) return true; break; } }
  const l = abre(st.seq), base = [...l]; let k = 0, d = falta(); /* so pecas avulsas: tira ou continua o desenho pela nuca */ while (Math.abs(d) > tol && k < 600) { const q = [...l]; if (d < 0) { if (l.length < 3) break; !st.esp && k % 2 ? l.pop() : l.shift(); } else l.unshift({ ...base[base.length - 1 - (st.esp ? base.length - 1 - k % base.length : k % base.length)] }); k++; st.seq = agrupa(l); const n = falta(); if (n * d < 0 && Math.abs(n) >= Math.abs(d)) { st.seq = agrupa(q); break; } d = n; }
  return Math.abs(falta()) <= 30;
}
export const cabe = (st, id, mm) => { const e = expande({ ...st, rep: false }); return e.usado + espessura(id, mm) * (st.esp ? 1 : .5) <= st.L * 10 && e.itens.length < LIMITE; };

// texto
export const nomeQtd = (id, mm, n) => { const p = porId.get(id); return `${n} ${n > 1 ? p.plural : p.nome.toLowerCase()}${comNome(id, mm, n)}${p.tipo === 'firma' ? '' : ` de ${String(mm).replace('.', ',')} mm`}`; };
export const nomePeca = id => porId.get(id)?.nome || 'peça que não existe mais';
export function emFalta(st) {
  const f = new Map(); const ve = (id, mm) => { if (!temEstoque(id, mm)) f.set(chave(id, mm) || id, porId.get(id)?.tipo === 'pingente' || porId.get(id)?.tipo === 'firma' || !porId.has(id) ? nomePeca(id) : nomeQtd(id, mm, 1).slice(2).replace(/^./, x => x.toUpperCase())); };
  for (const g of st.seq) for (const i of g.c || [g.id]) ve(i, g.mm); for (const t of Object.values(st.troca)) t && ve(t.id, t.mm); if (st.firma) ve(st.firma); for (const p of Object.values(st.ping)) p && ve(p); if (st.corda) for (const i of [st.corda.a, st.corda.b]) ve(i, 4); return f;
}
const marca = (id, mm) => temEstoque(id, mm) ? '' : ' (em falta no site)';
const cm = mm => String(Math.round(mm / 10));
export function contagem(st) { const e = expande(st), m = new Map(); for (const x of e.itens) { for (let j = 0; j < x.f; j++) { const id = doFio(x, j), k = `${id}@${x.mm}`, o = m.get(k) || { id, mm: x.mm, n: 0 }; o.n += x.j === 'r' && x.f > 2 ? MAIS : 1; m.set(k, o); } } for (const o of m.values()) o.n = Math.round(o.n); return [...m.values()].sort((a, b) => b.n - a.n); }
const misto = (g, st) => { const f = fiosDe(g, st), m = new Map(); for (let k = 0; k < f; k++) { const i = doFio({ ...g, f }, k); m.set(i, (m.get(i) || 0) + 1); } return `trecho de ${g.n} ${g.n > 1 ? 'contas' : 'conta'} de ${String(g.mm).replace('.', ',')} mm com ` + [...m].map(([i, n]) => `${n} ${n > 1 ? 'fios' : 'fio'} de ${porId.get(i).nome.toLowerCase()}${marca(i, g.mm)}`).join(', '); };
export const descreve = (g, st) => g.c && fiosDe(g, st) > 1 ? misto(g, st) : nomeQtd(g.id, g.mm, g.n) + (fiosDe(g, st) > 1 ? ` × ${fiosDe(g, st)} fios` : '');
const deOnde = s => { for (const e of CATALOGO.entidades) for (const m of e.modelos || []) if (m.fonte === s) return m.fonteNome; };
// "soltos, que se juntam..." ou secao por secao, da nuca ao centro
export function txtSecoes(e) {
  const m = Math.ceil(e.secoes.length / 2), l = e.secoes.slice(0, m).map(q => JEITOS[q.j]); if (new Set(l).size < 2) return `${l[0] || 'juntos'}${e.secoes.length > 1 ? `, em ${e.secoes.length} seções unidas por firmas e entremeios` : ''}`;
  const g = []; l.forEach((n, i) => { const u = g[g.length - 1]; if (u && u[0] === n) u[2] = i + 1; else g.push([n, i + 1, i + 1]); }); return `em ${e.secoes.length} seções, unidas por firmas e entremeios. Da nuca ao centro, igual nos dois lados: ${g.map(([n, a, b]) => `${a === b ? `seção ${a}` : `seções ${a} a ${b}`} ${n === 'em trança' ? n : `com fios ${n}`}`).join(', ')}`;
}
export function receita(st, curta) { // curta: para a mensagem, que tem limite de tamanho
  const e = expande(st), l = [], n = st.ent && CATALOGO.entidades.find(x => x.slug === st.ent); if (n) l.push(`Para: ${n.nome}`); if (st.mod && deOnde(st.mod)) l.push(`Ponto de partida: ${deOnde(st.mod)}`);
  if (st.fios > 1) l.push(`Fios: ${st.fios} fios ${txtSecoes(e)}`);
  if (st.seq.length) l.push(st.esp ? `Sequência da nuca até o centro, igual nos dois lados${st.rep && e.voltas > 1 ? ', repetida até fechar' : ''}:` : st.rep ? `Sequência, repetida ${e.voltas > 1 ? e.voltas + ' vezes' : 'uma vez'}${e.resto > 0 ? ' e completada até fechar' : ''}:` : 'Sequência no fio:', ...(curta && st.seq.length > 18 ? st.seq.slice(0, 14) : st.seq).map(g => `• ${g.c && fiosDe(g, st) > 1 ? misto(g, st) : nomeQtd(g.id, g.mm, g.n)}${g.c && fiosDe(g, st) > 1 ? '' : (f => f > 1 ? ` em cada um dos ${f} fios` : st.fios > 1 ? ', juntando os fios' : '')(fiosDe(g, st))}${marca(g.id, g.mm)}`), ...(curta && st.seq.length > 18 ? [`• e mais ${st.seq.length - 14} trechos, que aparecem no link`] : []));
  else l.push('Contas: ainda não escolhi');
  const t = Object.entries(st.troca).map(([i, x]) => [+i, x]).sort((a, b) => a[0] - b[0]);
  if (t.length) l.push('Contas trocadas fora da sequência, contando a partir da firma e descendo pelo lado direito de quem olha a guia de frente:', ...t.slice(0, 24).map(([i, x]) => `• posição ${i + 1}: ${x ? nomeQtd(x.id, x.mm, 1).slice(2) + marca(x.id, x.mm) : 'sem conta'}`), ...(t.length > 24 ? [`• e mais ${t.length - 24}, que aparecem no link`] : []));
  if (st.corda) l.push(`Chicote (parte trançada da nuca)${{ l: '', e: ', em espiral', r: ', em rede' }[st.corda.t]}: ${st.corda.cm} cm, ${st.corda.a === st.corda.b ? '' : porId.get(st.corda.a).nome.toLowerCase() + ' e '}${porId.get(st.corda.b).nome.toLowerCase()}`);
  l.push(`${st.firma && st.nf > 1 ? st.nf + ' firmas iguais, espalhadas por igual' : 'Firma'}: ${st.firma ? nomePeca(st.firma) + marca(st.firma) : st.sem.includes('f') ? 'sem firma, por escolha' : 'ainda não escolhi'}`);
  const p = LUGARES.filter(([k]) => st.ping[k]).map(([k, , n]) => [k, n]); l.push(p.length ? 'Pingentes: ' + p.map(([k, n]) => `${nomePeca(st.ping[k])} ${n}${marca(st.ping[k])}`).join('; ') + (p.some(([k]) => k !== 'c') ? ' (lados de quem olha a guia de frente)' : '') : st.sem.includes('p') ? 'Pingente: sem pingente, por escolha' : 'Pingente: ainda não escolhi');
  l.push(e.cheio ? `Comprimento: cerca de ${cm(e.usado)} cm de fio aberto (${cm(e.usado / 2)} cm dobrado)` : `Comprimento: pensei em ${st.L} cm de fio aberto` + (st.seq.length ? ', e o esboço ainda não fecha o fio' : ''));
  const c = contagem(st); if (c.length) l.push(`Total: ${e.itens.some(x => x.f > 1) || st.corda ? 'cerca de ' : ''}${c.reduce((a, x) => a + x.n, 0)} contas${st.corda ? ', fora o chicote' : ''}. ` + c.map(x => nomeQtd(x.id, x.mm, x.n)).join(', ') + '.');
  return l;
}

// endereco: v1, partes separadas por ponto. Codigos curtos e fixos vem do catalogo.
const cod = id => porId.get(id)?.cod;
// blocos que se repetem viram x<vezes>x<tamanho>, para o link caber na mensagem
const aperta = l => { const o = []; for (let i = 0; i < l.length;) { let m = 0, tam = 0, vz = 1; for (let p = 1; p <= 40 && i + p * 2 <= l.length; p++) { let v = 1; while (i + p * (v + 1) <= l.length && l.slice(i, i + p).every((x, k) => x === l[i + p * v + k])) v++; const g = p * (v - 1) * 8 - 6; if (v > 1 && g > m) { m = g; tam = p; vz = v; } } if (m > 0) { o.push(`x${vz}x${tam}`, ...l.slice(i, i + tam)); i += tam * vz; } else o.push(l[i++]); } return o; };
const solta = l => { const o = []; for (let i = 0; i < l.length && o.length < LIMITE; i++) { const r = /^x(\d{1,3})x(\d{1,2})$/.exec(l[i]); if (r) { const b = l.slice(i + 1, i + 1 + +r[2]); for (let k = 0; k < +r[1] && o.length < LIMITE; k++) o.push(...b); i += b.length; } else o.push(l[i]); } return o; };
export function codifica(st) {
  const p = ['1', 'L' + st.L]; if (st.rep) p.push('R'); if (st.esp) p.push('M'); if (st.firma) p.push('F' + cod(st.firma)); if (st.firma && st.nf > 1) p.push('Q' + st.nf); if (st.fios > 1) p.push('N' + st.fios + st.jeito); if (st.corda) p.push(`C${cod(st.corda.a)}_${cod(st.corda.b)}_${st.corda.cm}_${st.corda.t}`); for (const k of PK) if (st.ping[k]) p.push('P' + k + cod(st.ping[k])); if (st.ent) p.push('E' + st.ent); if (st.mod) p.push('B' + st.mod); if (st.sem) p.push('X' + st.sem);
  if (st.seq.length) p.push('S' + aperta(st.seq.map(g => `${cod(g.id)}_${String(g.mm).replace('.', 'p')}_${g.n}${g.f === undefined && !g.c ? '' : '_' + (g.f ?? '')}${g.c ? '_' + g.c.map(cod).join('-') : ''}`)).join('~'));
  const t = Object.entries(st.troca); if (t.length) p.push('T' + t.map(([i, x]) => x ? `${i}_${cod(x.id)}_${String(x.mm).replace('.', 'p')}` : `${i}`).join('~')); return p.join('.');
}
export function decodifica(s) {
  const st = vazio(), avisos = []; if (!/^1\./.test(s) || s.length > 9000) return null;
  const id = c => { const p = porCod.get(c); if (!p) avisos.push(c); return p?.id; };
  for (const x of s.split('.').slice(1)) { const v = x.slice(1);
    if (x[0] === 'L') st.L = Math.min(200, Math.max(40, parseInt(v) || 120)); else if (x === 'R') st.rep = true; else if (x === 'M') st.esp = true;
    else if (x[0] === 'F') { const i = id(v); if (i && porId.get(i).tipo === 'firma') st.firma = i; } else if (x[0] === 'Q') st.nf = Math.min(MAXF, Math.max(1, parseInt(v) || 1)); else if (x[0] === 'N') { const n = parseInt(v); if (FIOS.includes(n)) st.fios = n; const j = v.replace(/[^str]/g, '').slice(0, 24); if (j) st.jeito = j; } else if (x[0] === 'C') { const [a, b, m, d] = v.split('_'), i = id(a), j = id(b); if (i && j && [i, j].every(q => daCorda(porId.get(q)))) st.corda = { a: i, b: j, cm: Math.min(80, Math.max(10, parseInt(m) || 30)), t: 'ler'.includes(d || 'x') ? d : 'l' }; }
    else if (x[0] === 'P' && PK.includes(v[0])) { const i = id(v.slice(1)); if (i && porId.get(i).tipo === 'pingente') st.ping[v[0]] = i; }
    else if (x[0] === 'X') st.sem = ['p', 'f'].filter(k => v.includes(k)).join(''); else if (x[0] === 'B') { if (deOnde(v)) st.mod = v; } else if (x[0] === 'E') { if (CATALOGO.entidades.some(e => e.slug === v)) st.ent = v; }
    else if (x[0] === 'S') { let t = 0; for (const g of solta(v.split('~').slice(0, LIMITE))) { const [c, mm, n, f, cs] = g.split('_'), i = id(c), q = Math.min(LIMITE - t, Math.max(1, parseInt(n) || 1)); if (i && porId.get(i).forma && q > 0) { const o = { id: i, mm: medida(porId.get(i), mm), n: q }; if (f && FIOS.includes(+f)) o.f = +f; if (cs) { const l = cs.split('-').slice(0, 7).map(id); if (l.every(q => q && daCorda(porId.get(q)))) o.c = l; } st.seq.push(o); t += q; } } }
    else if (x[0] === 'T') for (const g of v.split('~').slice(0, LIMITE)) { const [n, c, mm] = g.split('_'), k = parseInt(n); if (!(k >= 0 && k < LIMITE)) continue; if (!c) st.troca[k] = null; else { const i = id(c); if (i && porId.get(i).forma) st.troca[k] = { id: i, mm: medida(porId.get(i), mm) }; } } }
  return { st, avisos };
}
