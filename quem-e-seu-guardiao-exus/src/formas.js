// Formas e materiais das pecas do fio. Medidas em mm; cada geometria tem largura 1 e e ampliada pelo diametro.
import * as THREE from 'three';
import { ConvexGeometry } from 'three/examples/jsm/geometries/ConvexGeometry.js';
export const planos = (() => {
  const P = [], N = 10, a = .5, b = .40, S = Math.PI * 2 / N;
  const add = (lat, az) => { const n = [Math.cos(lat) * Math.cos(az), Math.sin(lat), Math.cos(lat) * Math.sin(az)]; P.push(new THREE.Vector4(...n, Math.hypot(a * n[0], b * n[1], a * n[2]))); };
  for (let i = 0; i < N; i++) { add(.3, i * S); add(-.3, (i + .5) * S); add(.86, (i + .5) * S); add(-.86, i * S); }
  P.push(new THREE.Vector4(0, 1, 0, .355), new THREE.Vector4(0, -1, 0, .355)); return P;
})();
function facetada() {
  const pts = [], P = planos, n = P.length;
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) for (let k = j + 1; k < n; k++) {
    const A = P[i], B = P[j], C = P[k], bc = new THREE.Vector3(B.y * C.z - B.z * C.y, B.z * C.x - B.x * C.z, B.x * C.y - B.y * C.x);
    const det = A.x * bc.x + A.y * bc.y + A.z * bc.z; if (Math.abs(det) < 1e-5) continue;
    const ca = new THREE.Vector3(C.y * A.z - C.z * A.y, C.z * A.x - C.x * A.z, C.x * A.y - C.y * A.x), ab = new THREE.Vector3(A.y * B.z - A.z * B.y, A.z * B.x - A.x * B.z, A.x * B.y - A.y * B.x);
    const v = bc.multiplyScalar(A.w).add(ca.multiplyScalar(B.w)).add(ab.multiplyScalar(C.w)).divideScalar(det);
    if (P.every(q => q.x * v.x + q.y * v.y + q.z * v.z <= q.w + 1e-5) && !pts.some(q => q.distanceToSquared(v) < 1e-8)) pts.push(v);
  }
  return new ConvexGeometry(pts);
}
// perfil arredondado girado em volta do fio: raio externo r, meia espessura h, cantos c, furo f
function torneada(r, h, c, f, seg = 28, passos = 7) {
  const p = [new THREE.Vector2(f, -h)];
  for (let i = 0; i <= passos; i++) { const a = i / passos * Math.PI / 2; p.push(new THREE.Vector2(r - c + c * Math.sin(a), -h + c - c * Math.cos(a))); }
  for (let i = 0; i <= passos; i++) { const a = i / passos * Math.PI / 2; p.push(new THREE.Vector2(r - c + c * Math.cos(a), h - c + c * Math.sin(a))); }
  p.push(new THREE.Vector2(f, h)); return new THREE.LatheGeometry(p, seg);
}
function gomos() { // conta melancia: gomos no sentido do fio
  const g = new THREE.SphereGeometry(.5, 48, 24), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = p.getY(i), a = Math.atan2(z, x), k = 1 - .09 * Math.pow(Math.abs(Math.sin(a * 6)), 4) * (1 - Math.pow(Math.abs(y) * 2, 4)); p.setXYZ(i, x * k, y * .88, z * k); }
  g.computeVertexNormals(); return g;
}
// peca girada com a pele da foto: a mesma frente vai espelhada atras, sem emenda. Eixo em Y, frente em +Z, diametro 1
export function giro(pf, prop) {
  const R = 40, n = pf.length, p = [], uv = [], idx = [], f = .11;
  const anel = (y, r, v) => { for (let j = 0; j <= R; j++) { const a = j / R * Math.PI * 2, s = Math.sin(a); p.push(s * r / 2, y, Math.cos(a) * r / 2); uv.push(.5 + s * .5, v); } };
  anel(prop / 2 - .01, f, .985); for (let i = 0; i < n; i++) anel(prop * (.5 - i / (n - 1)), pf[i], 1 - i / (n - 1)); anel(-prop / 2 + .01, f, .015);
  for (let i = 0; i < n + 1; i++) for (let j = 0; j < R; j++) { const a = i * (R + 1) + j, b = a + R + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  const N = g.attributes.normal; for (let i = 0; i < n + 2; i++) { const a = i * (R + 1), b = a + R, x = N.getX(a) + N.getX(b), y = N.getY(a) + N.getY(b), z = N.getZ(a) + N.getZ(b), l = Math.hypot(x, y, z) || 1; N.setXYZ(a, x / l, y / l, z / l); N.setXYZ(b, x / l, y / l, z / l); } return g;
}
// alt = espessura no fio dividida pelo diametro
export const FORMAS = {
  facetada: { alt: .71, geo: facetada },
  micanga: { alt: .74, geo: () => torneada(.5, .37, .30, .14) },
  micangaLeve: { alt: .74, geo: () => torneada(.5, .37, .30, .14, 14, 2) }, // para guias de muitos fios
  bola: { alt: .94, geo: () => new THREE.SphereGeometry(.5, 32, 20) },
  bicone: { alt: .8, geo: () => torneada(.5, .40, .39, .12, 24, 3) },
  gomos: { alt: .86, geo: gomos },
  oval: { alt: 1.35, geo: () => { const g = new THREE.SphereGeometry(.5, 32, 20); g.scale(1, 1.4, 1); return g; } },
  cilindro: { alt: 1.93, geo: () => torneada(.5, .965, .14, .11, 40) },
  canudo: { alt: 1.9, geo: () => torneada(.5, .95, .16, .2, 24, 4) },
  disco: { alt: .34, geo: () => torneada(.5, .17, .08, .2, 32, 3) },
};
const ENV = /* glsl */`
float sbox(vec3 d, vec3 c, vec3 u, vec2 s){ c=normalize(c); float z=dot(d,c); if(z<=0.) return 0.; vec3 r=normalize(cross(u,c)); vec3 v=cross(c,r); vec2 q=abs(vec2(dot(d,r),dot(d,v))/z)-s; return smoothstep(SOFT,-SOFT,max(q.x,q.y)); }
uniform float uEsc;
vec3 env0(vec3 d){
  float h=smoothstep(-.7,.8,d.y); vec3 c=mix(vec3(.23,.215,.22),vec3(1.0,.985,.96),h);
  c+=vec3(1.,.95,.86)*3.6*sbox(d,vec3(.1,1.,.45),vec3(0.,0.,1.),vec2(.55,.34));
  c+=vec3(1.,.88,.70)*2.7*sbox(d,vec3(-1.,.25,.5),vec3(0.,1.,0.),vec2(.13,.75));
  c+=vec3(1.)*2.3*sbox(d,vec3(1.,.15,.55),vec3(0.,1.,0.),vec2(.10,.6));
  c+=vec3(1.,.80,.52)*2.8*sbox(d,vec3(.35,-.12,-1.),vec3(0.,1.,0.),vec2(.7,.16));
  c+=vec3(1.,.9,.75)*2.2*sbox(d,vec3(-.6,.5,-1.),vec3(0.,1.,0.),vec2(.16,.3));
  return c; }
vec3 env(vec3 d){ vec3 c=env0(d); if(uEsc<=0.) return c; vec3 rim=vec3(1.,.85,.63)*3.4*(sbox(d,vec3(-1.,.05,.10),vec3(0.,1.,0.),vec2(.11,1.1))+sbox(d,vec3(1.,.05,.10),vec3(0.,1.,0.),vec2(.11,1.1))); return mix(c,c*.40+rim,uEsc); }
float schl(float c,float f0){ return f0+(1.-f0)*pow(clamp(1.-c,0.,1.),5.); }`;
const VERT = /* glsl */`
attribute vec3 aColor; varying vec3 vC; varying vec3 vO; varying vec3 vRd; varying vec3 vNo; varying vec3 vWp; flat varying mat3 vR;
void main(){ mat4 M=modelMatrix*instanceMatrix; vC=aColor; float s=max(length(M[0].xyz),1e-6); vR=mat3(M)/s; vec4 w=M*vec4(position,1.); vWp=w.xyz;
  vO=position; vNo=normal; vRd=position-transpose(vR)*(cameraPosition-M[3].xyz)/s; gl_Position=projectionMatrix*viewMatrix*w; }`;
const CAB = ENV + 'varying vec3 vC; varying vec3 vO; varying vec3 vRd; varying vec3 vNo; varying vec3 vWp; flat varying mat3 vR;';
const FIM = `
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const LUZ = `vec3 n=normalize(vR*vNo), v=normalize(cameraPosition-vWp); vec3 r=reflect(-v,n); float k=max(dot(n,normalize(vec3(.35,.8,.75))),0.), hemi=.5+.5*n.y; float ao=mix(.62,1.,smoothstep(MEIA,MEIA*.1,abs(vO.y)));`;
const OPACO = CAB + `void main(){ ${LUZ} vec3 d=vC*(k*.88+mix(.30,.56,hemi)); float F=schl(max(dot(n,v),0.),F0); gl_FragColor=vec4(d*ao+min(env(r),vec3(2.6))*F*BRILHO*ao,1.);` + FIM;
const METAL = CAB + `void main(){ ${LUZ} vec3 m=min(vC*1.75+.015,vec3(1.)); vec3 f=m+(1.-m)*pow(clamp(1.-dot(n,v),0.,1.),5.); gl_FragColor=vec4(f*(env(r)*.62+env(n)*.22)*ao*(1.+.38*uEsc),1.);` + FIM;
const VIDRO = CAB + `void main(){ ${LUZ} float F=schl(max(dot(n,v),0.),.05); vec3 t=refract(-v,n,1./1.5); float b=1.-pow(max(dot(n,v),0.),1.6); vec3 c=mix(vC,vC*vC,b*.8); gl_FragColor=vec4(c*(env(t)*.36+.52)*mix(.8,1.,ao)+min(env(r),vec3(3.))*F*1.2,1.);` + FIM;
const LEITE = CAB + `void main(){ ${LUZ} float nv=max(dot(n,v),0.); vec3 claro=mix(vC,vec3(1.,.80,.76),.11), t=refract(-v,n,1./1.35); vec3 d=claro*(.62+.30*hemi+.22*k)+claro*env(t)*.10; d=mix(d,claro*1.18,pow(1.-nv,2.)*.55); float F=schl(nv,.04); gl_FragColor=vec4(d*mix(.88,1.,ao)+min(env(r),vec3(2.2))*F*.75,1.);` + FIM;
const IRIS = CAB + `void main(){ ${LUZ} float nv=max(dot(n,v),0.); vec3 t=refract(-v,n,1./1.5); float b=1.-pow(nv,1.6); vec3 c=mix(vC,vC*vC,b*.6); float q=nv*1.3+n.x*.5+n.y*.35; float u1=.5+.5*sin(6.28318*q), u2=.5+.5*sin(6.28318*(q*1.7+.3)); vec3 ir=mix(vec3(1.,.42,.62),vec3(.52,.42,1.),u1); ir=mix(ir,vec3(1.,.72,.38),u2*u2*.45); float F=schl(nv,.16); vec3 e=env(r); gl_FragColor=vec4(c*(env(t)*.36+.52)*mix(.8,1.,ao)+ir*min(e,vec3(3.))*(F*.66+.02)+ir*.03,1.);` + FIM;
const CRISTAL = ENV + /* glsl */`
uniform vec4 uP[NP]; varying vec3 vC; varying vec3 vO; varying vec3 vRd; varying vec3 vNo; varying vec3 vWp; flat varying mat3 vR;
void main(){
  vec3 rd=normalize(vRd), n=normalize(vNo); float F=schl(max(-dot(rd,n),0.),.045);
  vec3 col=min(F,.34)*1.1*env(vR*reflect(rd,n)); vec3 r=refract(rd,n,1./1.56), p=vO, T=vec3(1.-F), hu=clamp(vC/max(max(vC.r,max(vC.g,vC.b)),.03),.02,1.), sig=vec3(.05)-log(hu)*.8-log(clamp(max(vC.r,max(vC.g,vC.b)),.03,1.))*.55;
  for(int b=0;b<QUIQUES;b++){
    float t=1e5; vec3 m=vec3(0.,1.,0.);
    for(int i=0;i<NP;i++){ float q=dot(uP[i].xyz,r); if(q>1e-4){ float u=(uP[i].w-dot(uP[i].xyz,p))/q; if(u<t){t=u;m=uP[i].xyz;} } }
    t=max(t,0.); p+=r*t; T*=exp(-sig*t); vec3 o=refract(r,-m,1.56);
    if(dot(o,o)>.01){ float f=schl(max(dot(o,m),0.),.045); col+=T*(1.-f)*env(vR*o)*.62; T*=f; }
    r=reflect(r,m); p-=m*1e-4;
  }
  col+=T*env(vR*r)*.40; col+=vC*.26; gl_FragColor=vec4(col,1.);` + FIM;
export const ESC_U = { value: 0 };
const M = (f, d, u = {}) => new THREE.ShaderMaterial({ defines: { SOFT: '.09', MEIA: '.36', ...d }, uniforms: { ...u, uEsc: ESC_U }, vertexShader: VERT, fragmentShader: f });
export const material = (acab, forma, leve) => {
  const MEIA = (FORMAS[forma].alt / 2 + .001).toFixed(3);
  if (acab === 'cristal') return M(CRISTAL, { SOFT: '.15', NP: planos.length, QUIQUES: leve ? 2 : 3 }, { uP: { value: planos } });
  if (acab === 'metal') return M(METAL, { MEIA });
  if (acab === 'leite') return M(LEITE, { MEIA });
  if (acab === 'iris') return M(IRIS, { MEIA });
  if (acab === 'vidro') return M(VIDRO, { MEIA });
  if (acab === 'fosco') return M(OPACO, { MEIA, F0: '.035', BRILHO: '.35' });
  return M(OPACO, { MEIA, F0: '.055', BRILHO: '1.35' });
};
// luz de estudio para pingentes e corpo
export function estudio(renderer) {
  const s = new THREE.Scene(); s.background = new THREE.Color(0x8a7a66);
  const box = (c, i, x, y, z, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  box(0xfff4e0, 9, 0, 8, 3, 7, 5); box(0xffe9c8, 7, -8, 3, 4, 3, 8); box(0xffffff, 5, 8, 2, 5, 2, 8); box(0xffd9a0, 3, 3, -1, -9, 10, 4); box(0x3a2412, 1, 0, -8, 0, 16, 16);
  const p = new THREE.PMREMGenerator(renderer), t = p.fromScene(s, .03).texture; p.dispose(); return t;
}
