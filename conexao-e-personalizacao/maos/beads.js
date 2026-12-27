import * as THREE from 'three';
import { ConvexGeometry } from 'three/examples/jsm/geometries/ConvexGeometry.js';
// Conta facetada (rondelle): solido convexo definido por planos tangentes a um elipsoide
export const planes = (() => {
  const P = [], N = 10, a = .5, b = .32;
  const add = (lat, az) => { const n = [Math.cos(lat) * Math.cos(az), Math.sin(lat), Math.cos(lat) * Math.sin(az)]; P.push(new THREE.Vector4(...n, Math.hypot(a * n[0], b * n[1], a * n[2]))); };
  const S = Math.PI * 2 / N;
  for (let i = 0; i < N; i++) { add(.3, i * S); add(-.3, (i + .5) * S); add(.86, (i + .5) * S); add(-.86, i * S); }
  P.push(new THREE.Vector4(0, 1, 0, .285), new THREE.Vector4(0, -1, 0, .285));
  return P;
})();
export function beadGeometry() {
  const pts = [], P = planes, n = P.length;
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) for (let k = j + 1; k < n; k++) {
    const A = P[i], B = P[j], C = P[k];
    const bc = new THREE.Vector3(B.y * C.z - B.z * C.y, B.z * C.x - B.x * C.z, B.x * C.y - B.y * C.x);
    const det = A.x * bc.x + A.y * bc.y + A.z * bc.z; if (Math.abs(det) < 1e-5) continue;
    const ca = new THREE.Vector3(C.y * A.z - C.z * A.y, C.z * A.x - C.x * A.z, C.x * A.y - C.y * A.x);
    const ab = new THREE.Vector3(A.y * B.z - A.z * B.y, A.z * B.x - A.x * B.z, A.x * B.y - A.y * B.x);
    const v = bc.multiplyScalar(A.w).add(ca.multiplyScalar(B.w)).add(ab.multiplyScalar(C.w)).divideScalar(det);
    if (P.every(q => q.x * v.x + q.y * v.y + q.z * v.z <= q.w + 1e-5) && !pts.some(q => q.distanceToSquared(v) < 1e-8)) pts.push(v);
  }
  return new ConvexGeometry(pts);
}
const ENV = /* glsl */`
uniform float uDark; uniform float uTime;
float sbox(vec3 d, vec3 c, vec3 u, vec2 s){ c=normalize(c); float z=dot(d,c); if(z<=0.) return 0.; vec3 r=normalize(cross(u,c)); vec3 v=cross(c,r); vec2 q=abs(vec2(dot(d,r),dot(d,v))/z)-s; return smoothstep(SOFT,-SOFT,max(q.x,q.y)); }
vec3 env(vec3 d){
  float h=smoothstep(-.7,.8,d.y);
  vec3 li=mix(vec3(.30,.22,.15),vec3(1.05,.98,.88),h);
  vec3 dk=mix(vec3(.012,.007,.005),vec3(.10,.07,.05),h);
  vec3 c=mix(li,dk,uDark);
  c+=vec3(1.,.95,.86)*3.6*sbox(d,vec3(.1,1.,.45),vec3(0.,0.,1.),vec2(.55,.34));
  c+=vec3(1.,.88,.70)*2.7*sbox(d,vec3(-1.,.25,.5),vec3(0.,1.,0.),vec2(.13,.75));
  c+=vec3(1.)*2.3*sbox(d,vec3(1.,.15,.55),vec3(0.,1.,0.),vec2(.10,.6));
  c+=vec3(1.,.80,.52)*2.8*sbox(d,vec3(.35,-.12,-1.),vec3(0.,1.,0.),vec2(.7,.16));
  c+=vec3(1.,.9,.75)*2.2*sbox(d,vec3(-.6,.5,-1.),vec3(0.,1.,0.),vec2(.16,.3));
  c+=vec3(1.,.9,.8)*1.5*sbox(d,vec3(.2,-1.,.3),vec3(0.,0.,1.),vec2(.25,.12));
  return c; }
float schl(float c,float f0){ return f0+(1.-f0)*pow(clamp(1.-c,0.,1.),5.); }`;
const VERT = /* glsl */`
#ifdef LUZ
attribute float aU; varying float vU;
#endif
#ifdef INST
attribute vec3 aColor; attribute float aShow;
#else
uniform vec3 uColor;
#endif
varying vec3 vC; varying vec3 vO; varying vec3 vRd; varying vec3 vNo; varying vec3 vWp;
flat varying mat3 vR;
void main(){
  mat4 M=modelMatrix;
#ifdef LUZ
  vU=aU;
#endif
#ifdef INST
  M=modelMatrix*instanceMatrix; vC=aColor;
#else
  vC=uColor;
#endif
  float s=max(length(M[0].xyz),1e-6); vR=mat3(M)/s; vec4 w=M*vec4(position,1.); vWp=w.xyz;
  vO=position; vNo=normal; vRd=position-transpose(vR)*(cameraPosition-M[3].xyz)/s;
  gl_Position=projectionMatrix*viewMatrix*w; }`;
const FRAG_OPAQUE = ENV + /* glsl */`
#ifdef LUZ
uniform float uLuz,uOnda; varying float vU;
#endif
varying vec3 vC; varying vec3 vO; varying vec3 vRd; varying vec3 vNo; varying vec3 vWp; flat varying mat3 vR;
void main(){
  vec3 n=normalize(vR*vNo), v=normalize(cameraPosition-vWp); vec3 r=reflect(-v,n);
  float k=max(dot(n,normalize(vec3(.35,.8,.75))),0.); float hemi=.5+.5*n.y;
  vec3 d=vC*(k*.80+mix(.13,.40,hemi));
  float ao=mix(.62,1.,smoothstep(.30,.02,abs(vO.y))); // sombra junto do furo, onde encosta na vizinha
  float F=schl(max(dot(n,v),0.),.055);
  gl_FragColor=vec4(d*ao+env(r)*F*1.35*ao,1.);
#ifdef LUZ // a luz do selo corre pelo fio, da entidade ate o medium, e deixa um resto de brilho nas bordas
  float bl=exp(-pow((vU-uOnda)/.075,2.)); gl_FragColor.rgb+=vec3(1.,.44,.04)*bl*(.42+F*1.8)+vec3(1.,.50,.10)*uLuz*pow(1.-max(dot(n,v),0.),4.)*.16;
#endif
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const FRAG_CRYSTAL = ENV + /* glsl */`
uniform vec4 uP[NP]; uniform float uClear;
varying vec3 vC; varying vec3 vO; varying vec3 vRd; varying vec3 vNo; varying vec3 vWp; flat varying mat3 vR;
void main(){
  vec3 rd=normalize(vRd), n=normalize(vNo); float F=schl(max(-dot(rd,n),0.),.045);
  vec3 col=min(F,.34)*1.1*env(vR*reflect(rd,n));
  vec3 r=refract(rd,n,1./1.56); vec3 p=vO; vec3 T=vec3(1.-F);
  vec3 sig=(vec3(1.02)-clamp(vC,0.,1.))*uClear;
  for(int b=0;b<BOUNCES;b++){
    float t=1e5; vec3 m=vec3(0.,1.,0.);
    for(int i=0;i<NP;i++){ float q=dot(uP[i].xyz,r); if(q>1e-4){ float u=(uP[i].w-dot(uP[i].xyz,p))/q; if(u<t){t=u;m=uP[i].xyz;} } }
    t=max(t,0.); p+=r*t; T*=exp(-sig*t);
    vec3 o=refract(r,-m,1.56);
    if(dot(o,o)>.01){ float f=schl(max(dot(o,m),0.),.045);
      vec3 oR=refract(r,-m,1.535), oB=refract(r,-m,1.60); if(dot(oR,oR)<.01)oR=o; if(dot(oB,oB)<.01)oB=o;
      vec3 e=vec3(env(vR*oR).r,env(vR*o).g,env(vR*oB).b);
      col+=T*(1.-f)*e*.60; T*=f; }
    r=reflect(r,m); p-=m*1e-4;
  }
  col+=T*env(vR*r)*.34; col+=vC*.035;
  gl_FragColor=vec4(col,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
export const shared = { uDark: { value: 0 }, uTime: { value: 0 } };
export function opaqueMaterial(luz) { return new THREE.ShaderMaterial({ defines: { INST: 1, SOFT: '.08', ...(luz && { LUZ: 1 }) }, uniforms: { ...shared, ...(luz && { uLuz: { value: 0 }, uOnda: { value: 9 } }) }, vertexShader: VERT, fragmentShader: FRAG_OPAQUE }); }
export function crystalMaterial(bounces) { return new THREE.ShaderMaterial({ defines: { SOFT: '.15', NP: planes.length, BOUNCES: bounces }, uniforms: { ...shared, uP: { value: planes }, uColor: { value: new THREE.Color() }, uClear: { value: 4.2 } }, vertexShader: VERT, fragmentShader: FRAG_CRYSTAL }); }
