// Sons do prototipo e do montador (o montador importa este mesmo arquivo). Nada e baixado antes do toque em "Ligar som".
// Gerados por IA (audio do Codex, OpenAI) so com descricao em texto: sao sons de ambiente, nao gravacao nem toque ritual.
const BASE = '/assets/sons/', V = '?v=1';
const TRILHAS = { abertura: ['trilha-a-atabaques', .5, 53.833333, .66], montador: ['trilha-b-ambiente', .5, 51.627, .45] }; // arquivo, inicio e fim da volta em segundos, volume
// camadas da abertura: a forte anda junto com a calma, no mesmo compasso, e so o volume se cruza; a aura e a presenca da mao de luz
const CAMADAS = { forte: ['trilha-a-forte', .5, 53.833333, .80], aura: ['aura', .5, 8.5, .40] }; const nivelDe = { forte: 0, aura: 0 }, camada = {}; let compasso = 0;
const EFEITOS = { selo: ['selo-1'], conta: ['conta-1', 'conta-2', 'conta-3', 'conta-4'], cristal: ['cristal-1', 'cristal-2', 'cristal-3'], firma: ['firma-1', 'firma-2'], pingente: ['pingente-1', 'pingente-2'], punhado: ['punhado'], pronta: ['guia-pronta'], maos: ['maos'] };
let cx, out, musica, on = false, tique = 0, qual = 'abertura', trilhaPedida = false, efeitosPedidos = null; const buf = new Map(), ultimo = {};
const rnd = (a, b) => a + Math.random() * (b - a), ok = () => on && cx && cx.state === 'running';
async function baixa(n) { const r = await fetch(BASE + n + '.mp3' + V); if (!r.ok) throw 0; const d = await r.arrayBuffer(); return new Promise((s, f) => { const p = cx.decodeAudioData(d, s, f); if (p) p.catch(f); }); }
function efeitos() { return efeitosPedidos ||= Promise.all(Object.values(EFEITOS).flat().map(n => baixa(n).then(b => buf.set(n, b)))).catch(() => { efeitosPedidos = null; }); }
async function trilha() { // 0,5 s de sobra em cada ponta: a volta e feita por dentro do arquivo, sem emenda
  if (trilhaPedida) return; trilhaPedida = true;
  try { const [n, ini, fim, nivel] = TRILHAS[qual], b = await baixa(n), s = cx.createBufferSource(); musica = cx.createGain(); musica.gain.value = 0; s.buffer = b; s.loop = true; s.loopStart = ini; s.loopEnd = fim; s.connect(musica).connect(out); compasso = cx.currentTime + .03; s.start(compasso, ini); musica.gain.setTargetAtTime(nivel, cx.currentTime, .9); if (qual === 'abertura') for (const k in CAMADAS) sobe(k); }
  catch { trilhaPedida = false; } // sem rede: tenta de novo no proximo "Ligar som"
}
async function sobe(k) { // entra no ponto exato em que a trilha calma esta; se nao baixar, a calma segue sozinha
  try { const [n, ini, fim] = CAMADAS[k], b = await baixa(n), s = cx.createBufferSource(), g = cx.createGain(), t = cx.currentTime + .08, L = fim - ini; g.gain.value = 0; s.buffer = b; s.loop = true; s.loopStart = ini; s.loopEnd = fim; s.connect(g).connect(out); s.start(t, ini + (t - compasso) % L); camada[k] = g; mistura(); } catch {}
}
function mistura() { if (!cx) return; const t = cx.currentTime, f = camada.forte ? nivelDe.forte : 0; for (const k in camada) camada[k].gain.setTargetAtTime(CAMADAS[k][3] * (k === 'forte' ? Math.sin(f * Math.PI / 2) : nivelDe[k]), t, .22); if (camada.forte && musica) musica.gain.setTargetAtTime(TRILHAS[qual][3] * Math.cos(f * Math.PI / 2), t, .22); }
function toca(tipo, v = 1, pan = 0, atraso = 0) {
  if (!ok()) return; const l = EFEITOS[tipo].filter(n => buf.has(n)); if (!l.length) return; let n = l[Math.floor(Math.random() * l.length)]; if (l.length > 1 && n === ultimo[tipo]) n = l[(l.indexOf(n) + 1) % l.length]; ultimo[tipo] = n;
  const s = cx.createBufferSource(), g = cx.createGain(); s.buffer = buf.get(n); s.playbackRate.value = l.length > 1 ? rnd(.95, 1.05) : 1; g.gain.value = v; s.connect(g); if (cx.createStereoPanner) { const p = cx.createStereoPanner(); p.pan.value = pan; g.connect(p).connect(out); } else g.connect(out); s.start(cx.currentTime + atraso);
}
export const som = {
  get on() { return on; }, get estado() { return { ctx: cx?.state, prontos: buf.size, trilha: !!musica, nivel: musica?.gain.value ?? 0, tempo: cx?.currentTime ?? 0 }; }, get mesa() { return { cx, out }; },
  usa(t) { qual = t; },
  // forca dos atabaques e presenca da aura, de 0 a 1, conforme a rolagem
  cena(forte, aura) { if (Math.abs(forte - nivelDe.forte) < .02 && Math.abs(aura - nivelDe.aura) < .02 && (forte > 0 || !nivelDe.forte) && (aura > 0 || !nivelDe.aura)) return; nivelDe.forte = forte; nivelDe.aura = aura; mistura(); }, get camadas() { return { ...nivelDe, prontas: Object.keys(camada), g: Object.fromEntries(Object.entries(camada).map(([k, g]) => [k, g.gain.value])), calma: musica?.gain.value }; },
  selo(v = .9) { const g = .1041667, d = cx && compasso ? (g - ((cx.currentTime - compasso - .04) % g + g) % g) % g : 0; toca('selo', v, 0, d); }, // espera o proximo toque do atabaque, no maximo um decimo de segundo
  async set(v) {
    if (v && !cx) { cx = new (window.AudioContext || window.webkitAudioContext)(); out = cx.createGain(); out.gain.value = 0; const c = cx.createDynamicsCompressor(); c.threshold.value = -14; out.connect(c).connect(cx.destination); }
    try { if (v && navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {} // iPhone: toca mesmo com a chave lateral no silencioso, porque a pessoa pediu
    on = v; if (!cx) return; if (v) await cx.resume(); const t = cx.currentTime; out.gain.cancelScheduledValues(t); out.gain.setTargetAtTime(v ? .85 : 0, t, .12);
    if (v) { trilha(); await Promise.race([efeitos(), new Promise(r => setTimeout(r, 2500))]); } else setTimeout(() => { if (!on) cx.suspend(); }, 700);
  },
  pausa(p) { if (cx && on) p ? cx.suspend() : cx.resume(); },
  conta(v = 1, pan = 0) { if (!ok() || cx.currentTime - tique < .05) return; tique = cx.currentTime; toca('conta', rnd(.3, .6) * v, pan); }, // muitas contas seguidas nao viram barulho
  cristal(v = .6, pan = 0) { toca('cristal', v, pan); }, firma(v = .75) { toca('firma', v); }, pingente(v = .7, pan = 0) { toca('pingente', v, pan); }, punhado(v = .55) { toca('punhado', v); }, toque(v = .9) { toca('maos', v); }, fecho(v = .75, atraso = 0) { toca('pronta', v, 0, atraso); },
};
// botao "Ligar som", igual nas duas paginas; a escolha vale para as duas
export function botaoSom(b, aoLigar) {
  if (!b) return; const tx = b.querySelector('span'); if (!(window.AudioContext || window.webkitAudioContext)) { b.hidden = true; return; }
  const mostra = v => { b.setAttribute('aria-pressed', v); if (tx) tx.textContent = v ? 'Som ligado' : 'Ligar som'; b.setAttribute('aria-label', v ? 'Desligar o som' : 'Ligar o som'); }, troca = async v => { mostra(v); await som.set(v); if (v && som.on) aoLigar(); };
  b.addEventListener('click', () => { const v = !som.on; try { localStorage.setItem('cdi-som', v ? '1' : '0'); } catch {} troca(v); }); document.addEventListener('visibilitychange', () => som.pausa(document.hidden));
  // quem ja ligou antes volta com som no primeiro toque; o navegador nao deixa tocar antes disso
  let quis = false; try { quis = localStorage.getItem('cdi-som') === '1'; } catch {} if (quis) { const f = e => { if (e.target.closest?.('#convite')) return; removeEventListener('pointerup', f); removeEventListener('keyup', f); let v = '1'; try { v = localStorage.getItem('cdi-som'); } catch {} if (v === '1' && !som.on && !b.contains(e.target)) troca(true); }; addEventListener('pointerup', f); addEventListener('keyup', f); }
}
