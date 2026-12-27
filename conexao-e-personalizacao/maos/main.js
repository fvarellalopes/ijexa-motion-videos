// Contas de Ijexa · prototipo com cenas 3D ligadas a rolagem
// Bracos: malha e pele do MakeHuman (CC0). three.js (MIT).
import * as THREE from 'three';
import { loadBraco, makeRig, setPose, handFrame } from './braco.js';
import { OSSOS } from './ossos.js';
import NOS from './poses.json';
import { studioEnv } from './env.js';
import { beadGeometry, opaqueMaterial, shared } from './beads.js';
import GUIA from './guia.json';
import { som, botaoSom } from './som.js';
import { dobra } from './dobra.js';
import { captura } from './cap.js';
const uEscuro = { value: 0 };

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const root = document.documentElement;
let CALM = false; const CAP = new URLSearchParams(location.search);
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const RED = new THREE.Color(.60, .010, .028), BLACK = new THREE.Color(.012, .010, .012);

/* ---------- quadros da historia, em alturas de tela ---------- */
const K = { fecha: 2.50, vai: [3.36, 3.86], muda: [3.38, 4.74], foto: [4.70, 5.00], fim: 5.70 }; // selo; as maos viram luz; a propria guia muda de forma; a foto da peca assume no mesmo lugar

const palco = $('#palco'), view = $('#palco-view'), canvas = $('#gl'), foto = $('#foto-real'), fim = $('#fim'), fimView = $('#fim-view');
let W = innerWidth, H = innerHeight, HL = H, portrait = false, renderer, A, ready = false;

/* ---------- firma e medalhao da peca real, em unidades da foto (conta = 40) ---------- */
let texMed;
function pecas() {
  // firma: cilindro preto de cantos macios
  const pr = []; for (let i = 0; i <= 8; i++) { const a = i / 8 * Math.PI / 2; pr.push(new THREE.Vector2(19 + 8 * Math.sin(a), -44 - 8 * Math.cos(a))); } for (let i = 0; i <= 8; i++) { const a = i / 8 * Math.PI / 2; pr.push(new THREE.Vector2(19 + 8 * Math.cos(a), 44 + 8 * Math.sin(a))); } pr.unshift(new THREE.Vector2(6, -52)); pr.push(new THREE.Vector2(6, 52));
  const firma = new THREE.Mesh(new THREE.LatheGeometry(pr, 48), new THREE.MeshStandardMaterial({ color: 0x0b090a, roughness: .16, metalness: 0, envMapIntensity: 1.1 }));
  const bail = new THREE.Mesh(new THREE.TorusGeometry(13, 3.2, 14, 40), new THREE.MeshStandardMaterial({ color: 0xd9a441, metalness: 1, roughness: .28 }));
  if (!texMed) { texMed = new THREE.TextureLoader().load('/assets/prototipo/medalhao.webp'); texMed.colorSpace = THREE.SRGBColorSpace; texMed.anisotropy = 8; }
  const med = new THREE.Group(), pg = new THREE.PlaneGeometry(304 - 86.7, 1211.7 - 931.7);
  for (let i = 0; i < 9; i++) { const f = i === 0 || i === 8; const m = new THREE.Mesh(pg, new THREE.MeshStandardMaterial({ map: texMed, alphaTest: f ? .02 : .8, transparent: f, depthWrite: !f, side: 2, metalness: f ? .25 : .9, roughness: .42, color: f ? 0xffffff : 0xa06a1c, emissiveMap: texMed, emissive: 0xffffff, emissiveIntensity: f ? .28 : 0 })); m.position.z = (i - 4) * 1.5; med.add(m); }
  return { firma, bail, med };
}

/* ================= Cena A: as maos e o fio ================= */
const UMBRANCO = new THREE.Color(1, 1, 1), ZERO = [0, 0, 0], UM = new THREE.Vector3(1, 1, 1), ESPELHO = new THREE.Matrix4().makeScale(-1, 1, 1), a50 = 50 * Math.PI / 180;
const MAO = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 0, -1), new THREE.Vector3(Math.cos(a50), Math.sin(a50), 0), new THREE.Vector3(Math.sin(a50), -Math.cos(a50), 0)));
const NC = 25; // capsulas de contato: 15 falanges, 4 da palma, antebraco e 5 trechos da volta de contas
// a sequencia e a da peca da foto, a partir da firma: 98 contas ate o medalhao e 96 na volta, em grupos de sete vermelhas e sete pretas.
// nas maos a guia e mais curta: entram so alguns grupos inteiros, na mesma quantidade dos dois lados; os outros nascem quando ela muda de forma
const CONTAS = GUIA.filter(g => g[0] !== 'g'), NB = CONTAS.length, MED = 98, FIRMA = [822, 140], ARGOLA = [206, 905];
const GRUPO = (() => { let k = -1; return CONTAS.map((g, i) => (g[0] === 'r' && CONTAS[i - 1]?.[0] !== 'r' && k++, k)); })(), ORDEM = [[0, 6, 3, 1, 5, 2, 4], [7, 12, 10, 8, 11, 9, 13]];
const ouroFim = [.22, .50]; // onde o braco da entidade vira poeira, em metros a partir do punho

// a mao da entidade: metal que vira luz nas bordas, com veios claros correndo por dentro, e deixa ver atraves
const ALMA = `{ float nv=clamp(dot(normal,normalize(vViewPosition)),0.,1.),fr=pow(1.-nv,1.7); float vv=n3(vBase.xyz*44.+vec3(uTime*.10,-uTime*.28,0.)); vv=pow(1.-abs(2.*vv-1.),7.)*smoothstep(.34,.68,n3(vBase.xyz*21.-vec3(uTime*.09,0.,uTime*.05)));
outgoingLight+=vec3(1.,.74,.32)*(fr*.85+vv*.30)*uAlma; outgoingLight=mix(outgoingLight,outgoingLight*.72+vec3(.50,.31,.09),.30*uAlma+.08*uSelo);
diffuseColor.a=mix(1.,clamp(.76+fr*.3+vv*.2-.26*smoothstep(-.02,.22,vBase.w),0.,1.),min(uAlma,1.)); }`;
// a mao do medium continua de carne; no selo a luz entra pelos dedos e sobe pelo braco
const LIGADO = `{ float nv=clamp(dot(normal,normalize(vViewPosition)),0.,1.),fr=pow(1.-nv,1.9),fz=mix(-.24,.46,uSelo),ct=1.-smoothstep(.04,.17,vBase.w),rev=(1.-smoothstep(fz-.12,fz,vBase.w))*ct; float vv=n3(vBase.xyz*44.+vec3(uTime*.10,-uTime*.28,0.)); vv=pow(1.-abs(2.*vv-1.),9.)*smoothstep(.34,.68,n3(vBase.xyz*21.-vec3(uTime*.09,0.,uTime*.05))); float bn=ct*exp(-pow((vBase.w-fz+.05)/.035,2.))*smoothstep(0.,.08,uSelo)*(1.-smoothstep(.85,1.,uSelo));
outgoingLight+=vec3(1.,.66,.24)*(rev*(fr*.50+vv*.16)*smoothstep(0.,.2,uSelo)+bn*.42); }`;
const fundura = (corta = ouroFim[0]) => { const m = new THREE.MeshBasicMaterial({ transparent: true, colorWrite: false }); m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aBraco; varying float vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=aBraco;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vW;').replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\nif(vW>${corta.toFixed(2)}) discard;`); }; m.customProgramCacheKey = () => `fundura${corta}`; return m; };
// aura: cascas cada vez mais largas da propria mao, que se apagam na borda e ondulam devagar
const aura = (k, [folga, forca, dureza], luz) => { const m = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false, side: THREE.BackSide });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, luz);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aBraco; uniform float uTime; varying float vW,vF; varying vec3 vNo,vVi;').replace('#include <begin_vertex>', `#include <begin_vertex>\nvW=aBraco; vF=.5+.5*sin(position.x*70.+uTime*1.1)*sin(position.y*62.-uTime*1.9+position.z*55.); transformed+=normal*${folga.toFixed(4)}*(.55+.9*vF);`).replace('#include <project_vertex>', '#include <project_vertex>\nvNo=transformedNormal; vVi=-mvPosition.xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uAlma,uSelo,uVai; varying float vW,vF; varying vec3 vNo,vVi;').replace('#include <opaque_fragment>', `float nv=abs(dot(normalize(vNo),normalize(vVi))); float a=pow(nv,${dureza.toFixed(2)})*${forca.toFixed(2)}*(.7+.5*vF);
${k ? 'a*=uAlma*(1.+.35*uSelo)*(1.-smoothstep(.10,.42,vW)); vec3 cor=mix(vec3(.96,.70,.26),vec3(1.,.95,.76),clamp(.25+.75*uSelo,0.,1.));' : 'float fz=mix(-.24,.46,uSelo); a*=1.15*smoothstep(0.,.15,uSelo)*(1.-smoothstep(fz-.14,fz,vW))*(1.-smoothstep(.04,.18,vW)); vec3 cor=vec3(1.,.93,.70);'}
outgoingLight=cor; diffuseColor.a=clamp(a*(1.-uVai),0.,1.);\n#include <opaque_fragment>`).replace('#include <colorspace_fragment>', ''); }; m.customProgramCacheKey = () => `aura${k}${folga}`; return m; };
const SELO = `varying vec2 vU; uniform float uA,uF,uTime; float h(float x){ return fract(sin(x*91.7)*43758.5453); } float n(float x){ float i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(h(i),h(i+1.),f); }
void main(){ float d=length(vU)*2.,g=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5,an=atan(vU.y,vU.x)/6.2831853+.5;
float miolo=pow(max(0.,1.-d*1.15),2.4); float raio=mix(n(an*46.+uTime*.10),n(an*46.-46.+uTime*.10),smoothstep(.96,1.,an))*mix(n(an*17.-uTime*.07),n(an*17.-17.-uTime*.07),smoothstep(.96,1.,an));
float a=uA*(miolo*.95+raio*pow(max(0.,1.-d),1.5)*.85); float R=1.05*(1.-pow(1.-uF,2.0)); float onda=(exp(-pow((d-R)/(.018+.05*uF),2.))+.35*smoothstep(R-.34,R,d)*step(d,R))*pow(1.-uF,1.3)*step(uF,.999); a+=onda*1.1*(1.-smoothstep(.85,1.,d));
gl_FragColor=vec4(mix(vec3(1.,.90,.62),vec3(1.,.985,.92),clamp(a,0.,1.)),clamp(a+g*.014*step(.001,a),0.,1.)); }`;
const FAISCA_V = `attribute float aR; uniform float uF,uPx,uR; varying float vA; void main(){ float t=clamp(uF*1.25-aR*.2,0.,1.),e=1.-pow(1.-t,3.); vec3 p=position*e*uR; p.y+=t*t*.03; vA=smoothstep(0.,.04,t)*pow(1.-t,1.2)*(.6+.4*sin(aR*80.+uF*30.)); vec4 m=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m; gl_PointSize=uPx*(.0016+aR*aR*.0042)/-m.z; }`;
const FAISCA_F = `varying float vA; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=(smoothstep(1.,.0,d)*.55+smoothstep(.42,.2,d))*vA; gl_FragColor=vec4(mix(vec3(.93,.62,.16),vec3(1.,.96,.80),smoothstep(.6,.1,d)),min(a,1.)); }`;

class Hands {
  constructor(geo, pele, env) {
    this.scene = new THREE.Scene(); this.scene.environment = env; this.cam = new THREE.PerspectiveCamera(30, 1, .002, 10);
    const key = new THREE.DirectionalLight(0xfff0d8, 2.6); key.position.set(.6, 1.4, 1.4); this.scene.add(key);
    const rim = new THREE.DirectionalLight(0xffd59a, 1.5); rim.position.set(-1, .4, -1); this.scene.add(rim);
    this.par = new THREE.Group(); this.scene.add(this.par); this.geo = geo; this.luz = { uTime: shared.uTime, uAlma: { value: 1 }, uSelo: { value: 0 }, uVai: { value: 0 } }; // uAlma: o quanto a entidade e luz; uSelo: 0 separados, 1 a luz ja tomou a mao do medium; uVai: as duas maos juntas viram luz e somem
    this.hands = [0, 1].map(k => {
      const rig = makeRig(), mat = k ? new THREE.MeshStandardMaterial({ color: 0xdda63e, metalness: 1, roughness: .3, envMapIntensity: 1.15, bumpMap: pele, bumpScale: .6, transparent: true })
        : new THREE.MeshPhysicalMaterial({ map: pele, color: 0xfff2e6, roughness: .5, envMapIntensity: .8, bumpMap: pele, bumpScale: 1.2, sheen: .35, sheenRoughness: .5, sheenColor: 0xffb27a, transparent: true });
      const cut = { value: k }, time = shared.uTime, ca = { value: Array.from({ length: NC }, () => new THREE.Vector4(9, 9, 9, .01)) }, cb = { value: Array.from({ length: NC }, () => new THREE.Vector4(9, 9, 9, 0)) };
      mat.onBeforeCompile = s => { s.uniforms.uCut = cut; s.uniforms.uTime = time; s.uniforms.uCa = ca; s.uniforms.uCb = cb; s.uniforms.uAlma = this.luz.uAlma; s.uniforms.uSelo = this.luz.uSelo; s.uniforms.uVai = this.luz.uVai;
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aBraco; varying vec4 vBase; varying vec3 vMundo;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvBase=vec4(position,aBraco);').replace('#include <project_vertex>', '#include <project_vertex>\nvMundo=(modelMatrix*vec4(transformed,1.)).xyz;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec4 vBase; varying vec3 vMundo; uniform float uCut,uTime,uAlma,uSelo,uVai; uniform vec4 uCa[${NC}],uCb[${NC}];
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
          .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
float ds=n3(vBase.xyz*150.+vec3(0.,uTime*.25,0.))*.65+n3(vBase.xyz*420.)*.35; float edge=smoothstep(${ouroFim[0].toFixed(2)},${ouroFim[1].toFixed(2)},vBase.w)*uCut; if(ds<edge*1.05) discard;`)
          .replace('#include <opaque_fragment>', `${k ? 'outgoingLight+=vec3(.070,.033,.007)*(1.-smoothstep(0.,.32,dot(outgoingLight,vec3(.3,.6,.1))));' : ''}${k ? 'float unha=1.-smoothstep(.0050,.0095,distance(vBase.xyz,vec3(.4230,.1886,.3030))); outgoingLight=mix(outgoingLight,max(outgoingLight,outgoingLight*.55+vec3(.40,.185,.028)),unha);' : ''}{ vec3 nw=inverseTransformDirection(normal,viewMatrix); float luz=1.,cor=0.;
for(int i=0;i<${NC};i++){ vec3 a=uCa[i].xyz,e=uCb[i].xyz-a,w=vMundo-a; float t=clamp(dot(w,e)/max(dot(e,e),1e-9),0.,1.); vec3 v=e*t-w; float l=length(v),d=max(l-uCa[i].w,0.),face=clamp(dot(nw,v/max(l,1e-6))*.65+.45,0.,1.); float c=uCb[i].w*face; luz*=1.-c*(.80*exp(-d/.0045)+.26*exp(-d/.014)); cor=max(cor,c*exp(-d/.010)); }
outgoingLight*=mix(${k ? 'mix(vec3(.30,.15,.045),vec3(.62,.44,.26),unha)' : 'vec3(.20,.075,.04)'},vec3(1.),luz);${k ? ' outgoingLight+=vec3(.30,.115,.045)*cor*.55*luz;' : ' outgoingLight+=vec3(.42,.26,.06)*cor*.22*luz;'} }
outgoingLight=mix(outgoingLight,vec3(.98,.66,.24),smoothstep(0.,.55,edge)*.82);
outgoingLight+=vec3(1.,.62,.18)*smoothstep(.14,.0,ds-edge*1.05)*step(.001,edge)*1.6;
${k ? ALMA : LIGADO}
{ float nf=clamp(dot(normal,normalize(vViewPosition)),0.,1.); outgoingLight=mix(outgoingLight,outgoingLight*.5+mix(vec3(3.,2.5,1.7),vec3(1.25,.80,.30),smoothstep(.15,.95,nf)),smoothstep(0.,.55,uVai)); diffuseColor.a*=(1.-uVai)*mix(1.,1.-.65*nf,smoothstep(0.,.6,uVai)); }
#include <opaque_fragment>`); };
      const m = new THREE.SkinnedMesh(geo, mat); m.frustumCulled = false; m.add(rig.bones[0]); m.bind(rig.skeleton, new THREE.Matrix4()); m.renderOrder = k * 3;
      const g = new THREE.Group(); g.matrixAutoUpdate = false; g.add(m); this.par.add(g);
      const outra = (mt, ordem) => { const x = new THREE.SkinnedMesh(geo, mt); x.frustumCulled = false; x.bind(rig.skeleton, new THREE.Matrix4()); x.renderOrder = ordem; g.add(x); return x; };
      const frente = outra(k ? fundura() : fundura(9), k ? 2 : -.5); if (!k) frente.visible = false; // so a frente da mao translucida aparece, sem os dedos de tras; a do medium so precisa disso quando some
      const auras = (portrait ? [[.0035, .46, 1.0], [.010, .32, 1.2], [.020, .24, 1.5]] : [[.0035, .44, 1.0], [.009, .30, 1.2], [.016, .22, 1.4], [.026, .16, 1.7]]).map(a => outra(aura(k, a, this.luz), 1));
      return { rig, m, g, k, auras, frente, ca: ca.value, cb: cb.value };
    });
    this.beads = new THREE.InstancedMesh(beadGeometry(), opaqueMaterial(true), NB); this.beads.frustumCulled = false; this.scene.add(this.beads);
    const col = new Float32Array(NB * 3); CONTAS.forEach((g, i) => (g[0] === 'k' ? BLACK : RED).toArray(col, i * 3));
    this.beads.geometry.setAttribute('aColor', new THREE.InstancedBufferAttribute(col, 3)); this.beads.geometry.setAttribute('aU', this.aU = new THREE.InstancedBufferAttribute(new Float32Array(NB), 1));
    this.thread = new THREE.MeshStandardMaterial({ color: 0xb9841b, metalness: .5, roughness: .45, emissive: 0xffb84a, emissiveIntensity: 0 }); this.tubes = [];
    // a firma fecha o fio atras; o medalhao pende na frente, no lado oposto, como na peca
    const pc = pecas(); pc.med.children.forEach((m, i) => { if (i % 8 === 0) { m.material.color.set(0xd9a548); m.material.emissiveIntensity = .2; } }); this.firma = pc.firma; this.med = pc.med; this.capa = pc.med.children.filter((m, i) => i % 8 === 0).map(m => m.material); this.ping = new THREE.Group(); this.pend = new THREE.Group(); this.pend.add(pc.bail, pc.med); this.ping.add(this.pend); pc.bail.rotation.y = 1.2; pc.bail.position.set(0, -10, 0); pc.med.position.set(-10.65, -160, 2); this.scene.add(this.firma, this.ping);
    // poeira dourada em volta da mao da entidade
    const r = rng(9), n = 420, dp = new Float32Array(n * 3), dr = new Float32Array(n);
    for (let i = 0; i < n; i++) { const y = .19 - r() * .44, a = r() * 6.28, q = .03 + Math.pow(r(), 2) * .075; dp.set([Math.cos(a) * q, y, Math.sin(a) * q], i * 3); dr[i] = r(); }
    const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(dp, 3)); dg.setAttribute('aR', new THREE.BufferAttribute(dr, 1));
    this.dustU = { uTime: shared.uTime, uPx: { value: 1 }, uA: { value: 1 } };
    this.dust = new THREE.Points(dg, new THREE.ShaderMaterial({ uniforms: this.dustU, transparent: true, depthWrite: false,
      vertexShader: `attribute float aR; uniform float uTime,uPx; varying float vA; void main(){ vec3 p=position; float t=uTime*(.12+aR*.2)+aR*40.; p+=vec3(sin(t*1.7),fract(t*.12)*.12,cos(t*1.3))*.012*vec3(1.,6.,1.); vA=.35+.65*sin(t*3.)*sin(t*3.); vec4 m=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m; gl_PointSize=uPx*(.0011+aR*.0024)/-m.z; }`,
      fragmentShader: `uniform float uA; varying float vA; void main(){ float d=length(gl_PointCoord-.5); float a=smoothstep(.5,.1,d)*vA*uA; gl_FragColor=vec4(.80,.55,.16,a);
      #include <colorspace_fragment>
      }` }));
    this.dust.frustumCulled = false; this.hands[1].rig.bones[1].add(this.dust);
    // o selo: claridade no encontro das maos, uma onda que se abre e faiscas; uF anda no tempo, uA na rolagem
    this.halo = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ uniforms: { uA: { value: 0 }, uF: { value: 1 }, uTime: shared.uTime }, transparent: true, depthWrite: false, vertexShader: 'varying vec2 vU; void main(){ vU=uv-.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: SELO })); this.halo.renderOrder = -1; this.scene.add(this.halo);
    { const r = rng(57), n = 170, a = new Float32Array(n * 3), b = new Float32Array(n); for (let i = 0; i < n; i++) { const g = r() * 6.2832, q = .25 + .75 * Math.sqrt(r()); a.set([Math.cos(g) * q, Math.sin(g) * q * .85, (r() - .35) * .5], i * 3); b[i] = r(); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); g.setAttribute('aR', new THREE.BufferAttribute(b, 1)); this.fai = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: { uF: { value: 1 }, uPx: this.dustU.uPx, uR: { value: .3 } }, transparent: true, depthWrite: false, vertexShader: FAISCA_V, fragmentShader: FAISCA_F })); this.fai.frustumCulled = false; this.fai.renderOrder = 5; this.scene.add(this.fai); }
    this.glow = new THREE.PointLight(0xffc766, 0, 1, 1.6); this.scene.add(this.glow);
    this.p = [new Float64Array(25), new Float64Array(25)]; this.tmp = { v: V(), f: new THREE.Matrix4(), m: new THREE.Matrix4(), q: new THREE.Quaternion(), q2: new THREE.Quaternion(), p: V(), s: V(), e: new THREE.Euler() };
  }
  layout() {
    const c = this.cam; c.aspect = W / H; c.updateProjectionMatrix();
    const vh = portrait ? .60 : Math.max(.45, .78 / c.aspect), vw = vh * c.aspect; this.vh = vh; this.vw = vw; this.D = vh / 2 / Math.tan(Math.PI / 12);
    this.dustU.uPx.value = H * renderer.getPixelRatio() / (2 * Math.tan(Math.PI / 12));
    // o par gira um pouco para mostrar os dedos se cruzando por cima
    this.par.position.set(portrait ? 0 : .13 * vw, portrait ? 0 : .115 * vh, 0); this.par.rotation.set(.34, 0, 0); this.par.scale.setScalar(1); this.desce = portrait ? [.03, -.02] : [.24, .01]; this.lado = [vw / 2 + this.par.position.x, vw / 2 - this.par.position.x].map((e, i) => Math.max(0, e - (portrait ? .075 : .13 - .06 * !i) - .085)); this.solta(-1, 0, 0, 0);
    // um fio so, fechado: passa por cima dos dois punhos, cai longo na frente e curto atras
    const hang = (a, b, s, z) => [.07, .2, .36, .5, .64, .8, .93].map(t => { const c = Math.cosh(3.1 * (2 * t - 1)) / Math.cosh(3.1); return V(lerp(a.x, b.x, t), lerp(a.y, b.y, t) - s * (1 - c), lerp(a.z, b.z, t) + z * Math.sin(t * Math.PI)); });
    const fg = portrait ? .0042 : .0036, pf = this.punho(this.hands[0], fg), ef = this.punho(this.hands[1], fg).reverse(); this.pp = pf; this.pe = ef;
    const long = portrait ? .100 : .082, short = portrait ? .052 : .046;
    const pts = [...pf.slice().reverse(), ...hang(pf[0], ef[5], long, .012), ...ef.slice().reverse(), ...hang(ef[0], pf[5], short, 0)];
    this.curve = new THREE.CatmullRomCurve3(pts, true, 'centripetal'); this.curve.arcLengthDivisions = 600; this.curve.updateArcLengths();
    const L = this.curve.getLength(), LF = 2.62, lados = clamp(Math.round((L / .0112 - LF) / .575 / 28), 3, 6), vivos = new Set(ORDEM.flatMap(o => o.slice(0, lados))), viva = i => vivos.has(GRUPO[i]); this.nb = CONTAS.filter((_, i) => viva(i)).length; this.d = L / (this.nb * .575 + LF);
    // comprimento acumulado no centro de cada mao
    const len = this.curve.getLengths(600), at = i => len[Math.round(i / pts.length * 600)] / L; const uP = at(2.5), uE = at(15.5);
    this.tubes.forEach(t => { this.scene.remove(t.m); t.m.geometry.dispose(); }); const cv = this.curve;
    const seg = (a, b) => { const path = new THREE.Curve(); path.getPoint = t => cv.getPointAt((lerp(a, b, t) + 2) % 1); const m = new THREE.Mesh(new THREE.TubeGeometry(path, 110, this.d * .075, 6), this.thread); m.frustumCulled = false; this.scene.add(m); return { m, n: m.geometry.index.count }; };
    const m1 = (uP + uE) / 2, m2 = (uE + uP + 1) / 2; this.tubes = [seg(uP, m1), seg(uE, m1), seg(uE, m2), seg(uP + 1, m2)];
    // a firma ocupa o meio do trecho de tras; as contas seguem dela para a direita, como na foto, e o medalhao cai na frente, na troca de cor
    const passo = .575 * this.d / L, em = (u, f) => cv[f](((u % 1) + 1) % 1), us = []; { let u = m2 - LF * this.d / 2 / L; for (let i = 0; i < NB; i++) { const v = viva(i); us.push(v ? u - passo / 2 : u); if (i === MED) us.med = u; if (v) u -= passo; } }
    let by = 9; for (let i = 0; i < 200; i++) by = Math.min(by, cv.getPointAt(i / 200).y);
    const sol = (u, x, y, z, k, giro) => ({ pos: em(u, 'getPointAt'), q: new THREE.Quaternion(), s: V(x * vw * (1 - z / this.D), y * vh * (1 - z / this.D), z), k, giro });
    this.pf = sol(m2 % 1 + 1, portrait ? -.30 : .035, portrait ? -.40 : -.47, .06, 1.15, V(.4, .3, 1).normalize()); this.pf.q.setFromUnitVectors(V(0, 1, 0), em(m2, 'getTangentAt').negate()); this.pf.t = em(m2, 'getTangentAt').negate();
    this.pm = sol(us.med, portrait ? .27 : .165, portrait ? -.30 : -.235, .05, 1.1, V(.12, 1, .06).normalize()); this.pm.pos.y -= this.d * .06; this.fundo = by - this.d * 7.6;
    const r = rng(31); this.items = [];
    for (let i = 0; i < NB; i++) { const u = ((us[i] % 1) + 1) % 1, du = Math.min(Math.abs(u - uP), 1 - Math.abs(u - uP)), dv = Math.min(Math.abs(u - uE), 1 - Math.abs(u - uE));
      this.aU.array[i] = dv * 2; const near = Math.min(du, dv) / .25, pos = this.curve.getPointAt(u), tan = this.curve.getTangentAt(u).negate();
      const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), tan).multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), i * .7));
      const z = lerp(-.55, .42, Math.pow(r(), 1.25)) * (portrait ? .8 : 1), k = 1 - z / this.D;
      // soltas pelo espaco; a faixa do titulo fica livre
      let x, y, tries = 0; do { x = (r() - .5) * 1.25; y = (r() - .5) * 1.5; } while (tries++ < 20 && (portrait ? y > .1 && y < .46 : x < .08 && y > -.14 && y < .42));
      this.items.push({ pos, q, t: tan, viva: viva(i), near, s: V(x * vw * k, y * vh * k, z), k: lerp(.9, 2.1, Math.pow(r(), 3)), ph: r() * 6.28, ax: V(r() - .5, r() - .5, r() - .5).normalize(), lift: .02 + r() * .05, dep: z }); }
    this.aU.needsUpdate = true; const far = Math.max(...this.items.map(b => b.near)); this.items.forEach(b => { b.near /= far; });
    // enquadramento do fechamento: o encontro maior, com o fio inteiro dentro da tela
    const F = portrait ? { a: .44, b: .95, x: .5, min: .84 } : { a: .17, b: .94, x: .65, min: .76 }, alto = this.par.position.y + .026, fs = clamp((alto - this.fundo) / vh / (F.b - F.a), F.min, 1.05);
    const px = (this.par.position.x / vw + .5) * W, py = (.5 - this.fundo / vh) * H; F.s = fs; F.y = F.b; this.vfim = { s: F.s, dx: px - F.x * W * F.s, dy: py - F.y * H * F.s };
    // no selo as maos vem para o centro, abaixo da frase, com a guia inteira
    { const a = .5 - (this.par.position.y + (portrait ? .062 : .066)) / vh, b = .5 - this.fundo / vh, S = portrait ? [.36, .95] : [.36, .965], z = clamp((b - a) / (S[1] - S[0]), .82, portrait ? 1.08 : 1.5); this.vselo = { s: z, dx: px - .5 * W * z, dy: (b - S[1] * z) * H }; } this.pousa(); this.mede();
  }
  // onde a guia pousa: em cima da foto da peca, conta por conta
  pousa() {
    const ph = portrait ? Math.min(H * .60, W * 1.06 * 1.25) : Math.min(H * .94, W * .6), k = ph / 1287, pw = k * 1030, cx = portrait ? W / 2 : W * .69, cy = portrait ? H * .055 + ph / 2 : H * .515; this.box = { cx, cy, ph, pw };
    Object.assign(foto.style, { width: pw + 'px', height: ph + 'px', left: cx - pw / 2 + 'px', top: cy - ph / 2 + 'px' });
    const v = this.vselo, no = (x, y) => V((((cx + (x - 515) * k) * v.s + v.dx) / W - .5) * this.vw, (.5 - ((cy + (y - 643.5) * k) * v.s + v.dy) / H) * this.vh, 0); this.kf = k * v.s * this.vw / W; // unidade da foto em metros da cena
    const PA = [this.pf.pos, ...this.items.map(b => b.pos)], PC = [no(...FIRMA), ...CONTAS.map(g => no(g[1], g[2]))], arr = l => l.map(p => p.toArray()); this.dob = dobra(arr(PA), arr([this.pf.t, ...this.items.map(b => b.t)]), arr(PC), [2.62, ...CONTAS.map(() => .575)].map(v => v * this.d / 2));
    // as contas novas entram uma a uma, ja no tamanho certo, e cada grupo cresce no seu lugar
    let q = 0; this.items.forEach((b, i) => { q = GRUPO[i] === GRUPO[i - 1] ? q + 1 : 0; b.nasce = .05 + (q + (GRUPO[i] * 5 % 7) / 7) / 15 * .62; }); this.B = new Float64Array(NB + 1); this.dob.centro([1, ...this.items.map(b => +b.viva)]);
    const meio = P => P[MED].clone().add(P[MED + 1]).multiplyScalar(.5); this.pm.a = this.pm.pos.clone().sub(meio(PA)); this.pm.b = no(...ARGOLA).sub(meio(PC)); this.chao = Math.min(no(515, 643.5 + (H * .965 - cy) / k).y, (this.pm.pos.y - 312 * this.d / 40) / (1 - this.pm.pos.z / this.D));
  }
  // as maos comecam abaixo do texto e do botao; sobem quando o texto sai
  mede() {
    this.folga = 0; const el = $('.beat.abre'), v = this.tmp.v; if (!el) return; const bt = $('.botao', el), x0 = portrait ? 0 : el.offsetLeft + bt.offsetLeft - 20, x1 = portrait ? W : x0 + bt.offsetWidth + 60, py0 = this.par.position.y, fim = el.offsetTop + $('.acoes', el).offsetTop + $('.acoes', el).offsetHeight; let topo = 1e9;
    for (const T of [0, .2, .4, .6]) { if (portrait) this.par.position.y = CALM ? 0 : -.040 * this.vh * ss(.08, .35, T); const c = Math.pow(ss(-.55, 1.3, T), .8); this.solta(lerp(17, 0, c), (1 - c) * (1 - c), 0, 0); this.hands.forEach(({ m }) => { for (let i = 0; i < this.geo.attributes.position.count; i += 7) { m.getVertexPosition(i, v); m.localToWorld(v); const q = 1 / (1 - v.z / this.D); const px = (v.x * q / this.vw + .5) * W; if (px > x0 && px < x1) topo = Math.min(topo, (.5 - v.y * q / this.vh) * H); } }); }
    this.par.position.y = py0; this.folga = clamp(fim + 14 - topo, 0, H * .32);
  }
  // cada mao recebe a sombra e o reflexo da outra: dedos e palma viram capsulas no espaco
  contato(draw) {
    const v = this.tmp.v; this.hands.forEach((h, k) => { const o = this.hands[1 - k]; let n = 0;
      const poe = (i, ate, raio) => { const a = h.ca[n], b = h.cb[n++]; v.setFromMatrixPosition(o.rig.bones[i].matrixWorld); a.set(v.x, v.y, v.z, raio); v.set(0, ate, 0).applyMatrix4(o.rig.bones[i].matrixWorld); b.set(v.x, v.y, v.z, 1); };
      for (let i = 7; i < 22; i++) { const j = (i - 7) % 3, dedao = i < 10; poe(i, OSSOS[i][4] * (j === 2 ? .7 : 1), dedao ? [.0125, .0098, .0085][j] : [.0088, .0076, .0066][j]); }
      for (let i = 3; i < 7; i++) poe(i, OSSOS[i][4], .0105); poe(1, OSSOS[1][4], .026);
      const p = k ? this.pe : this.pp; for (let i = 0; i < 5; i++) { const a = h.ca[n], b = h.cb[n++]; a.set(p[i].x, p[i].y, p[i].z, this.d * .36); b.set(p[i + 1].x, p[i + 1].y, p[i + 1].z, draw); } });
  }
  // posicao das duas maos: s = 17 longe, 0 encostadas, -1 dedos fechados. A trajetoria foi calculada para nunca atravessar.
  solta(s, longe, time, fora) {
    const n = NOS.S.length, S = NOS.S; s = clamp(s, S[0], S[n - 1]); let i = 0; while (i < n - 2 && S[i + 1] <= s) i++;
    const h = S[i + 1] - S[i], t = (s - S[i]) / h, t2 = t * t, t3 = t2 * t, H = [2 * t3 - 3 * t2 + 1, (t3 - 2 * t2 + t) * h, 3 * t2 - 2 * t3, (t3 - t2) * h], M = this.tmp, livre = ss(5.5, 12, s);
    this.hands.forEach(({ rig, g, k }) => { const p = this.p[k], d = j => { const a = Math.max(j - 1, 0), b = Math.min(j + 1, n - 1); return [a, b, S[b] - S[a]]; }, [a0, b0, w0] = d(i), [a1, b1, w1] = d(i + 1), K = j => NOS.K[j][k];
      for (let q = 0; q < p.length; q++) p[q] = H[0] * K(i)[q] + H[1] * (K(b0)[q] - K(a0)[q]) / w0 + H[2] * K(i + 1)[q] + H[3] * (K(b1)[q] - K(a1)[q]) / w1;
      if (livre) for (let f = 0; f < 4; f++) p[3 * f] += Math.sin(time * .8 + f * .5 + k * 2) * .035 * livre; // dedos vivos enquanto procuram
      setPose(rig, b => b === 1 ? NOS.E : b === 2 ? [p[17], 0, p[18]] : b === 7 ? [p[12], p[13], p[14]] : b === 8 ? [p[15], 0, 0] : b === 9 ? [p[16], 0, 0] : b > 9 ? (f => [[p[3 * f], 0, p[3 * f + 1]], [p[3 * f + 2], 0, 0], [.62 * p[3 * f + 2], 0, 0]][(b - 10) % 3])(Math.floor((b - 10) / 3)) : ZERO);
      M.v.set(p[22], p[23], p[24]); const r = M.v.length(); M.q.setFromAxisAngle(r > 1e-6 ? M.v.divideScalar(r) : M.v.set(1, 0, 0), r).multiply(MAO);
      M.p.set(p[19] * .01 - longe * this.lado[k] - fora, p[20] * .01 - longe * this.desce[k] + Math.sin(time * .6 + k * 2.4) * .003 * livre, p[21] * .01); g.matrix.compose(M.p, M.q, UM).multiply(handFrame(rig, M.f).invert()); if (k) g.matrix.premultiply(ESPELHO); });
    this.par.updateMatrixWorld(true);
  }
  // as contas soltas somem com suavidade perto do texto, do topo e das maos
  livre(x, y, f) {
    const { s, dx, dy } = this.vista, px = ((x / this.vw + .5) * W - dx) / s, py = ((.5 - y / this.vh) * H - dy) / s, m = portrait ? 26 : 44, q = ss(.80, .97, f); let k = 1;
    for (const z of this.zonas) { const d = Math.hypot(Math.max(z.x0 - px, 0, px - z.x1), Math.max(z.y0 - py, 0, py - z.y1)); k = Math.min(k, 1 - z.k * (1 - ss(m * .35, m, d)) * (z.topo ? 1 : 1 - q)); }
    if (f < .97) { let d = 9; for (const g of this.segs) { const ex = g[2] - g[0], ey = g[3] - g[1], t = clamp(((x - g[0]) * ex + (y - g[1]) * ey) / (ex * ex + ey * ey)); d = Math.min(d, Math.hypot(x - g[0] - ex * t, y - g[1] - ey * t) - g[4]); } k *= lerp(ss(.004, .03, d), 1, ss(.80, .97, f)); }
    return k;
  }
  cerca(fim) {
    this.zonas = fim ? [caixa(fimTexto, 1)] : beats.filter(b => b.k > .01).map(b => caixa(b.el, ss(0, .35, b.k))); this.zonas.push({ x0: -99, x1: W + 99, y0: -999, y1: portrait ? 64 : 76, k: 1, topo: 1 });
    const v = this.tmp.v, D = this.D, at = (h, i, y = 0) => { v.set(0, y, 0).applyMatrix4(h.rig.bones[i].matrixWorld); const q = 1 / (1 - v.z / D); return [v.x * q, v.y * q]; };
    this.segs = this.hands.flatMap(h => [[...at(h, 1, -.2), ...at(h, 2), .042], [...at(h, 2), ...at(h, 13), .046], [...at(h, 13), ...at(h, 15, .02), .040], [...at(h, 7), ...at(h, 9, .02), .022]]);
  }
  // contorno real do antebraco logo atras do punho, ja na pose final: as contas pousam nele
  punho({ m, rig }, folga) {
    const o = rig.bones[2].getWorldPosition(V()), n = o.clone().sub(rig.bones[1].getWorldPosition(V())).normalize(); o.addScaledVector(n, -.020);
    const z = V(0, 0, 1).addScaledVector(n, -n.z).normalize(), y = V().crossVectors(z, n); if (y.y < 0) y.negate();
    const P = [], v = V(), a = this.geo.attributes.aBraco; for (let i = 0; i < a.count; i++) if (Math.abs(a.getX(i) - .02) < .018) { m.getVertexPosition(i, v); m.localToWorld(v).sub(o); if (Math.abs(v.dot(n)) < .005) P.push([v.dot(y), v.dot(z)]); }
    const cy = (Math.max(...P.map(p => p[0])) + Math.min(...P.map(p => p[0]))) / 2, cz = (Math.max(...P.map(p => p[1])) + Math.min(...P.map(p => p[1]))) / 2;
    return [100, 60, 20, -20, -60, -100].map(g => { g *= Math.PI / 180; const c = Math.cos(g), s = Math.sin(g); const r = Math.max(...P.map(p => (p[0] - cy) * c + (p[1] - cz) * s)) + folga; return o.clone().addScaledVector(y, cy + c * r).addScaledVector(z, cz + s * r); });
  }
  update(T, time, mx, my, fimV) {
    const t = this.tmp, close = Math.pow(ss(-.55, 1.3, T), .8), fold = ss(1.28, 1.6, T), draw = ss(1.4, 1.95, T), fly = (T - 1.4) / 1.04, seal = ss(K.fecha - .06, K.fecha + .34, T), vai = ss(...K.vai, T), mp = clamp((T - K.muda[0]) / (K.muda[1] - K.muda[0])), muda = mp > 0, mg = ss(0, 1, mp), TG = this.dob.T; let P;
    if (muda) { this.B[0] = 1; this.items.forEach((b, i) => { this.B[i + 1] = b.viva ? 1 : ss(b.nasce, b.nasce + .07, mp); }); P = this.dob.passo(mp, this.B); const raso = 1 - .62 * ss(0, .2, mp); for (let i = 2; i < P.length; i += 3) P[i] *= raso; const esc = lerp(this.d / 40, this.kf, mg), j = 3 * MED, pe = (P[j + 1] + P[j + 4]) / 2 + lerp(this.pm.a.y, this.pm.b.y, mg) - 312 * esc, sobe = this.chao * (1 - ((P[j + 2] + P[j + 5]) / 2 + lerp(this.pm.a.z, this.pm.b.z, mg)) / this.D) - pe; if (sobe > 0) for (let i = 1; i < P.length; i += 3) P[i] += sobe; } // o medalhao nunca sai por baixo da tela
    shared.uDark.value = 0; const zs = ss(1.75, 2.45, T), vs = this.vselo, v = this.vista = fimV || { s: lerp(1, vs.s, zs), dx: vs.dx * zs, dy: lerp(-(this.folga || 0) * (1 - ss(.62, 1.2, T)), vs.dy, zs) };
    this.cam.setViewOffset(W, H, v.dx, v.dy, W * v.s, HL * v.s);
    if (portrait) this.par.position.y = CALM ? 0 : -.040 * this.vh * ss(.08, .35, T) * (1 - ss(.80, 1.2, T));
    // dos lados da tela ate o encontro; perto do toque o passo fica curto
    this.solta(lerp(17, 0, close) - fold, (1 - close) * (1 - close), time, CALM ? 0 : .24 * Math.pow(1 - clamp((time - (this.t1 ??= time)) / 2.2), 3));
    if (vai < 1) this.contato(draw); this.cerca(!!fimV); this.luz.uVai.value = vai; this.par.visible = vai < 1; this.hands[0].frente.visible = vai > 0; this.dustU.uA.value = 1 - vai;
    // a firma e a ultima a entrar: ela fecha a guia e dispara o selo; ele corre no proprio tempo e pode acontecer de novo se a pessoa voltar
    if (T >= K.fecha && this.t0 !== undefined && this.t0 < K.fecha) this.tf = time; if (T < K.fecha) this.tf = undefined; const F = CALM || this.tf === undefined ? 1 : clamp((time - this.tf) / 3), brasa = F < 1 ? Math.sin(Math.PI * Math.pow(F, .45)) : 0, vivo = CALM ? 0 : Math.sin(time * 1.5) * .5 + .5;
    this.luz.uSelo.value = seal; this.luz.uAlma.value = CALM ? .9 : clamp(.72 + .28 * ss(.9, 1.6, T) - .10 * vivo + brasa * .4, 0, 1.3);
    const hu = this.halo.material.uniforms; hu.uA.value = (seal * (.74 + .08 * vivo) + brasa * .5) * (1 - ss(K.vai[0], K.vai[1] + .15, T)); hu.uF.value = F; this.halo.position.set(this.par.position.x, this.par.position.y - .012, -.12); this.halo.scale.setScalar(this.vh * 2.1); this.glow.position.set(this.par.position.x, this.par.position.y - .02, .12); this.glow.intensity = seal * .035 + brasa * .10;
    this.fai.material.uniforms.uF.value = F; this.fai.visible = F < 1; this.fai.position.copy(this.par.position); this.fai.material.uniforms.uR.value = this.vh * .52;
    const bu = this.beads.material.uniforms; bu.uLuz.value = seal * (1 - mg); bu.uOnda.value = F < 1 ? F * 2.9 : 9; this.thread.emissiveIntensity = seal * .5 + brasa * .6;
    this.tubes.forEach(x => { x.m.geometry.setDrawRange(0, Math.floor(x.n * draw / 18) * 18); x.m.visible = draw > .01 && !muda; });
    const sway = Math.sin(time * .9) * .0016 * ss(2.3, 2.6, T); let no = 0;
    for (let i = 0; i < NB; i++) { const b = this.items[i];
      if (muda) { const j = 3 * i + 3; t.p.fromArray(P, j); t.p.y += sway * b.near * (1 - mg); t.q2.setFromUnitVectors(b.t, t.s.fromArray(TG, j).normalize()); t.q.copy(t.q2).multiply(b.q); t.s.setScalar(Math.max(1e-6, lerp(this.d, CONTAS[i][3] * this.kf, mg) * this.B[i + 1])); t.s.y *= lerp(1, 1.26, mg); this.beads.setMatrixAt(i, t.m.compose(t.p, t.q, t.s)); if (this.B[i + 1] > .5) no++; continue; }
      if (!b.viva) { this.beads.setMatrixAt(i, t.m.makeScale(0, 0, 0)); continue; }
      const a = b.near * .52, f = ss(a, a + .32, fly);
      t.p.copy(b.s); t.p.y += T * (.05 + (b.dep + .55) * .16) + Math.sin(time * .5 + b.ph) * .006; t.p.x += Math.cos(time * .37 + b.ph) * .005;
      t.p.lerp(b.pos, f); t.p.z += Math.sin(f * Math.PI) * b.lift; if (f > .99) t.p.y += sway * b.near;
      t.q2.setFromAxisAngle(b.ax, time * .35 + b.ph + T * 1.4); t.q.copy(t.q2).slerp(b.q, f);
      { const q = 1 / (1 - t.p.z / this.D); t.s.setScalar(Math.max(1e-5, this.d * lerp(b.k, 1, f) * (f > .97 ? 1 : this.livre(t.p.x * q, t.p.y * q, f)))); } this.beads.setMatrixAt(i, t.m.compose(t.p, t.q, t.s)); if (f > .93) no++; }
    this.beads.instanceMatrix.needsUpdate = true;
    for (const [o, m, f] of [[this.pf, this.firma, ss(.72, 1.05, fly)], [this.pm, this.ping, ss(.50, .85, fly)]]) {
      t.p.copy(o.s); t.p.y += T * (m === this.ping ? .012 : .05) + Math.sin(time * .5 + o.k * 9) * .006; if (m === this.firma) { const c = 2 * f * (1 - f), e = f * f; t.p.multiplyScalar((1 - f) * (1 - f)); t.p.x += o.pos.x * (c + e); t.p.y += (o.pos.y + .075) * c + o.pos.y * e; t.p.z += (o.pos.z + .075) * c + o.pos.z * e; } else { t.p.lerp(o.pos, f); t.p.z += Math.sin(f * Math.PI) * .05; } m.position.copy(t.p); // a firma desce de entre as maos e entra no vao que ficou aberto
      t.q2.setFromAxisAngle(o.giro, m === this.ping ? Math.sin(time * .32 + T * 1.6) * .82 : time * .22 + T * 1.5 - .5); m.quaternion.copy(t.q2).slerp(o.q, f); const q = 1 / (1 - t.p.z / this.D); m.scale.setScalar(Math.max(1e-6, this.d / 40 * lerp(o.k, 1, f) * (f > .97 ? 1 : m === this.firma && T > 1.9 ? ss(1.9, 2.1, T) : ss(.25, .9, this.livre(t.p.x * q, (t.p.y - (m === this.ping ? this.d * 4 * (1 - f) : 0)) * q, f))))); }
    if (muda) { t.p.fromArray(P, 0); this.firma.position.copy(t.p); t.q2.setFromUnitVectors(this.pf.t, t.s.fromArray(TG, 0).normalize()); this.firma.quaternion.copy(t.q2).multiply(this.pf.q); this.firma.scale.setScalar(lerp(this.d / 40, this.kf, mg));
      const j = 3 * MED; this.ping.position.set(P[j] + P[j + 3], P[j + 1] + P[j + 4], P[j + 2] + P[j + 5]).multiplyScalar(.5).add(t.p.copy(this.pm.a).lerp(this.pm.b, mg)); this.ping.quaternion.identity(); this.ping.scale.setScalar(lerp(this.d / 40, this.kf, mg)); }
    this.med.position.y = lerp(-160, -166.7, mg); for (const m of this.capa) { m.color.set(0xd9a548).lerp(UMBRANCO, mg); m.emissiveIntensity = lerp(.2, .28, mg); }
    { const b = ss(.8, .9, fly) * (1 - ss(.7, 1, mp)); this.pend.rotation.set(0, Math.sin(time * .7) * .16 * b, Math.sin(time * 1.15) * .035 * b + Math.sin((fly - .85) * 16) * .16 * Math.exp(-Math.max(0, fly - .85) * 7) * ss(.85, .89, fly) + Math.sin(mp * 11) * .15 * Math.sin(Math.PI * mp)); }
    if (this.mp !== undefined && !fimV) { if (this.mp < .04 && mp >= .04) som.punhado(.4); if (this.mp < .93 && mp >= .93) { som.pingente(.7, portrait ? -.2 : .2); som.fecho(.7, .3); } } this.mp = mp;
    conta('maos', no); if (this.t0 !== undefined) { if (this.t0 < 1.3 && T >= 1.3) som.toque(); if (this.t0 < K.fecha && T >= K.fecha) { som.firma(); som.selo(); } } root.classList.toggle('selado', T >= K.fecha); this.t0 = T; this.no = no;
    this.cam.position.set(mx * .022 * (1 - mg), -my * .014 * (1 - mg), this.D); this.cam.lookAt(0, 0, 0);
  }
}

/* ================= Textos e quadros ================= */
const beats = $$('[data-in]').map(el => ({ el, a: +el.dataset.in, b: +(el.dataset.out || 99), y: +(el.dataset.y || 40), x: +(el.dataset.x || 0) }));
const mix = (a, b, t) => a.map((v, i) => Math.round(lerp(v, b[i], t)));
const IVORY = [255, 253, 248], CREAM = [247, 241, 229], MEL = [233, 203, 146]; // mel: o fundo escurece um pouco para a luz da entidade aparecer
const fimTexto = $('.fim-texto'), caixa = (e, k) => ({ x0: e.offsetLeft, y0: e.offsetTop, x1: e.offsetLeft + e.offsetWidth, y1: e.offsetTop + e.offsetHeight, k });
function story(T) {
  if (!CALM) som.cena(palcoOn ? ss(1.45, 2.3, T) * (1 - ss(3.35, 3.95, T)) : 0, palcoOn ? (.35 * ss(.3, .9, T) + .65 * ss(1.2, 1.6, T)) * (1 - ss(2.5, 2.9, T)) : 0);
  for (const b of beats) { const i = b.a <= 0 ? 1 : ss(b.a, b.a + .28, T), o = ss(b.b - .26, b.b, T), k = b.k = i * (1 - o);
    b.el.style.opacity = k.toFixed(3); b.el.style.visibility = k < .01 ? 'hidden' : 'visible'; b.el.style.transform = `translate3d(${b.x * (1 - i)}px,${(b.y * (1 - i) - b.y * 1.6 * o).toFixed(1)}px,0)`; b.el.style.filter = k > .98 || portrait ? '' : `blur(${((1 - k) * 9).toFixed(1)}px)`; b.el.style.pointerEvents = k > .6 ? '' : 'none'; }
  const warm = ss(.4, 1.8, T) * (1 - ss(3.5, 4.4, T)), mel = (.30 * ss(1.15, 1.7, T) + .70 * ss(2.15, 2.6, T)) * (1 - ss(3.3, 3.85, T)); palco.style.backgroundColor = view.style.backgroundColor = CALM ? '' : `rgb(${mix(mix(IVORY, CREAM, warm), MEL, mel)})`;
  const [f0, f1] = K.foto, fm = (f0 + f1) / 2; foto.style.opacity = ss(f0, fm, T); canvas.style.opacity = palcoOn ? 1 - ss(fm - .03, f1, T) : 1; // a foto entra por baixo e so depois o 3D sai: nada pisca
}

/* ================= Fio desenhado pela rolagem ================= */
const fio = { sec: $('#feitura'), svg: $('#fio'), base: $('#fio path.base'), tr: $('#fio path.traco'), g: $('#fio-contas') };
// cada quadro compara quantas contas chegaram ao lugar e toca a diferenca
const cont = {}; function conta(id, n, v = 1, pan = 0) { const d = n - (cont[id] ?? n); cont[id] = n; if (d) som.conta(d > 0 ? v : v * .45, pan); return d; }
function layFio() {
  const R = fio.sec.getBoundingClientRect(), w = R.width, h = R.height; if (!w) return; fio.svg.setAttribute('viewBox', `0 0 ${w} ${h}`); fio.h = h;
  const pt = $$('[data-no]', fio.sec).map(e => { const r = e.getBoundingClientRect(); return [r.left - R.left + r.width * +e.dataset.no, r.top - R.top + r.height * +(e.dataset.noy || .5)]; });
  const s = $('#pescoco').getBoundingClientRect(), yb = (q, k) => fio.sec.querySelector(q).getBoundingClientRect()[k] - R.top;
  const vt = $('.vestida').getBoundingClientRect().top - R.top;
  // no celular o fio desce pelas margens e so atravessa nos vaos, sem passar por cima do texto
  const via = portrait ? [[w - 10, yb('.passo', 'bottom') + 6], [10, yb('.inverte .passo-foto', 'top') + 10], [10, yb('.inverte', 'bottom') + 4]] : pt.slice(0, 2), pts = [[portrait ? w - 10 : w * .5, -4], ...via, [s.left - R.left + s.width / 2, vt]]; let d = `M${pts[0]}`;
  for (let i = 1; i < pts.length; i++) { const [x0, y0] = pts[i - 1], [x1, y1] = pts[i], m = (y1 - y0) * .5; d += `C${x0},${y0 + m} ${x1},${y1 - m} ${x1},${y1}`; }
  fio.base.setAttribute('d', d); fio.tr.setAttribute('d', d); fio.L = fio.tr.getTotalLength(); fio.tr.style.strokeDasharray = fio.L; fio.g.innerHTML = ''; fio.c = [];
  const n = Math.floor(fio.L / (portrait ? 150 : 190)); for (let i = 1; i < n; i++) { const at = i / n * fio.L; for (let j = -1; j <= 1; j++) { const p = fio.tr.getPointAtLength(at + j * 11), q = fio.tr.getPointAtLength(at + j * 11 + 1); const e = document.createElementNS('http://www.w3.org/2000/svg', 'use'); e.setAttribute('href', j ? '#conta-r' : '#conta-k'); e.setAttribute('transform', `translate(${p.x} ${p.y}) rotate(${Math.atan2(q.y - p.y, q.x - p.x) * 57.3})`); e.classList.add('c'); fio.g.append(e); fio.c.push({ e, at: at + j * 11 }); } }
  // relacao entre altura e comprimento, para a ponta acompanhar a tela
  fio.map = []; for (let i = 0; i <= 200; i++) fio.map.push(fio.tr.getPointAtLength(fio.L * i / 200).y);
}
const corpo = { sec: $('#corpo'), cx: $('.vestida'), liga: $('#corpo .liga'), ll: 700, lines: $$('#corpo .linha'), u: $('#corpo .guia-fio'), sh: $('#corpo .guia-sombra'), pele: $('#corpo .pele'), roupa: $$('#corpo .blusa, #corpo .calca'), g: $('#corpo-contas'), med: $('#corpo-med') };
function initCorpo() { corpo.liga.style.strokeDasharray = corpo.ll;
  corpo.lines.forEach(l => { const L = l.getTotalLength(); l.style.strokeDasharray = L; l._L = L; }); const L = corpo.L = corpo.u.getTotalLength(), n = 126; corpo.c = []; corpo.u.style.strokeDasharray = corpo.sh.style.strokeDasharray = `${L} ${L}`;
  for (let i = 0; i < n; i++) { const p = corpo.u.getPointAtLength((i + .5) / n * L), q = corpo.u.getPointAtLength((i + .5) / n * L + .5); const e = document.createElementNS('http://www.w3.org/2000/svg', 'use'); const r = Math.atan2(q.y - p.y, q.x - p.x) * 57.3; e.setAttribute('href', `#cristal-${Math.floor(i / 7) % 2 ? 'k' : 'r'}${i * 2 % 3}`); e.setAttribute('transform', `translate(${p.x.toFixed(2)} ${p.y.toFixed(2)}) rotate(${r.toFixed(1)}) scale(1 ${r > 60 ? -1 : 1})`); corpo.g.append(e); corpo.c.push(e); }
}
function drawFio() {
  const r = fio.sec.getBoundingClientRect(); if (r.bottom < -H || r.top > H * 1.5) return; const y = CALM ? 1e9 : H * .72 - r.top; let i = 0; while (i < 200 && fio.map[i] < y) i++; const s = CALM ? fio.L : fio.L * i / 200;
  fio.s = CALM || fio.s === undefined ? s : lerp(fio.s, s, .14); fio.tr.style.strokeDashoffset = Math.max(0, fio.L - fio.s); let nf = 0; for (const c of fio.c) { const v = c.at < fio.s; nf += v; c.e.classList.toggle('on', v); } conta('fio', nf, .8);
  const b = corpo.cx.getBoundingClientRect(), p = CALM ? 1 : clamp((H * .5 - b.top) / (H * .5 + (b.height - H) * .72)); corpo.liga.style.strokeDashoffset = CALM ? 0 : corpo.ll * (1 - clamp((H * .72 - b.top) / (H * .36))); corpo.p = CALM || corpo.p === undefined ? p : lerp(corpo.p, p, .14); if (!CALM) corpo.liga.style.opacity = 1 - ss(.80, .97, corpo.p);
  corpo.lines.forEach((l, i) => { l.style.strokeDashoffset = l._L * (1 - ss(i * .01, .32 + i * .01, corpo.p)); }); corpo.pele.style.opacity = ss(.2, .38, corpo.p); corpo.roupa.forEach(e => { e.style.opacity = ss(.04, .22, corpo.p); }); const kf = ss(.36, .93, corpo.p), k = kf * corpo.c.length; corpo.u.style.strokeDashoffset = corpo.L * (1 - ss(.3, .72, corpo.p)); corpo.sh.style.strokeDashoffset = corpo.L * (1 - kf);
  corpo.c.forEach((e, i) => { e.style.opacity = i < k ? 1 : 0; }); corpo.med.style.opacity = ss(.62, .76, corpo.p); conta('corpo', Math.floor(k), .7);
}

/* ================= Rolo de cinema ================= */
const slides = $$('.slide').map(el => ({ el, img: $('.slide-foto img', el), tx: $('.slide-texto', el) }));
function reel() {
  for (const s of slides) { const r = s.el.getBoundingClientRect(); if (r.bottom < -80 || r.top > H + 80) continue; const dy = r.top + r.height / 2 - H / 2;
    if (CALM) continue; s.img.style.transform = `translate3d(0,${(portrait ? -34 * Math.tanh(dy / 40) : -dy / 1.2).toFixed(1)}px,0)`; const e = 1 - ss(r.height * .30, r.height * .72, Math.abs(dy)); s.tx.style.opacity = e.toFixed(3); s.tx.style.filter = e > .98 || portrait ? '' : `blur(${((1 - e) * 12).toFixed(1)}px)`; s.tx.style.transform = `translate3d(0,${(dy * -.10).toFixed(1)}px,0)`;
    if (Math.abs(dy) < r.height * .55) s.el.classList.add('visto'); if (Math.abs(dy) < r.height * .3 && reel.i !== s) { if (reel.i) som.cristal(.45); reel.i = s; } }
}
const par = $$('[data-par]').map(el => ({ el, k: +el.dataset.par }));
function parallax() { if (CALM) return; for (const p of par) { const r = p.el.parentElement.getBoundingClientRect(); if (r.bottom < -200 || r.top > H + 200) continue; p.el.style.transform = `translate3d(0,${((r.top + r.height / 2 - H / 2) * p.k).toFixed(1)}px,0)`; } }

/* ================= Laco ================= */
let palcoOn = true, Tt = 0, Ts = 0, mx = 0, my = 0, tx = 0, ty = 0, dpr = 1, slow = 0, fast = 0, last = 0, lastKey = '';
const home = canvas.parentNode, anchor = canvas.nextSibling;
function place() { // o mesmo canvas serve a abertura e o fechamento
  const f = fim.getBoundingClientRect(), inFim = f.top < H * 1.05 && f.bottom > -50; if (inFim && canvas.parentNode !== fimView) { fimView.prepend(canvas); palcoOn = false; canvas.style.opacity = 1; } else if (!inFim && canvas.parentNode === fimView) { home.insertBefore(canvas, anchor); palcoOn = true; Ts = Tt; }
  return inFim ? f : null;
}
function size() {
  W = root.clientWidth; const h = CALM ? innerHeight : view.clientHeight; H = CALM ? h : $('.over').clientHeight || h; HL = CALM ? H : Math.max(H, h); portrait = W / H < .85; root.classList.toggle('retrato', portrait);
  if (renderer) { const max = Math.min(devicePixelRatio || 1, portrait ? 1.75 : 1.5); dpr = Math.min(dpr || max, max); renderer.setPixelRatio(dpr); renderer.setSize(W, HL, false); A && A.layout(); }
  layFio();
}
function frame(now) {
  if (CAP) return; requestAnimationFrame(frame); const dt = Math.min(260, now - last); last = now; const time = now / 1000;
  const r = palco.getBoundingClientRect(); Tt = clamp(-r.top / H, 0, K.fim); Ts += (Tt - Ts) * (CALM ? 1 : 1 - Math.pow(.0009, dt / 1000)); if (Math.abs(Tt - Ts) < .0005) Ts = Tt; if (Math.abs(Tt - Ts) > 2.5) Ts = Tt;
  mx += (tx - mx) * .06; my += (ty - my) * .06; drawFio(); reel(); parallax(); const f = place(); root.classList.toggle('fora', CALM ? r.top < -40 : r.bottom < H - 4); story(CALM ? 0 : Ts);
  { const c = $('#convite'), s = !(avisa && !som.on && Tt < (portrait ? .5 : .88)); if (c.classList.contains('some') !== s) c.classList.toggle('some', s); }
  if (!ready) return; const vis = f || (r.bottom > 0 && r.top < H); if (!vis || document.hidden) return; shared.uTime.value = time;
  if (CALM) { const key = `${W}x${H}${!!f}`; if (key === lastKey) return; lastKey = key; A.update(f ? 2.9 : 0, 0, 0, 0, f && A.vfim); renderer.render(A.scene, A.cam); return; }
  let s; if (f) { const p = clamp((H - f.top) / (H * 1.1)); s = A; fimView.style.backgroundColor = `rgb(${mix(IVORY, MEL, .55 * ss(.6, .95, p))})`; A.update(lerp(1.2, 2.85, p), time, mx, my, A.vfim); }
  else if (Ts < K.foto[1] + .02) { s = A; A.update(Ts, time, mx, my); }
  if (s) { renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.render(s.scene, s.cam); }
  // ajusta a nitidez ao folego do aparelho
  if (dt > 26) { slow++; fast = 0; } else { fast++; if (fast > 30) slow = Math.max(0, slow - 1); } if (slow > 24 && dpr > .8) { dpr = Math.max(.8, dpr * .85); slow = 0; renderer.setPixelRatio(dpr); renderer.setSize(W, HL, false); A.dustU.uPx.value = H * dpr / (2 * Math.tan(Math.PI / 12)); }
}
// convite para ligar o som: so na abertura, em toda visita em que o som estiver desligado (o navegador nao toca nada antes de um clique); some antes da primeira frase das maos
let avisa = false;
function convite() {
  const c = $('#convite'), b = $('#som'), sai = () => { try { sessionStorage.setItem('cdi-convite', '1'); } catch {} }; let fechou = false; try { fechou = sessionStorage.getItem('cdi-convite') === '1'; } catch {} if (!c || b.hidden || fechou) return;
  const fim = () => { avisa = false; c.classList.add('some'); }; c.classList.add('some'); c.hidden = false; setTimeout(() => { avisa = !som.on; }, 900);
  $('#convite-liga').addEventListener('click', () => { fim(); if (!som.on) b.click(); }); $('#convite-fecha').addEventListener('click', () => { fim(); sai(); try { localStorage.setItem('cdi-som', '0'); } catch {} }); b.addEventListener('click', () => { fim(); if (!som.on) sai(); });
}
async function start() {
  initCorpo(); if (CALM) root.classList.add('calmo');
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' }); } catch { CALM = true; root.classList.add('sem3d', 'calmo'); }
  if (CALM) $('.beat.real').prepend(foto); // sem animacao, a foto da peca acompanha o texto
  dpr = Math.min(devicePixelRatio || 1, 1.5); size(); let lw = innerWidth, lh = innerHeight;
  addEventListener('resize', () => { if (innerWidth === lw && Math.abs(innerHeight - lh) < 130) return; lw = innerWidth; lh = innerHeight; lastKey = ''; size(); }); new ResizeObserver(() => layFio()).observe(fio.sec); document.fonts?.ready.then(() => { layFio(); A?.mede(); });
  if (matchMedia('(pointer:fine)').matches) addEventListener('pointermove', e => { tx = e.clientX / innerWidth * 2 - 1; ty = e.clientY / innerHeight * 2 - 1; }, { passive: true });
  botaoSom($('#som'), () => som.cristal(.7));
  convite(); requestAnimationFrame(frame); if (!renderer) return;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05; renderer.setClearColor(0, 0); const env = studioEnv(renderer);
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); ready = false; root.classList.add('sem3d'); }); canvas.addEventListener('webglcontextrestored', () => location.reload());
  const [geo, pele] = await Promise.all([loadBraco('/assets/prototipo/braco.bin', portrait ? 1 : 2), new THREE.TextureLoader().loadAsync('/assets/prototipo/pele.webp')]); pele.colorSpace = THREE.SRGBColorSpace; pele.anisotropy = 4; pele.repeat.set(1 / .302734375, 1 / .8994140625); pele.offset.set(-.462890625 / .302734375, -.0078125 / .8994140625); A = new Hands(geo, pele, env); A.layout(); A.ping.visible = false; captura({ A, renderer, canvas, story, shared, K, dims: () => [W, HL, H] });
  // compila antes, para nao engasgar no meio da rolagem
  await renderer.compileAsync(A.scene, A.cam).catch(() => {}); ready = true; root.classList.add('pronto');
}
start(); window.__p = { get D() { return Tt - Ts; }, get A() { return A; }, get T() { return Ts; }, get dpr() { return dpr; }, som, K, NOS };
